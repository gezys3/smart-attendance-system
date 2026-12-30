"""Algorithm comparison: Haar vs YuNet on the fixed test set.

Uses the same FaceRecognizer for both detectors and the same
crop-and-resize step, so only the detector changes.

Expects (record_test.py makes both):
  data/test_set/<condition>/<file>.mp4
  data/test_set/labels.csv   (file, true names in frame separated by ;)

How faces are counted: labels say who is in the video, not where. In each
sampled frame, boxes up to the true number of people count as detected faces,
extra boxes as false positives, and missing boxes as false negatives. A false
box in the same frame as a missed face is therefore counted as a detection.

Run: python src/evaluate.py

Owner: Member D
"""

import sys
import time

import cv2
import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config
from detector import HaarDetector, YuNetDetector
from recognizer import FaceRecognizer
from record_test import CONDITIONS, LABELS_FILE
from ui import draw_faces

METHODS = {"haar": "Haar", "yunet": "YuNet"}
COLORS = {"haar": "#257de0", "yunet": "#f47230"}  # still distinct for colour-blind readers
INK, SOFT_INK, GRID = "#191919", "#666666", "#e4e4e4"
SAMPLES_DIR = config.RESULTS_DIR / "samples"
SAMPLE_AREA = (960, 540)


def load_labels(recognizer):
    """Return [(file, names)]. Stop if labels.csv does not match the videos."""
    if not LABELS_FILE.exists():
        sys.exit(f"{LABELS_FILE} not found. Record videos first: python src/record_test.py")
    table = pd.read_csv(LABELS_FILE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    labels = [
        (row.file.strip(), [name.strip() for name in row.names.split(";") if name.strip()])
        for row in table.rename(columns=str.strip).itertuples(index=False)
    ]

    problems = []
    allowed = {*recognizer.names, config.UNKNOWN_LABEL}
    files = [file for file, _ in labels]
    for file, names in labels:
        if file.split("/")[0] not in CONDITIONS:
            problems.append(f"{file}: the folder must be one of {', '.join(CONDITIONS)}")
        if not (config.TEST_SET_DIR / file).is_file():
            problems.append(f"{file}: video not found")
        if not names:
            problems.append(f"{file}: no names")
        problems += [f"{file}: {name} is not registered" for name in names if name not in allowed]
    problems += [f"{file}: listed more than once" for file in sorted(set(files)) if files.count(file) > 1]
    videos = {p.relative_to(config.TEST_SET_DIR).as_posix() for p in config.TEST_SET_DIR.glob("*/*.mp4")}
    problems += [f"{file}: not in labels.csv" for file in sorted(videos - set(files))]
    if problems or not labels:
        sys.exit("Fix labels.csv first:\n  " + "\n  ".join(problems or ["it has no videos"]))
    return labels


def process(detector, recognizer, frame):
    """Detect and name every face. Return (faces, names, detect time, total time)."""
    start = time.perf_counter()
    faces = detector.detect(frame)
    detected = time.perf_counter()
    # align=False: Haar has no landmarks, so neither method may use them
    names = [recognizer.identify(recognizer.crop_face(frame, face, align=False))[0] for face in faces]
    return faces, names, detected - start, time.perf_counter() - start


def score(found, truth):
    """Compare the names found in one frame with the true names."""
    detected = min(len(found), len(truth))
    strangers = truth.count(config.UNKNOWN_LABEL)
    result = {
        "faces": len(truth),
        "detected": detected,
        "false_positives": len(found) - detected,
        "false_negatives": len(truth) - detected,
        # Names are only scored when it is clear which faces are strangers
        "named_faces": 0, "correct_names": 0, "stranger_faces": 0, "rejected": 0,
    }
    if strangers == 0:
        result["named_faces"] = detected
        result["correct_names"] = len(set(found) & set(truth))
    elif strangers == len(truth):
        accepted = sum(name != config.UNKNOWN_LABEL for name in found)
        result["stranger_faces"] = detected
        result["rejected"] = max(detected - accepted, 0)
    return result


def evaluate(detectors, recognizer, labels):
    """Run every detector over the test set.

    Every frame is timed; one frame per second is scored.
    Return (scores per sampled frame, times per video, one sample per condition).
    """
    scores, times, samples = [], [], {}
    for file, truth in labels:
        print(f"{file} ...", flush=True)
        condition = file.split("/")[0]
        video = cv2.VideoCapture(str(config.TEST_SET_DIR / file))
        step = max(round(video.get(cv2.CAP_PROP_FPS)), 1)
        spent = {d.name: [0.0, 0.0] for d in detectors}
        number = 0
        while True:
            ok, frame = video.read()
            if not ok:
                break
            if number == 0:
                for detector in detectors:  # the first call is slow, so do not time it
                    process(detector, recognizer, frame)
            results = {}
            # Take turns going first, so heat and caching affect both methods equally
            for detector in detectors if number % 2 == 0 else detectors[::-1]:
                faces, names, detect_time, total_time = process(detector, recognizer, frame)
                spent[detector.name][0] += detect_time
                spent[detector.name][1] += total_time
                results[detector.name] = (faces, names)
            if number % step == 0:
                rows = {name: score(names, truth) for name, (_, names) in results.items()}
                for method, row in rows.items():
                    scores.append({"method": method, "condition": condition, "file": file,
                                   "second": number // step, **row})
                # The sample is the frame where the two methods differ most
                detected = [row["detected"] - row["false_positives"] for row in rows.values()]
                gap = max(detected) - min(detected)
                if condition not in samples or gap > samples[condition][0]:
                    samples[condition] = (gap, frame, results)
            number += 1
        video.release()
        if number == 0:
            sys.exit(f"Cannot read {file}")
        for method, (detect_time, total_time) in spent.items():
            times.append({"method": method, "file": file, "frames": number,
                          "detect_seconds": detect_time, "total_seconds": total_time})
    return pd.DataFrame(scores), pd.DataFrame(times), samples


def percent(part, whole):
    """Return a percentage column, empty where there is nothing to measure."""
    return (100 * part / whole.where(whole > 0)).round(1)


def make_tables(scores, times):
    """Return Table 1 (overall) and Table 2 (detection rate by condition)."""
    order = list(METHODS)
    total = scores.groupby("method").sum(numeric_only=True).loc[order]
    speed = times.groupby("method").sum(numeric_only=True).loc[order]
    overall = pd.DataFrame({
        "Detection rate (%)": percent(total.detected, total.faces),
        "False positives": total.false_positives,
        "False negatives": total.false_negatives,
        "Recognition accuracy (%)": percent(total.correct_names, total.named_faces),
        "Unknown rejection (%)": percent(total.rejected, total.stranger_faces),
        "Avg FPS": (speed.frames / speed.total_seconds).round(1),
        "Detector only FPS": (speed.frames / speed.detect_seconds).round(1),
        "Real faces tested": total.faces,
    })
    overall.index = [f"{METHODS[m]} + SFace" for m in order]
    overall.index.name = "Method"

    groups = scores.groupby(["condition", "method"])[["detected", "faces"]].sum()
    by_condition = percent(groups.detected, groups.faces).unstack()
    by_condition = by_condition.loc[[c for c in CONDITIONS if c in by_condition.index], order]
    by_condition.columns = [f"{METHODS[m]} (%)" for m in order]
    by_condition.index = [CONDITIONS[c] for c in by_condition.index]
    by_condition.index.name = "Condition"
    return overall, by_condition


def style(ax, title, grid_axis):
    ax.set_title(title, loc="left", color=INK, fontsize=13, pad=34 if grid_axis == "y" else 12)
    ax.spines[:].set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=SOFT_INK)


def draw_rate_chart(by_condition):
    figure, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
    places = np.arange(len(by_condition))
    for i, method in enumerate(METHODS):
        values = by_condition.iloc[:, i]
        bars = ax.bar(places + (i - 0.5) * 0.3, values, 0.28, color=COLORS[method], label=METHODS[method])
        ax.bar_label(bars, [f"{v:.0f}" for v in values], padding=2, color=INK, fontsize=9)
    ax.set_xticks(places, by_condition.index)
    ax.set_xlim(-0.6, len(places) - 0.4)
    ax.set_ylim(0, 108)
    ax.set_yticks(range(0, 101, 25))
    style(ax, "Detection rate by condition (%)", "y")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=2, frameon=False, labelcolor=INK, borderaxespad=0.2)
    figure.savefig(config.RESULTS_DIR / "chart_detection_rate.png", dpi=200)
    plt.close(figure)


def draw_fps_chart(overall):
    figure, ax = plt.subplots(figsize=(7, 2.4), layout="constrained")
    bars = ax.barh(overall.index, overall["Avg FPS"], 0.4, color=list(COLORS.values()))
    ax.bar_label(bars, fmt="%.1f", padding=4, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, overall["Avg FPS"].max() * 1.12)
    style(ax, "Average speed, detection and recognition (frames per second)", "x")
    figure.savefig(config.RESULTS_DIR / "chart_fps.png", dpi=200)
    plt.close(figure)


def draw_sample(condition, frame, results):
    """Save the same frame as each method saw it, side by side."""
    figure, axes = plt.subplots(1, 2, figsize=(12, 3.9), layout="constrained")
    figure.suptitle(CONDITIONS[condition], color=INK)
    for ax, (method, label) in zip(axes, METHODS.items()):
        faces, names = results[method]
        tags = [(face.box, name, name != config.UNKNOWN_LABEL) for face, name in zip(faces, names)]
        ax.imshow(draw_faces(frame, tags, SAMPLE_AREA))
        ax.set_title(f"{label}: {len(faces)} found", color=INK, fontsize=11)
        ax.axis("off")
    figure.savefig(SAMPLES_DIR / f"{condition}.png", dpi=150)
    plt.close(figure)


def save_results(scores, times, samples):
    """Save the raw data, tables, charts and sample images."""
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    overall, by_condition = make_tables(scores, times)
    scores.to_csv(config.RESULTS_DIR / "raw_frames.csv", index=False)
    times.to_csv(config.RESULTS_DIR / "raw_times.csv", index=False)
    overall.to_csv(config.RESULTS_DIR / "table1_overall.csv")
    by_condition.to_csv(config.RESULTS_DIR / "table2_conditions.csv")
    draw_rate_chart(by_condition)
    draw_fps_chart(overall)
    for condition, (_, frame, results) in samples.items():
        draw_sample(condition, frame, results)
    print(f"\n{overall.T.to_string()}\n\n{by_condition.to_string()}\n\nSaved in {config.RESULTS_DIR}")


def main():
    recognizer = FaceRecognizer()
    labels = load_labels(recognizer)
    missing = set(CONDITIONS) - {file.split("/")[0] for file, _ in labels}
    if missing:
        print(f"Warning: no videos yet for {', '.join(sorted(missing))}")
    save_results(*evaluate([HaarDetector(), YuNetDetector()], recognizer, labels))


if __name__ == "__main__":
    main()
