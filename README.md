# Lab 1: Grade Evaluator & Archiver

A Python application that reads a CSV of course grades, validates the data, calculates the final grade and GPA, decides Pass/Fail, and lists the formative assignments eligible for resubmission. A Bash script archives the CSV and logs every run.

# Running the Python application
The application is run using the command:
python3 grade-evaluator.py

Type grades.csv when prompted for a filename.

# Running the shell script
The shell script is run using the command:
./organizer.sh

It creates the archive directory if it does not already exist, builds a timestamp in YYYYMMDD-HHMMSS format, and moves grades.csv into archive renamed as grades_<timestamp>.csv. It then creates a fresh empty grades.csv so the workspace is ready for the next batch, and appends one line to organizer.log recording the timestamp, the original filename, and the archived filename.

The log accumulates across runs, so after two runs it holds two lines.

If grades.csv is not present, the script prints an error and exits without changing anything.
