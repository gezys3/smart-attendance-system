"""Attendance logging with duplicate prevention.

CSV columns: Student Name, Date, Time of Detection
One file per day: attendance/attendance_YYYY-MM-DD.csv

Owner: Member C
"""

import csv
from datetime import datetime

import config


class AttendanceLogger:
    """Writes each student to today's CSV at most once."""

    def __init__(self):
        self.open_day(datetime.now())

    def open_day(self, now):
        """Use this day's file: create it, or load the names already in it."""
        date = now.strftime(config.DATE_FORMAT)
        path = config.ATTENDANCE_DIR / f"attendance_{date}.csv"
        logged = set()
        if path.exists():
            # utf-8-sig also reads files that Excel has saved again
            with path.open(newline="", encoding="utf-8-sig") as file:
                logged = {row[0] for row in list(csv.reader(file))[1:] if row}
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.write_row(path, config.CSV_COLUMNS)
        self.date, self.path, self.logged = date, path, logged

    def write_row(self, path, row):
        with path.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(row)

    def mark(self, name):
        """Log the student if not already logged. Return True if a row was added."""
        now = datetime.now()
        if now.strftime(config.DATE_FORMAT) != self.date:  # the app was left open past midnight
            self.open_day(now)
        if name == config.UNKNOWN_LABEL or name in self.logged:
            return False
        self.write_row(self.path, [name, self.date, now.strftime(config.TIME_FORMAT)])
        self.logged.add(name)
        return True

    def summary(self):
        """Return the list of students marked present today."""
        return sorted(self.logged)
