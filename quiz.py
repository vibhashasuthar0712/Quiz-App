"""
Python Quiz Application
Developed by: <Vibhasha Suthar>
Description: Tkinter-based quiz app with score tracking and review system.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random, csv, os, sys
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Windows-only sounds
if sys.platform.startswith("win"):
    import winsound

# ---------------- Question Class ----------------
class Question:
    def __init__(self, prompt, options, answer):
        self.prompt = prompt
        self.options = options
        self.answer = answer  # correct option index (1-4)

# ---------------- Quiz Questions ----------------
questions = [
    Question("Who is the creator of PYTHON programming?",
             ["Guido Van Rossum", "James Gosling", "Ken Thompson", "Dennis Ritchie"], "1"),
    Question("Which keyword is used to define a function in python?",
             ["function", "def", "fun", "define"], "2"),
    Question("How do you create a single-line comment in python?",
             ["//", "**", "!", "#"], "4"),
    Question("What is the output of print('hello ji')?",
             ["Hello ji", "helloji", "hello ji", "Helloji"], "3"),
    Question("In python HLL stands for?",
             ["High Level Language", "Hyper Level Language", "Home Low Language", "Hang Level Language"], "1")
]

# ---------------- Global Variables ----------------
student_scores = {}      # all attempts
high_scores = {}         # best scores
current_question = 0
score = 0
current_student = ""
csv_file = "quiz_scores.csv"
highscore_file = "high_scores.csv"
selected_answer = None
timer_seconds = 30
timer_job = None
dark_mode = True
chosen_answers = []  # store student's chosen answers

# ---------------- CSV Functions ----------------
def load_scores_from_csv():
    """Load existing scores from CSV file"""
    global student_scores, high_scores
    if os.path.exists(csv_file):
        with open(csv_file, mode="r", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:  # skip empty rows
                    continue
                name, scr = row
                if name not in student_scores:
                    student_scores[name] = []
                student_scores[name].append(int(scr))

def save_score_to_csv(name, score):
    """Append new score to CSV file"""
    with open(csv_file, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([name, score])

# ---------------- Quiz Functions ----------------
def start_quiz():
    global current_student, score, current_question, chosen_answers
    current_student = name_entry.get().strip().title()
    if not current_student:
        messagebox.showerror("Error", "Please enter your name!")
        return

    score = 0
    current_question = 0
    chosen_answers = []
    random.shuffle(questions)

    start_frame.pack_forget()
    quiz_frame.pack(fill="both", expand=True)
    load_question()

def load_question():
    global current_question, selected_answer, timer_seconds, timer_job
    if timer_job:
        root.after_cancel(timer_job)

    if current_question < len(questions):
        q = questions[current_question]
        question_label.config(text=q.prompt)
        selected_answer.set("")  # reset radio button selection

        # Shuffle option indices if needed
        option_indices = list(range(1, len(q.options) + 1))
        # random.shuffle(option_indices)

        for i, opt_idx in enumerate(option_indices):
            option_buttons[i].config(
                text=f"{opt_idx}) {q.options[opt_idx-1]}",
                value=str(opt_idx)
            )

        progress_label.config(text=f"Question {current_question+1}/{len(questions)}")

        # Start timer
        timer_seconds = 30
        update_timer()
    else:
        finish_quiz()

def submit_answer():
    global score, current_question, timer_job
    if timer_job:
        root.after_cancel(timer_job)

    answer = selected_answer.get()
    chosen_answers.append(answer)  # store student's answer

    if answer == questions[current_question].answer:
        score += 1
        if sys.platform.startswith("win"):
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
    else:
        if sys.platform.startswith("win"):
            winsound.MessageBeep(winsound.MB_ICONHAND)

    current_question += 1
    load_question()

def finish_quiz():
    global current_student, score, chosen_answers
    messagebox.showinfo("Result", f"{current_student}, you scored {score}/{len(questions)}")

    if current_student not in student_scores:
        student_scores[current_student] = []
    student_scores[current_student].append(score)

    save_score_to_csv(current_student, score)

    # Show review screen
    show_review()

    quiz_frame.pack_forget()
    start_frame.pack(fill="both", expand=True)
    chosen_answers = []  # reset for next attempt

# ---------------- Timer ----------------
def update_timer():
    global timer_seconds, timer_job
    timer_label.config(text=f"⏳ Time left: {timer_seconds}s")
    if timer_seconds > 0:
        timer_seconds -= 1
        timer_job = root.after(1000, update_timer)
    else:
        messagebox.showwarning("Time Up!", "You ran out of time!")
        submit_answer()

# ---------------- Graph & Leaderboard ----------------
def show_graph():
    if not student_scores:
        messagebox.showwarning("No Data", "No scores available yet!")
        return

    names = []
    averages = []
    for name, scores in student_scores.items():
        names.append(name)
        averages.append(sum(scores) / len(scores))  # average score

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(names, averages, color="skyblue", edgecolor="black")
    ax.set_xlabel("Students")
    ax.set_ylabel("Average Score")
    ax.set_title("Average Performance of Students")
    ax.set_ylim(0, max(averages) + 1)

    graph_window = tk.Toplevel(root)
    graph_window.title("Performance Graph")
    canvas = FigureCanvasTkAgg(fig, master=graph_window)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

# ---------------- Review Screen ----------------
def show_review():
    review_window = tk.Toplevel(root)
    review_window.title("Quiz Review")
    review_window.geometry("600x400")

    tk.Label(review_window, text=f"{current_student}'s Quiz Review", 
             font=("Arial", 16, "bold")).pack(pady=10)

    canvas = tk.Canvas(review_window)
    scrollbar = ttk.Scrollbar(review_window, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    for i, q in enumerate(questions):
        student_ans = chosen_answers[i]
        correct_ans = q.answer
        status = "✅ Correct" if student_ans == correct_ans else "❌ Wrong"

        tk.Label(scrollable_frame, text=f"Q{i+1}: {q.prompt}", font=("Arial", 12, "bold"), wraplength=550, justify="left").pack(anchor="w", pady=5)
        tk.Label(scrollable_frame, text=f"Your answer: {student_ans}) {q.options[int(student_ans)-1] if student_ans else 'No answer'}", font=("Arial", 12)).pack(anchor="w", padx=20)
        tk.Label(scrollable_frame, text=f"Correct answer: {correct_ans}) {q.options[int(correct_ans)-1]}", font=("Arial", 12)).pack(anchor="w", padx=20)
        tk.Label(scrollable_frame, text=f"Result: {status}", font=("Arial", 12, "italic")).pack(anchor="w", padx=20, pady=5)
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill='x', pady=5)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

# ---------------- Theme Toggle ----------------
def toggle_theme():
    global dark_mode
    dark_mode = not dark_mode
    if dark_mode:
        root.configure(bg="#1e1e2f")
        start_frame.configure(bg="#1e1e2f")
        quiz_frame.configure(bg="#252540")
        question_label.configure(bg="#252540", fg="white")
        progress_label.configure(bg="#252540", fg="yellow")
        timer_label.configure(bg="#252540", fg="red")
    else:
        root.configure(bg="white")
        start_frame.configure(bg="white")
        quiz_frame.configure(bg="white")
        question_label.configure(bg="white", fg="black")
        progress_label.configure(bg="white", fg="blue")
        timer_label.configure(bg="white", fg="red")

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Quiz App")
root.geometry("650x550")
root.configure(bg="#1e1e2f")

style = ttk.Style()
style.configure("TButton", font=("Arial", 12, "bold"), padding=8)
style.configure("TLabel", font=("Arial", 12), background="#1e1e2f", foreground="white")
style.configure("TRadiobutton", background="#252540", foreground="white", font=("Arial", 12))

# Load previous scores
load_scores_from_csv()

# Start Frame
start_frame = tk.Frame(root, bg="#1e1e2f")
start_frame.pack(fill="both", expand=True)

tk.Label(start_frame, text=" Welcome to Quiz App! ", font=("Arial", 18, "bold"), bg="#1e1e2f", fg="#00ffcc").pack(pady=20)
tk.Label(start_frame, text="Enter Your Name:", bg="#1e1e2f", fg="white").pack()
name_entry = ttk.Entry(start_frame, font=("Arial", 12))
name_entry.pack(pady=5)

ttk.Button(start_frame, text="▶ Start Quiz", command=start_quiz).pack(pady=10)
ttk.Button(start_frame, text="📊 Show Graph", command=show_graph).pack(pady=5)
ttk.Button(start_frame, text="🌗 Toggle Theme", command=toggle_theme).pack(pady=5)
ttk.Button(start_frame, text="❌ Exit", command=root.destroy).pack(pady=5)

# Quiz Frame
quiz_frame = tk.Frame(root, bg="#252540")

question_label = tk.Label(quiz_frame, text="", font=("Arial", 14, "bold"), wraplength=550, justify="left", bg="#252540", fg="white")
question_label.pack(pady=20)

selected_answer = tk.StringVar()
option_buttons = []
for i in range(4):
    rb = ttk.Radiobutton(quiz_frame, text="", variable=selected_answer, value=str(i+1))
    rb.pack(anchor="w", padx=50, pady=2)
    option_buttons.append(rb)

progress_label = tk.Label(quiz_frame, text="", font=("Arial", 12), bg="#252540", fg="yellow")
progress_label.pack(pady=10)

timer_label = tk.Label(quiz_frame, text="", font=("Arial", 12, "bold"), bg="#252540", fg="red")
timer_label.pack()

ttk.Button(quiz_frame, text="Submit Answer", command=submit_answer).pack(pady=15)

root.mainloop()
