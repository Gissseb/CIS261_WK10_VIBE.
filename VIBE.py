# Gisell Siabato
# CIS261
# WK10 VIBE Coding

import os
import sys
from dataclasses import dataclass


DATA_FILE = "student_grades.txt"


@dataclass
class Student:
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str

    @classmethod
    def create(cls, name: str, student_id: str, scores: list[float]) -> "Student":
        average = sum(scores) / len(scores)
        return cls(
            name=name,
            id=student_id,
            test1=scores[0],
            test2=scores[1],
            test3=scores[2],
            average=average,
            grade=calculate_grade(average),
        )


def calculate_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def prompt_for_score(test_number: int) -> float:
    while True:
        value = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(value)
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Invalid score. Enter a number between 0 and 100.")


def add_student(students: list[Student]) -> None:
    print("\nAdd New Student")
    name = input("Enter student name: ").strip()
    student_id = input("Enter student ID: ").strip()

    if not name or not student_id:
        print("Student name and ID cannot be empty.")
        return
    if "|" in name or "|" in student_id:
        print("Student name and ID cannot contain '|'.")
        return

    scores = [prompt_for_score(number) for number in range(1, 4)]
    student = Student.create(name, student_id, scores)
    students.append(student)
    print(f"Student {name} added successfully.")
    print(f"Average: {student.average:.2f} | Grade: {student.grade}")


def display_students(students: list[Student]) -> None:
    print("\nStudent Records")
    if not students:
        print("No student records available.")
        return

    print(
        f"{'Name':<20} {'ID':<12} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average Score':>14} {'Grade':>6}"
    )
    print("-" * 78)
    for student in students:
        print(
            f"{student.name:<20} {student.id:<12} {student.test1:>8.2f} "
            f"{student.test2:>8.2f} {student.test3:>8.2f} "
            f"{student.average:>14.2f} {student.grade:>6}"
        )


def display_statistics(students: list[Student]) -> None:
    print("\nClass Statistics")
    if not students:
        print("No student records available.")
        return

    highest_student = max(students, key=lambda student: student.average)
    lowest_student = min(students, key=lambda student: student.average)
    averages = [student.average for student in students]
    print(
        f"Highest average: {highest_student.average:.2f} "
        f"({highest_student.name})"
    )
    print(
        f"Lowest average:  {lowest_student.average:.2f} "
        f"({lowest_student.name})"
    )
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_student(students: list[Student]) -> None:
    query = input("Enter the student name to search: ").strip().casefold()
    if not query:
        print("Search name cannot be empty.")
        return

    matches = [
        student for student in students if query in student.name.casefold()
    ]
    if not matches:
        print(f"No student found matching '{query}'.")
        return

    print(f"\nSearch Results ({len(matches)} found)")
    display_students(matches)


def save_students(students: list[Student], filename: str = DATA_FILE) -> None:
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student.name}|{student.id}|{student.test1:.2f}|"
                    f"{student.test2:.2f}|{student.test3:.2f}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
        print(f"Saved {len(students)} student record(s) to {filename}.")
    except OSError as error:
        print(f"Error saving student records to {filename}: {error}")


def load_students(filename: str = DATA_FILE) -> list[Student]:
    students: list[Student] = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(
                        f"Skipping malformed record on line {line_number}: "
                        "expected 7 fields."
                    )
                    continue

                name, student_id, test1, test2, test3, _, _ = fields
                try:
                    scores = [float(test1), float(test2), float(test3)]
                    if not all(0 <= score <= 100 for score in scores):
                        raise ValueError("scores must be between 0 and 100")
                    if not name or not student_id or "|" in name or "|" in student_id:
                        raise ValueError("name and ID must be non-empty")
                except ValueError as error:
                    print(
                        f"Skipping invalid record on line {line_number}: {error}"
                    )
                    continue

                students.append(Student.create(name, student_id, scores))
    except FileNotFoundError:
        print(f"No existing {filename} file found. Starting with an empty list.")
    except OSError as error:
        print(f"Error loading student records from {filename}: {error}")

    if students:
        print(f"Loaded {len(students)} student record(s) from {filename}.")
    return students


def read_menu_key() -> str:
    if os.name == "nt":
        try:
            import msvcrt

            key = msvcrt.getwch()
            return "\x1b" if key == "\x1b" else key
        except ImportError:
            pass

    if sys.stdin.isatty():
        try:
            import termios
            import tty
        except ImportError:
            pass
        else:
            try:
                file_descriptor = sys.stdin.fileno()
                previous_settings = termios.tcgetattr(file_descriptor)
                try:
                    tty.setcbreak(file_descriptor)
                    key = sys.stdin.read(1)
                finally:
                    termios.tcsetattr(
                        file_descriptor, termios.TCSADRAIN, previous_settings
                    )
                return key
            except (OSError, termios.error):
                pass

    return input("Select an option (or press ESC): ").strip()


def print_menu() -> None:
    print("\n" + "=" * 40)
    print("       STUDENT GRADE CALCULATOR")
    print("=" * 40)
    print("1. Add a student")
    print("2. Display all students")
    print("3. Display class statistics")
    print("4. Search for a student")
    print("5. Save records")
    print("ESC. Exit")
    print("-" * 40)


def main() -> None:
    print("*" * 40)
    print("    WELCOME TO STUDENT GRADE")
    print("         CALCULATOR")
    print("*" * 40)
    students = load_students()

    while True:
        print_menu()
        choice = read_menu_key()

        if choice == "\x1b":
            print("Exiting Student Grade Calculator.")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid option. Enter 1-5 or press ESC.")


if __name__ == "__main__":
    main()
