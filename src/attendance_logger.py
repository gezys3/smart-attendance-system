"""Attendance logging with duplicate prevention.

CSV columns: Student Name, Date, Time of Detection
One file per day: attendance/attendance_YYYY-MM-DD.csv

Owner: Member C
"""

import config


class AttendanceLogger:
    """Writes each student to today's CSV at most once."""

    def __init__(self):
        # TODO: build today's file path in config.ATTENDANCE_DIR
        # TODO: create the file with config.CSV_COLUMNS if it does not exist
        # TODO: load names already in the file into self.logged (a set)
        raise NotImplementedError

    def mark(self, name):
        """Log the student if not already logged. Return True if a row was added."""
        # TODO: ignore config.UNKNOWN_LABEL
        # TODO: skip if name in self.logged
        # TODO: append name, date, time using config formats
        raise NotImplementedError

    def summary(self):
        """Return the list of students marked present this session."""
        # TODO
        raise NotImplementedError
