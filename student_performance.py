
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import matplotlib.pyplot as plt

# Database Connection
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    roll INTEGER PRIMARY KEY,
    name TEXT,
    python INTEGER,
    maths INTEGER,
    science INTEGER,
    english INTEGER,
    computer INTEGER,
    total INTEGER,
    percentage REAL,
    grade TEXT
)
""")
conn.commit()


# Calculate Grade
def calculate_grade(percentage):
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    else:
        return "F"


# Clear Input Fields
def clear_fields():
    roll_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)

    for entry in marks_entries:
        entry.delete(0, tk.END)


# Add Student
def add_student():
    try:
        roll = int(roll_entry.get())
        name = name_entry.get()

        if not name.strip():
            messagebox.showerror("Error", "Enter student name")
            return

        marks = [int(entry.get()) for entry in marks_entries]

        if any(mark < 0 or mark > 100 for mark in marks):
            messagebox.showerror(
                "Error", "Marks must be between 0 and 100"
            )
            return

        total = sum(marks)
        percentage = total / 5
        grade = calculate_grade(percentage)

        cursor.execute("""
        INSERT INTO students VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (roll, name, *marks, total, percentage, grade))

        conn.commit()

        messagebox.showinfo(
            "Success",
            f"Student Added Successfully!\n"
            f"Total: {total}\n"
            f"Percentage: {percentage}%\n"
            f"Grade: {grade}"
        )

        show_students()
        clear_fields()

    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers")

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Roll number already exists")


# Display Students
def show_students():
    for row in tree.get_children():
        tree.delete(row)

    cursor.execute("SELECT * FROM students")

    for student in cursor.fetchall():
        tree.insert("", tk.END, values=student)


# Search Student
def search_student():
    try:
        roll = int(roll_entry.get())

        cursor.execute(
            "SELECT * FROM students WHERE roll=?", (roll,)
        )

        student = cursor.fetchone()

        if student:
            name_entry.delete(0, tk.END)
            name_entry.insert(0, student[1])

            for i in range(5):
                marks_entries[i].delete(0, tk.END)
                marks_entries[i].insert(0, student[i + 2])

            messagebox.showinfo(
                "Student Found",
                f"Name: {student[1]}\n"
                f"Percentage: {student[8]}%\n"
                f"Grade: {student[9]}"
            )
        else:
            messagebox.showerror("Error", "Student not found")

    except ValueError:
        messagebox.showerror("Error", "Enter valid roll number")


# Delete Student
def delete_student():
    try:
        roll = int(roll_entry.get())

        cursor.execute(
            "DELETE FROM students WHERE roll=?", (roll,)
        )

        conn.commit()

        if cursor.rowcount > 0:
            messagebox.showinfo("Success", "Student Deleted")
            show_students()
            clear_fields()
        else:
            messagebox.showerror("Error", "Student not found")

    except ValueError:
        messagebox.showerror("Error", "Enter valid roll number")


# Performance Graph
def show_graph():
    cursor.execute("SELECT name, percentage FROM students")
    data = cursor.fetchall()

    if not data:
        messagebox.showerror("Error", "No student records available")
        return

    names = [student[0] for student in data]
    percentages = [student[1] for student in data]

    plt.figure(figsize=(9, 5))
    plt.bar(names, percentages)

    plt.xlabel("Students")
    plt.ylabel("Percentage")
    plt.title("Student Performance Analysis")
    plt.ylim(0, 100)
    plt.xticks(rotation=30)
    plt.tight_layout()

    plt.show()


# Main Window
root = tk.Tk()
root.title("Student Performance Analysis System")
root.geometry("1050x650")
root.configure(bg="#eaf2f8")

title = tk.Label(
    root,
    text="STUDENT PERFORMANCE ANALYSIS SYSTEM",
    font=("Arial", 20, "bold"),
    bg="#eaf2f8",
    fg="#154360"
)
title.pack(pady=15)


# Input Frame
input_frame = tk.Frame(root, bg="#eaf2f8")
input_frame.pack(pady=10)

tk.Label(
    input_frame, text="Roll Number:",
    font=("Arial", 11), bg="#eaf2f8"
).grid(row=0, column=0, padx=10, pady=8)

roll_entry = tk.Entry(input_frame, width=20)
roll_entry.grid(row=0, column=1, padx=10)


tk.Label(
    input_frame, text="Student Name:",
    font=("Arial", 11), bg="#eaf2f8"
).grid(row=1, column=0, padx=10, pady=8)

name_entry = tk.Entry(input_frame, width=20)
name_entry.grid(row=1, column=1, padx=10)


subjects = ["Python", "Maths", "Science", "English", "Computer"]
marks_entries = []

for i, subject in enumerate(subjects):
    tk.Label(
        input_frame,
        text=subject + " Marks:",
        font=("Arial", 11),
        bg="#eaf2f8"
    ).grid(row=i + 2, column=0, padx=10, pady=5)

    entry = tk.Entry(input_frame, width=20)
    entry.grid(row=i + 2, column=1, padx=10, pady=5)

    marks_entries.append(entry)


# Buttons
button_frame = tk.Frame(root, bg="#eaf2f8")
button_frame.pack(pady=15)

buttons = [
    ("Add Student", add_student),
    ("Show Records", show_students),
    ("Search Student", search_student),
    ("Delete Student", delete_student),
    ("Show Graph", show_graph),
    ("Clear", clear_fields)
]

for i, (text, command) in enumerate(buttons):
    tk.Button(
        button_frame,
        text=text,
        command=command,
        width=15,
        bg="#2874a6",
        fg="white",
        font=("Arial", 10, "bold")
    ).grid(row=0, column=i, padx=5)


# Student Records Table
columns = (
    "Roll", "Name", "Python", "Maths", "Science",
    "English", "Computer", "Total", "Percentage", "Grade"
)

tree = ttk.Treeview(
    root, columns=columns, show="headings", height=10
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=95, anchor="center")

tree.pack(pady=15, fill="x", padx=10)

show_students()

# Run Application
root.mainloop()

conn.close()
