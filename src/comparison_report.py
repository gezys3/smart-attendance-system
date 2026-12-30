"""The Haar vs YuNet comparison: a CSV with the data, and an Excel file to look at.

results/comparison.csv   one block per student, one row per measure
results/comparison.xlsx  the same numbers with colours and charts; made again on every save

Notes can be typed in either file. The file that was edited last wins.

Run after editing the CSV by hand: python src/comparison_report.py
"""

import csv
import sys
import webbrowser

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import SeriesLabel
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

import config

NAME = config.CSV_COLUMNS[0]
METHODS = ("Haar", "YuNet")
COLUMNS = [NAME, "Measure", *METHODS, "Difference", "Better", "Frames", "Last Updated", "Notes"]
# measure: (digits, is a higher value better, end of the scale or None for the largest value)
MEASURES = {
    "Face detected (%)": (1, True, 100),
    "Name correct (%)": (1, True, 100),
    "Similarity (0-1)": (2, True, 1),
    "Detection time (ms)": (1, False, None),
}
# The first version had one long row per student, with these column names
OLD_COLUMNS = {
    "Face detected (%)": "{} Detected (%)",
    "Name correct (%)": "{} Recognised (%)",
    "Similarity (0-1)": "{} Similarity",
    "Detection time (ms)": "{} Time (ms)",
}


def to_number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def compare(measure, haar, yunet):
    """Return (difference, better method). The difference is YuNet minus Haar."""
    digits, higher_is_better, _ = MEASURES[measure]
    if haar is None or yunet is None:
        return "", ""
    difference = round(yunet - haar, digits)
    if difference == 0:
        return 0, "Same"
    return difference, METHODS[(difference > 0) == higher_is_better]


def make_rows(name, values, frames, updated):
    """Return one row per measure. values: {measure: (haar, yunet)}, None if not measured."""
    rows = []
    for measure, (digits, _, _) in MEASURES.items():
        haar, yunet = (None if v is None else round(float(v), digits) for v in values[measure])
        difference, better = compare(measure, haar, yunet)
        rows.append({
            NAME: name, "Measure": measure,
            "Haar": "" if haar is None else haar, "YuNet": "" if yunet is None else yunet,
            "Difference": difference, "Better": better, "Frames": frames, "Last Updated": updated,
        })
    return rows


def convert_old_row(old):
    """Turn one long row of the first version into a block. Notes and own columns are kept."""
    values = {
        measure: tuple(to_number(old.pop(column.format(m), "")) for m in METHODS)
        for measure, column in OLD_COLUMNS.items()
    }
    updated = f"{old.pop('Date', '')} {old.pop('Time', '')}".strip()
    rows = make_rows(old.pop(NAME), values, old.pop("Frames", ""), updated)
    rows[0].update({k: v for k, v in old.items() if "Difference" not in k and k != "Better Detection"})
    return rows


def load(path):
    """Return (columns, rows). Raise ValueError if the file cannot be understood."""
    if not path.exists() or not path.stat().st_size:
        return list(COLUMNS), []
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        columns = list(reader.fieldnames or [])
    if NAME not in columns or any(None in row for row in rows):
        raise ValueError(f"{path.name} has a damaged first row or extra cells")
    if "Haar Detected (%)" in columns:
        rows = [new for old in rows for new in convert_old_row(old)]
        columns = list(dict.fromkeys(key for row in rows for key in row))
    elif "Measure" not in columns:
        raise ValueError(f"{path.name} has no Measure column")
    own_columns = [c for c in columns if c not in COLUMNS]
    return COLUMNS + own_columns, rows


def update(path, new_rows=()):
    """Update or add rows by student and measure, then make the Excel file again.

    Notes, own columns and own rows are kept.
    """
    columns, rows = load(path)
    workbook_path = path.with_suffix(".xlsx")
    if rows and workbook_path.exists() and workbook_path.stat().st_mtime > path.stat().st_mtime:
        take_notes(workbook_path, rows)
    waiting = {(row[NAME], row["Measure"]): row for row in new_rows}
    for row in rows:
        row.update(waiting.pop((row[NAME], row["Measure"]), {}))
    rows += waiting.values()

    # Write a second file first, so a crash cannot leave a half-written one
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(f"partial_{path.name}")
    with partial.open("w", newline="", encoding="utf-8-sig") as file:  # Excel needs the -sig
        writer = csv.DictWriter(file, columns, restval="")
        writer.writeheader()
        writer.writerows(rows)
    partial.replace(path)
    write_workbook(workbook_path, rows)


# --- The Excel file ---

SHEET, CHART_SHEET = "Comparison", "By Student"
HEADERS = ["Student", "Measure", *METHODS, "Difference", "Better", "Notes"]
WIDTHS = [24, 22, 11, 11, 13, 11, 30]
HEADER_ROW = 4
FIRST_ROW = HEADER_ROW + 1
INK, SOFT_INK, LINE = "16201C", "666666", "D5DAD7"
COLORS = {"Haar": "257DE0", "YuNet": "F47230"}
TINTS = {"Haar": "DCEBFC", "YuNet": "FDE3D6"}
CENTER = Alignment(horizontal="center", vertical="center")


def font(**options):
    return Font(name="Arial", **{"size": 11, "color": INK, **options})


def fill(color):
    return PatternFill("solid", start_color=color, end_color=color)


def number_format(measure):
    return "0." + "0" * MEASURES[measure][0]


def take_notes(path, rows):
    """Copy the notes typed in the Excel file into the rows."""
    try:
        sheet = load_workbook(path)[SHEET]
    except Exception as error:  # openpyxl raises many kinds for a damaged file
        raise ValueError(f"{path.name} cannot be read") from error
    notes, name = {}, None
    for cells in sheet.iter_rows(min_row=FIRST_ROW, max_col=len(HEADERS), values_only=True):
        name = str(cells[0]).split("\n")[0] if cells[0] else name  # the name is merged over its block
        notes[name, cells[1]] = "" if cells[6] is None else str(cells[6])
    for row in rows:
        row["Notes"] = notes.get((row[NAME], row["Measure"]), row.get("Notes") or "")


def average(students):
    """Return {measure: (haar, yunet)}, using only students measured by both methods."""
    means = {}
    for measure, (digits, _, _) in MEASURES.items():
        pairs = [values[measure] for values in students.values() if None not in values.get(measure, (None,))]
        means[measure] = tuple(round(sum(p) / len(p), digits) for p in zip(*pairs)) or (None, None)
    return means


def write_block(sheet, top, title, detail, values, notes, background="FFFFFF"):
    """Write one student, or the average: one row per measure, the better value coloured."""
    bottom = top + len(MEASURES) - 1
    sheet.merge_cells(start_row=top, end_row=bottom, start_column=1, end_column=1)
    for row, measure in enumerate(MEASURES, start=top):
        haar, yunet = values.get(measure, (None, None))
        difference, better = compare(measure, haar, yunet)
        cells = [None, measure, haar, yunet, difference, better, notes.get((title, measure))]
        for column, value in enumerate(cells, start=1):
            cell = sheet.cell(row, column, None if value == "" else value)
            cell.font = font(bold=column in (3, 4) and HEADERS[column - 1] == better)
            cell.fill = fill(TINTS[better] if cell.font.bold else background)
            cell.border = Border(bottom=Side("thin", INK if row == bottom else LINE if column > 1 else background))
            cell.alignment = CENTER if 2 < column < 7 else Alignment(vertical="center", wrap_text=column == 7)
        plain = number_format(measure)
        sheet.cell(row, 3).number_format = sheet.cell(row, 4).number_format = plain
        sheet.cell(row, 5).number_format = f"+{plain};-{plain}" if difference else "0"
        sheet.row_dimensions[row].height = 21
    sheet.cell(top, 1, f"{title}\n{detail}").font = font(bold=True)
    sheet.cell(top, 1).alignment = Alignment(vertical="center", wrap_text=True)


def write_table(sheet, students, details, notes):
    last = HEADER_ROW + len(MEASURES) * (len(students) + 1)
    sheet["A1"] = "Haar vs YuNet"
    sheet["A1"].font = font(size=20, bold=True)
    sheet["A2"] = ("Both methods looked at the same webcam frames. Difference is YuNet minus Haar. "
                   "Higher is better, except detection time.")
    sheet["A2"].font = font(size=10, color=SOFT_INK)
    for column, (text, width) in enumerate(zip(HEADERS, WIDTHS), start=1):
        cell = sheet.cell(HEADER_ROW, column, text)
        cell.fill = fill(COLORS.get(text, INK))
        cell.font = font(bold=True, color=INK if text == "YuNet" else "FFFFFF")
        cell.alignment = CENTER if 2 < column < 7 else Alignment(vertical="center")
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.row_dimensions[1].height = 30
    sheet.row_dimensions[HEADER_ROW].height = 26

    write_block(sheet, FIRST_ROW, "Average", f"{len(students)} students", average(students), {}, "F0F3F1")
    for i, (name, values) in enumerate(students.items(), start=1):
        write_block(sheet, FIRST_ROW + i * len(MEASURES), name, details[name], values, notes)

    note = sheet.cell(last + 2, 1, "Frames where neither method recognised the student are not counted, so these "
                      "figures can look better than a labelled test.")
    note.font = font(size=10, color=SOFT_INK)
    note = sheet.cell(last + 3, 1, "Type only in the Notes column. The app replaces everything else when it saves.")
    note.font = font(size=10, color=SOFT_INK)
    sheet.freeze_panes = sheet.cell(FIRST_ROW, 1)
    sheet.sheet_view.showGridLines = False


def write_chart_sheet(sheet, students):
    """One row per student. The charts read this."""
    sheet.cell(1, 1, "Student")
    for i, measure in enumerate(MEASURES):
        for j, method in enumerate(METHODS):
            sheet.cell(1, 2 + 2 * i + j, f"{method}: {measure}")
    for row, (name, values) in enumerate(students.items(), start=2):
        sheet.cell(row, 1, name)
        for i, measure in enumerate(MEASURES):
            for j, value in enumerate(values.get(measure, (None, None))):
                sheet.cell(row, 2 + 2 * i + j, value).number_format = number_format(measure)
    for row in sheet.iter_rows():
        for cell in row:
            header = cell.row == 1
            cell.font = font(bold=header or cell.column == 1, color="FFFFFF" if header else INK)
            cell.border = Border(bottom=Side("thin", LINE))
            cell.alignment = Alignment(horizontal="left" if cell.column == 1 else "center",
                                       vertical="center", wrap_text=True)
            if header:
                cell.fill = fill(INK)
    sheet.row_dimensions[1].height = 36
    for column in range(1, 2 + 2 * len(MEASURES)):
        sheet.column_dimensions[get_column_letter(column)].width = 24 if column == 1 else 18
    sheet.freeze_panes = "B2"
    sheet.sheet_view.showGridLines = False


def add_charts(sheet, data, student_count):
    for i, (measure, (_, higher_is_better, limit)) in enumerate(MEASURES.items()):
        chart = BarChart()
        chart.type, chart.grouping = "col", "clustered"
        chart.title = measure if higher_is_better else f"{measure}, lower is faster"
        chart.title.overlay = False
        chart.roundedCorners = False
        chart.gapWidth, chart.overlap = 80, -5
        chart.width, chart.height = 14, 7.4
        for j, method in enumerate(METHODS):
            values = Reference(data, min_col=2 + 2 * i + j, min_row=2, max_row=1 + student_count)
            chart.add_data(values)
            series = chart.series[-1]
            series.tx = SeriesLabel(v=method)
            series.graphicalProperties.solidFill = COLORS[method]
            series.graphicalProperties.line.noFill = True
        chart.set_categories(Reference(data, min_col=1, min_row=2, max_row=1 + student_count))
        chart.dataLabels = DataLabelList(showVal=True, showSerName=False, showCatName=False,
                                         showLegendKey=False, showPercent=False)
        chart.legend.position, chart.legend.overlay = "b", False
        chart.x_axis.delete = chart.y_axis.delete = False
        chart.y_axis.scaling.min, chart.y_axis.scaling.max = 0, limit
        chart.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E4E8E5"))
        # Two by two, to the right of the table
        sheet.add_chart(chart, f"{'IR'[i % 2]}{HEADER_ROW + 11 * (i // 2)}")


def write_workbook(path, rows):
    students, details, notes = {}, {}, {}
    for row in rows:
        if row["Measure"] in MEASURES:
            name = row[NAME]
            students.setdefault(name, {})[row["Measure"]] = tuple(to_number(row[m]) for m in METHODS)
            details.setdefault(name, f"{row['Frames']} frames\n{row['Last Updated']}")
            notes[name, row["Measure"]] = row.get("Notes")

    book = Workbook()
    sheet, data = book.active, book.create_sheet(CHART_SHEET)
    sheet.title = SHEET
    write_table(sheet, students, details, notes)
    write_chart_sheet(data, students)
    if students:
        add_charts(sheet, data, len(students))
    for page in (sheet, data):
        page.page_setup.orientation = "landscape"
        page.page_setup.fitToHeight = 0
        page.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    partial = path.with_name(f"partial_{path.name}")
    book.save(partial)
    partial.replace(path)


def main():
    if not config.COMPARISON_FILE.exists():
        sys.exit("No comparison yet. Open Scan in the app first.")
    try:
        update(config.COMPARISON_FILE)
    except (OSError, ValueError) as error:
        sys.exit(f"Cannot use the comparison file: {error}")
    webbrowser.open(config.COMPARISON_FILE.with_suffix(".xlsx").as_uri())


if __name__ == "__main__":
    main()
