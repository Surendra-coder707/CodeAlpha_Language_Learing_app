import tkinter as tk
from tkinter import messagebox
import requests
import random
import pyttsx3
import threading

class LanguageAPIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smooth Language App 🌐")
        self.root.geometry("900x600")
        self.root.configure(bg="#1e1e2f")

        self.word = ""
        self.meaning = ""
        self.show = False

        # offline fallback data
        self.fallback = [
            ("hello", "a greeting"),
            ("water", "a liquid essential for life"),
            ("book", "a set of written pages"),
            ("car", "a vehicle"),
            ("food", "something you eat")
        ]

        self.engine = pyttsx3.init()

        self.setup_ui()
        self.get_word_thread()

    # ---------------- UI ----------------

    def setup_ui(self):
        tk.Label(self.root, text="🌍 Smart Language App",
                 font=("Arial", 20, "bold"),
                 bg="#1e1e2f", fg="white").pack(pady=10)

        self.card = tk.Label(self.root, text="Loading...",
                             font=("Arial", 18),
                             bg="#2c2c3e",
                             fg="white",
                             wraplength=700,
                             height=8,
                             width=60)
        self.card.pack(pady=20)

        frame = tk.Frame(self.root, bg="#1e1e2f")
        frame.pack()

        tk.Button(frame, text="🔄 New Word", command=self.get_word_thread).grid(row=0, column=0, padx=10)
        tk.Button(frame, text="Show Meaning", command=self.toggle).grid(row=0, column=1, padx=10)
        tk.Button(frame, text="🔊 Speak", command=self.speak).grid(row=0, column=2, padx=10)
        tk.Button(frame, text="📝 Quiz", command=self.quiz).grid(row=0, column=3, padx=10)

    # ---------------- THREAD ----------------

    def get_word_thread(self):
        self.card.config(text="⏳ Loading...", bg="#444")
        threading.Thread(target=self.get_word, daemon=True).start()

    # ---------------- API ----------------

    def get_word(self):
        try:
            # random word API
            res = requests.get("https://random-word-api.herokuapp.com/word", timeout=5)
            res.raise_for_status()
            word = res.json()[0]

            # dictionary API
            dic = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=5)
            dic.raise_for_status()
            data = dic.json()

            meaning = data[0]['meanings'][0]['definitions'][0]['definition']

            self.word = word
            self.meaning = meaning

        except:
            # fallback (offline mode)
            self.word, self.meaning = random.choice(self.fallback)

        # update UI safely
        self.root.after(0, self.update_card)

    # ---------------- LOGIC ----------------

    def update_card(self):
        self.card.config(text=f"Word:\n{self.word}", bg="#2c2c3e")
        self.show = False

    def toggle(self):
        if self.show:
            self.card.config(text=f"Word:\n{self.word}", bg="#2c2c3e")
        else:
            self.card.config(text=f"{self.word}\n\nMeaning:\n{self.meaning}", bg="#16a085")
        self.show = not self.show

    def speak(self):
        self.engine.say(self.word)
        self.engine.runAndWait()

    # ---------------- QUIZ ----------------

    def quiz(self):
        correct = self.meaning

        options = [correct]

        # generate options (fallback safe)
        for _ in range(3):
            w, m = random.choice(self.fallback)
            options.append(m)

        random.shuffle(options)

        def check(ans):
            if ans == correct:
                messagebox.showinfo("Correct", "✅ Right")
            else:
                messagebox.showerror("Wrong", f"❌ Correct:\n{correct}")
            win.destroy()

        win = tk.Toplevel(self.root)
        win.title("Quiz")

        tk.Label(win, text=f"What is meaning of '{self.word}'?",
                 font=("Arial", 14)).pack(pady=10)

        for opt in options:
            tk.Button(win, text=opt, command=lambda o=opt: check(o)).pack(pady=5)

# ---------------- RUN ----------------

root = tk.Tk()
app = LanguageAPIApp(root)
root.mainloop()