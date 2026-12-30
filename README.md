# Smart Attendance System

**SAIA 1023: AI and Its Applications — Group Assignment (20%)**

A Python program that uses a webcam to detect faces, recognise our group members, draw a box with their name, and automatically log attendance to a CSV file. We also compare two face detection methods — a traditional one (Haar Cascade) and a deep learning one (YuNet CNN) — using measured, repeatable experiments.

> This README is our group's planning blueprint. Update it as the project progresses.

---

## Table of Contents

1. [Assignment Requirements](#1-assignment-requirements)
2. [Key Concept: Detection vs Recognition](#2-key-concept-detection-vs-recognition)
3. [Technology Stack](#3-technology-stack)
4. [Repository Structure](#4-repository-structure)
5. [System Pipeline](#5-system-pipeline)
6. [Student Registration](#6-student-registration)
7. [Attendance Logging Rules](#7-attendance-logging-rules)
8. [Algorithm Comparison Experiment](#8-algorithm-comparison-experiment)
9. [Team Roles & GitHub Workflow](#9-team-roles--github-workflow)
10. [Development Roadmap](#10-development-roadmap)
11. [Report & Presentation Plan](#11-report--presentation-plan)
12. [Privacy & Ethics](#12-privacy--ethics)
13. [Risks & Limitations](#13-risks--limitations)
14. [Setup](#14-setup)
15. [Requirements Checklist](#15-requirements-checklist)

---

## 1. Assignment Requirements

| # | Requirement (from the brief) | Covered in |
|---|---|---|
| a.i | Detect and recognise the faces of group members | §5, §6 |
| a.ii | Show a bounding box with the student's name | §5 (step 7) |
| a.iii | Auto-save to CSV/Excel: **Student Name, Date, Time of Detection** | §7 |
| b | Compare at least two methods/models | §8 |
| c | Report, max 8–10 pages (10%) | §11 |
| d | 10 min presentation + 5 min Q&A, every member speaks, live/recorded demo (10%) | §11 |
| — | Submit: report PDF, GitHub link with code + sample CSV, slides | §11 |

**Due:** Week 12.

> **Priority note:** Marks come from the **report** and **presentation**. The code is how we produce evidence. Focus on a reliable demo and solid, honest comparison data — not on software polish.

---

## 2. Key Concept: Detection vs Recognition

These are two different AI tasks, and the report must explain the difference clearly.

| | Face **Detection** | Face **Recognition** |
|---|---|---|
| Question it answers | *"Where is a face in this image?"* | *"Whose face is this?"* |
| Output | Bounding box (x, y, width, height) | A name (or "Unknown") + confidence score |
| Methods we use | Haar Cascade, YuNet | SFace |
| What we compare | ✅ Yes — this is our algorithm comparison | Kept the **same** for both, so the test is fair |

Detection always runs first. Recognition only runs on the face regions detection finds.

---

## 3. Technology Stack

We chose the **simplest stack that meets the brief**, runs on normal CPU laptops, and is easy to install on Windows and Mac.

| Technology | Purpose | Why we chose it |
|---|---|---|
| **Python 3.11** | Main language | Standard for AI, all libraries support it |
| **OpenCV (`opencv-python` ≥ 4.8)** | Webcam, image processing, drawing boxes, *and* all three AI models below | One library does everything — no TensorFlow/PyTorch needed |
| **Haar Cascade** | Method 1: traditional face detection | Built into OpenCV, classic machine learning (2001), very fast, easy to explain |
| **YuNet** | Method 2: deep learning (CNN) face detection | Built into OpenCV (`cv2.FaceDetectorYN`), small, fast on CPU, also gives 5 facial landmarks |
| **SFace** | Face recognition (same for both methods) | Built into OpenCV (`cv2.FaceRecognizerSF`), turns a face into a 128-number "embedding" for comparison |
| **Pandas** | Read/write attendance CSV, build results tables | Simple and familiar |
| **Matplotlib** | Charts for the report | Standard plotting library |
| **Git + GitHub** | Version control and teamwork | Required for submission |
| **VS Code** | Code editor | Free, good Python support |

### Technologies we considered but did not use

| Option | Why not |
|---|---|
| RetinaFace | Very accurate, but needs TensorFlow/PyTorch, slow on CPU (~1–3 FPS), and hard to install on some laptops |
| DeepFace / ArcFace | Needs TensorFlow; large downloads; more install problems than benefit for 4 people |
| `face_recognition` (dlib) | Needs C++ build tools; often fails to install on Windows |
| Streamlit dashboard | Not required by the brief; extra time with no marks |

> If time allows, RetinaFace could be added as a third method — but only after everything else works.

### How they work together

```
Webcam ──► OpenCV (capture frame)
              │
              ▼
        Detector (Haar OR YuNet) ──► face boxes
              │
              ▼
        SFace ──► face embedding ──► compare with registered students
              │
              ▼
        OpenCV draws box + name     Pandas writes row to CSV
```

---

## 4. Repository Structure

```
smart-attendance-system/
├── src/
│   ├── main.py               # Entry point: opens the app
│   ├── app.py                # The window: video + Scan or Register
│   ├── scan_panel.py         # Scan mode: recognise faces, class list
│   ├── register_panel.py     # Register mode: name + 8 guided photos
│   ├── config.py             # Settings: paths, threshold, detector choice, camera index
│   ├── camera.py             # Opens webcam, returns frames
│   ├── detector.py           # Haar and YuNet detectors (same interface: frame → boxes)
│   ├── recognizer.py         # SFace: face → embedding → best-matching name
│   ├── register.py           # Enrols students from photos → saves embeddings
│   ├── ui.py                 # Colours, fonts, face tags, widgets
│   ├── build_exe.py          # Builds SmartAttendance.exe
│   ├── model_files.py        # Downloads the model files on first use
│   ├── attendance_logger.py  # Duplicate check + append to CSV
│   ├── comparison_logger.py  # Live Haar vs YuNet measurements
│   ├── comparison_report.py  # comparison.csv and the Excel file made from it
│   ├── record_test.py        # Records test videos and writes labels.csv
│   └── evaluate.py           # Runs the comparison experiment on the test set
├── assets/fonts/             # Barlow Semi Condensed (open licence)
├── models/                   # Downloaded .onnx model files (git-ignored)
├── data/
│   ├── students/             # Registration photos, one folder per student (git-ignored)
│   └── test_set/             # Fixed test videos/photos for the experiment (git-ignored)
├── attendance/
│   └── sample_attendance.csv # Sample output for submission (committed)
├── results/                  # Experiment tables (CSV), charts (PNG), sample images
├── docs/                     # Report drafts, slides, diagrams, screenshots
├── requirements.txt
├── .gitignore
└── README.md
```

> ⚠️ We name files `detector.py` and `recognizer.py`, **not** `face_recognition.py`, because that name clashes with a pip package and causes confusing import errors.

### How the modules talk to each other

- `main.py` opens `app.py`, which gets frames from `camera.py` and passes each one to the open panel.
- `scan_panel.py` passes the frame to `detector.py`, each face to `recognizer.py`, then sends recognised names to `attendance_logger.py` (see the TODO in `mark_present`).
- `detector.py` gives Haar and YuNet the **same function shape** (frame in → list of `Face` out; YuNet also fills in landmarks). Switching method = changing one line in `config.py`.
- `register.py` and `recognizer.py` share the same embedding file, so registration and recognition always match.
- `evaluate.py` reuses `detector.py` and `recognizer.py` — the experiment tests exactly the code the app uses.

---

## 5. System Pipeline

```mermaid
flowchart TD
    A[Start program] --> B[Load config, models and registered embeddings]
    B --> C[Open webcam]
    C --> D[Capture frame]
    D --> E{Detect faces<br/>Haar or YuNet}
    E -- No face --> J
    E -- Face found --> F[Straighten and crop face to 112x112]
    F --> G[SFace: create embedding]
    G --> H{Similarity to best match<br/>≥ threshold?}
    H -- No --> I1[Label 'Unknown'<br/>white box, not logged]
    H -- Yes --> I2[Label student name<br/>green box]
    I2 --> K{Already logged<br/>this session?}
    K -- Yes --> J
    K -- No --> L[Append Name, Date, Time to CSV]
    L --> J
    I1 --> J[Show frame with boxes and FPS]
    J --> M{Window closed?}
    M -- No --> D
    M -- Yes --> N[Close webcam]
```

### Step by step

| Step | What happens | Tool |
|---|---|---|
| 1. Webcam initialisation | Open camera 0; stop with a clear error if it fails | OpenCV `VideoCapture` |
| 2. Live capture | Read frames in a loop | OpenCV |
| 3. Face detection | Find all faces → list of boxes | Haar or YuNet |
| 4. Extraction & preprocessing | YuNet: straighten the face using its 5 landmarks. Haar: square crop around the box. Both give 112×112 (SFace input size) | OpenCV |
| 5. Recognition | Turn face into an embedding; compare with every registered student using **cosine similarity** | SFace |
| 6. Threshold check | If best similarity < threshold → "Unknown". We use 0.50: in a test on the public Georgia Tech face database, OpenCV's suggested 0.363 let some strangers in. Check it again on our own data | `config.py` |
| 7. Display | Draw box + name + score; show FPS in the corner | OpenCV |
| 8. Duplicate check | Skip if the student is already logged this session | `attendance_logger.py` |
| 9. Save | Append row to CSV | Pandas / `csv` |
| 10. Show result | The class list on screen shows who is present | Tkinter |

---

## 6. Student Registration

1. Each member provides **5–10 photos** in `data/students/<Name>/` (front, slight left/right, with/without glasses, different lighting).
2. `register.py` detects the face in each photo, creates an SFace embedding, and saves the **average embedding per student** to `models/embeddings.pkl` (git-ignored).
3. Re-run `register.py` whenever photos change.

Rule: registration photos must **never** be reused in the test set — otherwise accuracy results are unfairly high.

---

## 7. Attendance Logging Rules

**CSV format (exactly as required by the brief):**

```csv
Student Name,Date,Time of Detection
<Name>,<YYYY-MM-DD>,<HH:MM:SS>
```

- **One file per day**, e.g. `attendance/attendance_YYYY-MM-DD.csv`.
- **No duplicates:** on start-up, load names already in today's file; each student is logged once per session.
- **Unknown faces are never logged.**
- **Stability check (optional):** only log a student after they are recognised in ~5 consecutive frames to avoid one-frame mistakes.
- `attendance/sample_attendance.csv` is a real output file from a test run, committed for submission.

---

### Live comparison file

While **Scan** is open, both detectors also look at the same frames. After 30 measured frames of a student, their block in `results/comparison.csv` is added, or updated if it exists: one block per student with Haar and YuNet side by side, never a duplicate. `results/comparison.xlsx` shows the same numbers with colours and charts; run `python src/comparison_report.py` to open it. The `Notes` column is for our own remarks and is never overwritten. This is separate from attendance.

A frame only counts when at least one method recognises the student, so these figures do not replace the labelled test in §8.

---

## 8. Algorithm Comparison Experiment

**Comparison:** Haar Cascade (traditional) vs YuNet (deep learning CNN) for face detection.
**Kept the same:** SFace recognition, threshold, laptop, camera, and test files.

> ⚠️ **No made-up numbers.** Every value in the report must come from running `evaluate.py` on our test set. Keep raw result files in `results/`.

### 8.1 Fixed test set

A live webcam is different every time, so we record a **fixed test set** once and run **both** methods on the same files.

| Condition | What to record | Suggested amount |
|---|---|---|
| Good light, frontal | Each member facing camera, normal room light | ~10 s video per member |
| Dim light | Lights off / curtains closed | ~10 s per member |
| Backlight | Window behind the person | ~10 s per member |
| Side angle (~45°) | Head turned left and right | ~10 s per member |
| Multiple people | 2–4 members in frame together | ~15 s |
| Unknown person | A consenting non-member | ~10 s |

Save as `data/test_set/<condition>/<name>.mp4`. Write the true names in a simple label file (`labels.csv`: file, true names in frame).

To label easily: sample **1 frame per second** from each video and mark who is truly in it.

### 8.2 Fair preprocessing

YuNet also gives facial landmarks (which allow face alignment), but Haar does not. For a fair test, **both methods use the same simple crop-and-resize** before SFace: `recognizer.crop_face(frame, face, align=False)`.
*Optional extra row:* YuNet + alignment, to show how much alignment helps.

### 8.3 Metrics

| Metric | How to measure |
|---|---|
| **Detection rate** | Faces correctly detected ÷ real faces in labelled frames |
| **False positives (detection)** | Boxes drawn where there is no face |
| **False negatives (detection)** | Real faces that were missed |
| **Recognition accuracy** | Correct names ÷ faces detected |
| **Unknown rejection** | % of times the unknown person was correctly labelled "Unknown" |
| **FPS** | Frames processed ÷ seconds, averaged over a full video (same laptop, nothing else running) |

### 8.4 Result templates (fill in from real runs)

**Table 1 — Overall**

| Method | Detection rate | False positives | False negatives | Recognition accuracy | Avg FPS |
|---|---|---|---|---|---|
| Haar + SFace | | | | | |
| YuNet + SFace | | | | | |

**Table 2 — By condition (detection rate)**

| Condition | Haar | YuNet |
|---|---|---|
| Good light, frontal | | |
| Dim light | | |
| Backlight | | |
| Side angle | | |
| Multiple people | | |

### 8.5 Charts and images for the report

- Grouped bar chart: detection rate per condition (Haar vs YuNet).
- Bar chart: average FPS.
- **Side-by-side sample images**: the same frame processed by both methods (especially where one fails and the other succeeds).
- Screenshot of a failure case for the Challenges section.

### 8.6 Explaining *why* one performed better

Link results back to how each method works, for example:
- Haar uses hand-designed light/dark patterns trained mostly on frontal faces → expect weaker results at angles and in poor light.
- YuNet is a CNN that learned features from many varied images → expect better handling of angles and lighting, possibly at some speed cost.

Only state these as conclusions if **our data supports them**. If results differ from expectations, report that honestly and suggest reasons.

---

## 9. Team Roles & GitHub Workflow

### Roles (replace with names)

| Member | Code ownership | Report section | Presentation part |
|---|---|---|---|
| Member A | `camera.py`, `detector.py` | System Pipeline (detection) | Intro + problem |
| Member B | `recognizer.py`, `register.py` | System Pipeline (recognition) | How the system works |
| Member C | `attendance_logger.py`, `main.py` | Introduction + Challenges | Live demo |
| Member D | `evaluate.py`, charts | Algorithm Comparison | Results + conclusion |

Everyone helps record the test set and reviews one other person's pull requests.

### Simple Git workflow

1. Always start from the latest main: `git checkout main && git pull`
2. Create a branch per task: `feature/detector`, `feature/attendance-logger`, `fix/camera-error`
3. Small, clear commits: `Add YuNet detector`, `Fix duplicate attendance check`
4. Push and open a **Pull Request** → **one teammate reviews** → merge.
5. Never commit face photos, embeddings or model files (see `.gitignore`).

### Check before merging

- [ ] `python src/main.py` runs without errors
- [ ] Bounding box and name appear correctly
- [ ] The same person is not logged twice
- [ ] CSV columns are exactly `Student Name, Date, Time of Detection`
- [ ] No personal data in the commit

---

## 10. Development Roadmap

Timing counts back from the Week 12 deadline. Adjust to the current week.

| Phase | Suggested timing | Goal | Deliverable | Done when |
|---|---|---|---|---|
| **1. Setup** | Week 6 | Everyone can run code | Repo, `requirements.txt`, folder structure, models downloaded | All 4 members open the webcam with a test script |
| **2. Detection** | Week 7 | Both detectors working | `camera.py`, `detector.py` | Live boxes with Haar **and** YuNet, switchable in config |
| **3. Recognition** | Week 8 | Names shown on faces | `register.py`, `recognizer.py`, embeddings for all members | Each member is named correctly live; a stranger shows "Unknown" |
| **4. Attendance** | Week 9 | CSV logging | `attendance_logger.py`, full `main.py`, sample CSV | Correct CSV format, no duplicates in a 2-minute run |
| **5. Comparison** | Week 10 | Evidence for the report | Test set, `evaluate.py`, filled tables, charts, sample images in `results/` | Both methods run on the full test set; numbers saved to files |
| **6. Finish** | Weeks 11–12 | Submit and present | Report PDF, slides, recorded backup demo, final repo | Full rehearsal under 10 min; all items in §15 ticked |

---

## 11. Report & Presentation Plan

### Report (max 8–10 pages, one PDF)

| Section | Content | ~Pages |
|---|---|---|
| Introduction | Problem with manual attendance; what our system does | 1 |
| System Pipeline | Flowchart + step-by-step (§5); detection vs recognition | 2 |
| Algorithm Comparison | Setup, test set, Tables 1–2, charts, sample images, why one is better | 3–4 |
| Challenges & Limitations | Real errors we saw (with screenshots) and how to improve | 1 |
| Conclusion | Summary + recommended method for classrooms | 0.5 |
| References | OpenCV docs, Haar (Viola–Jones 2001), YuNet, SFace papers | 0.5 |

### Presentation (10 min + 5 min Q&A, everyone speaks)

| Time | Part | Speaker |
|---|---|---|
| 0:00–1:30 | Problem & objective | Member A |
| 1:30–4:00 | How the system works (pipeline) | Member B |
| 4:00–6:30 | Live demo: faces detected, CSV updated | Member C |
| 6:30–9:00 | Comparison results & why | Member D |
| 9:00–10:00 | Limitations & conclusion | All |

**Demo safety:** Record a screen video of a working demo beforehand. If the live webcam fails, play the video.

**Likely lecturer questions — prepare answers:**
- What is the difference between detection and recognition?
- Why did you choose Haar and YuNet? Why not RetinaFace?
- How did you make the comparison fair?
- How did you choose the threshold? What happens with a stranger?
- How do you prevent duplicate attendance?
- Could someone cheat with a photo of a face? (Honest answer: yes — no liveness detection; a known limitation.)
- How do you protect students' face data?

---

## 12. Privacy & Ethics

Face images and embeddings are **biometric data**.

- **Consent:** Only group members (and any consenting volunteer for the "unknown" test) are recorded. Get agreement in writing (a group chat message is fine).
- **Never commit** photos, videos or embeddings to GitHub — they are listed in `.gitignore`.
- **Keep data local** on members' laptops; share test files only through a private group drive.
- **Store only what is needed:** the CSV holds just name, date and time.
- **Delete** all photos, videos and embeddings after the assignment is graded.
- Mention in the report that a real deployment would need institutional approval and compliance with data protection law (e.g. Malaysia's PDPA 2010).

---

## 13. Risks & Limitations

| Risk | Impact | Mitigation |
|---|---|---|
| Install problems on a member's laptop | Member can't contribute | Only `opencv-python`, `pandas`, `matplotlib`; set up in Phase 1 together |
| Poor lighting | Missed or wrong detections | Test it explicitly (part of the comparison); demo in a well-lit spot |
| Side angles | Haar misses faces | Expected finding — report it |
| Look-alike members / glasses | Wrong name | More varied registration photos; tune the threshold |
| Slow laptop | Low FPS, laggy demo | Resize frames smaller before detection; run recognition every few frames |
| Photo spoofing | Someone holds up a phone photo | Known limitation; mention liveness detection as future work |
| Webcam fails during presentation | Lost demo marks | Recorded backup demo |
| Small test set | Results less reliable | State the test set size clearly in the report |

---

## 14. Setup

```bash
git clone <repo-url>
cd smart-attendance-system
python3.11 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Start the app. Use **Register** to add students (8 guided photos) and **Scan** to take attendance:

```bash
python src/main.py
```

Build `SmartAttendance.exe` (Windows) for a double-click version. Build it again after changing the code:

```bash
pip install pyinstaller
python src/build_exe.py
```

The `.exe` keeps students and attendance in the folder it sits in.

To use existing photos, put them in `data/students/<Name>/` and run `python src/register.py`.

> Keep OpenCV below version 5. OpenCV 5 removed Haar Cascade, which is our Method 1.

These model files download into `models/` on first run. If that fails, get them from the OpenCV Zoo GitHub repo:
- `face_detection_yunet_2023mar.onnx`
- `face_recognition_sface_2021dec.onnx`

Haar Cascade is included with OpenCV (`cv2.data.haarcascades`).

---

## 15. Requirements Checklist

**System**
- [ ] Detects and recognises all group members
- [ ] Bounding box + name shown live
- [ ] CSV with Student Name, Date, Time of Detection
- [ ] No duplicate entries per session; unknown faces not logged

**Comparison**
- [ ] Two methods tested on the same fixed test set
- [ ] Detection accuracy, FPS, lighting and angle results in tables
- [ ] Charts + side-by-side sample images
- [ ] Explanation of why one method performed better

**Submission**
- [ ] Report PDF (≤ 10 pages)
- [ ] GitHub link with source code + `attendance/sample_attendance.csv`
- [ ] Slides uploaded before the Week 12 slot
- [ ] Recorded backup demo
- [ ] Every member has a speaking part
