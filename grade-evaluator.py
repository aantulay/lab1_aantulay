import csv
import sys
import os

PASS_MARK = 50.0


def load_csv_data():
    """Prompt for a filename, check it, and return a list of assignment dictionaries."""
    filename = input("Enter the name of the CSV file to process (e.g., grades.csv): ").strip()

    if not os.path.isfile(filename):
        print(f"Error: The file '{filename}' was not found.")
        sys.exit(1)

    if os.path.getsize(filename) == 0:
        print(f"Error: The file '{filename}' is empty. There is nothing to grade.")
        sys.exit(1)

    assignments = []
    bad_rows = 0

    with open(filename, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for line_number, row in enumerate(reader, start=2):
            name = (row.get("assignment") or "").strip()
            group = (row.get("group") or "").strip().title()

            if name == "" and group == "":
                continue

            try:
                score = float(row.get("score"))
                weight = float(row.get("weight"))
            except (ValueError, TypeError):
                print(f"Warning: Row {line_number} has a missing or non-numeric value. Skipping it.")
                bad_rows += 1
                continue

            if group not in ("Formative", "Summative"):
                print(f"Warning: Row {line_number} has an unknown group '{group}'. Skipping it.")
                bad_rows += 1
                continue

            assignments.append({"assignment": name, "group": group,
                                "score": score, "weight": weight})

    if bad_rows > 0:
        print(f"Note: {bad_rows} unusable row(s) were skipped.")

    if not assignments:
        print(f"Error: No valid assignment records were found in '{filename}'.")
        sys.exit(1)

    return assignments


def validate(data):
    """Check scores are 0-100 and weights split 60 formative / 40 summative / 100 total."""
    errors = []

    for record in data:
        if not 0 <= record["score"] <= 100:
            errors.append(f"'{record['assignment']}' has a score of {record['score']:g}, outside 0-100.")

    formative = sum(r["weight"] for r in data if r["group"] == "Formative")
    summative = sum(r["weight"] for r in data if r["group"] == "Summative")

    for label, actual, expected in [("Total", formative + summative, 100),
                                    ("Formative", formative, 60),
                                    ("Summative", summative, 40)]:
        if abs(actual - expected) > 0.001:
            errors.append(f"{label} weight is {actual:g}. It must be exactly {expected}.")

    return errors, formative, summative


def category_score(data, group, total_weight):
    """Return earned points and percentage for one category."""
    earned = sum(r["score"] * r["weight"] / 100 for r in data if r["group"] == group)
    percent = (earned / total_weight * 100) if total_weight else 0.0
    return earned, percent


def find_resubmissions(data):
    """Return the failed formatives sharing the highest weight, handling ties."""
    failed = [r for r in data if r["group"] == "Formative" and r["score"] < PASS_MARK]

    if not failed:
        return [], 0

    highest = failed[0]["weight"]
    for record in failed:
        if record["weight"] > highest:
            highest = record["weight"]

    return [r for r in failed if r["weight"] == highest], highest


def evaluate_grades(data):
    """Validate the data, then print the grade report."""
    print("\n--- Processing Grades ---")

    errors, form_weight, summ_weight = validate(data)

    if errors:
        print("\nVALIDATION FAILED:")
        for message in errors:
            print(f"  - {message}")
        return

    print(f"\nValidation passed: {len(data)} records, weights {form_weight:g}/{summ_weight:g}.")

    form_earned, form_pct = category_score(data, "Formative", form_weight)
    summ_earned, summ_pct = category_score(data, "Summative", summ_weight)

    total_grade = form_earned + summ_earned
    gpa = (total_grade / 100) * 5.0

    print(f"\nFormative   : {form_earned:.2f} / {form_weight:g}  ({form_pct:.2f}%)")
    print(f"Summative   : {summ_earned:.2f} / {summ_weight:g}  ({summ_pct:.2f}%)")
    print(f"Total Grade : {total_grade:.2f} / 100")
    print(f"GPA         : {gpa:.2f} / 5.0")

    if form_pct >= PASS_MARK and summ_pct >= PASS_MARK:
        print("\nStatus: PASSED")
    else:
        print("\nStatus: FAILED (a minimum of 50% is required in BOTH categories)")

    eligible, highest = find_resubmissions(data)

    if not eligible:
        print("\nNo formative assignment was failed. Nothing to resubmit.")
    else:
        print(f"\nEligible for resubmission (highest failed weight = {highest:g}):")
        for record in eligible:
            print(f"  - {record['assignment']} (score {record['score']:g}, weight {record['weight']:g})")


if __name__ == "__main__":
    course_data = load_csv_data()
    evaluate_grades(course_data)
