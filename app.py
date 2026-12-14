"""Graphical password strength checker. Run with: python app.py"""

import tkinter as tk
from strength import analyze

BG = "#f4f6fb"
CARD = "#ffffff"
BORDER = "#d9dee7"
TEXT = "#1e2a3a"
MUTED = "#5c6b7a"
GOOD = "#2e7d32"
BAD = "#c62828"

LEVEL_COLORS = {
    "Rejected": "#c62828",
    "Very weak": "#e53935",
    "Weak": "#fb8c00",
    "Fair": "#fdd835",
    "Good": "#7cb342",
    "Strong": "#2e7d32",
}

REJECT_TEXT = {
    "common": "Rejected: common password",
    "phone": "Rejected: looks like a phone number",
    "numbers": "Rejected: numbers only",
}


class PasswordApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Password Strength Checker")
        self.geometry("560x760")
        self.minsize(520, 680)
        self.configure(bg=BG)

        self.password = tk.StringVar()
        self.show = tk.BooleanVar(value=False)
        self.password.trace_add("write", lambda *_: self.refresh())

        self._build()
        self.bar.bind("<Configure>", lambda _e: self.refresh())
        self.refresh()

    def _build(self):
        tk.Label(self, text="Password Strength Checker", font=("Segoe UI", 18, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(20, 2))
        tk.Label(self, text="Type a password to see how safe it is.",
                 font=("Segoe UI", 10), bg=BG, fg=MUTED).pack()

        card = tk.Frame(self, bg=CARD, padx=20, pady=16,
                        highlightbackground=BORDER, highlightthickness=1)
        card.pack(padx=24, pady=16, fill="x")

        self.entry = tk.Entry(card, textvariable=self.password, show="*",
                              font=("Consolas", 14), relief="solid", bd=1)
        self.entry.pack(fill="x", ipady=6)
        self.entry.focus_set()

        tk.Checkbutton(card, text="Show password", variable=self.show, command=self._toggle,
                       bg=CARD, activebackground=CARD, font=("Segoe UI", 9)
                       ).pack(anchor="w", pady=(6, 10))

        self.bar = tk.Canvas(card, height=16, bg="#e3e7ee", highlightthickness=0)
        self.bar.pack(fill="x")

        self.level_label = tk.Label(card, text="", font=("Segoe UI", 13, "bold"),
                                    bg=CARD, fg=TEXT, anchor="w")
        self.level_label.pack(fill="x", pady=(8, 0))

        self.checks_box = self._section("Requirements")
        self.issues_box = self._section("Mistakes found")
        self.tips_box = self._section("Suggestions to improve")

        tk.Label(self, text="Your password is never saved or sent anywhere.\nEverything runs on your computer.",
                 font=("Segoe UI", 9), bg=BG, fg=MUTED, justify="center").pack(side="bottom", pady=12)

    def _section(self, title):
        wrap = tk.Frame(self, bg=BG)
        wrap.pack(padx=24, fill="x", pady=(0, 10))
        tk.Label(wrap, text=title, font=("Segoe UI", 11, "bold"),
                 bg=BG, fg=TEXT, anchor="w").pack(fill="x")
        body = tk.Frame(wrap, bg=CARD, padx=14, pady=10,
                        highlightbackground=BORDER, highlightthickness=1)
        body.pack(fill="x", pady=(4, 0))
        return body

    def _toggle(self):
        self.entry.config(show="" if self.show.get() else "*")

    @staticmethod
    def _clear(frame):
        for child in frame.winfo_children():
            child.destroy()

    @staticmethod
    def _line(parent, text, color=TEXT, bold=False):
        font = ("Segoe UI", 10, "bold") if bold else ("Segoe UI", 10)
        tk.Label(parent, text=text, font=font, bg=CARD, fg=color,
                 anchor="w", justify="left", wraplength=470).pack(fill="x", pady=2)

    def refresh(self):
        pw = self.password.get()
        for box in (self.checks_box, self.issues_box, self.tips_box):
            self._clear(box)
        self.bar.delete("all")

        if not pw:
            self.level_label.config(text="Enter a password", fg=MUTED)
            self._line(self.checks_box, "Requirements will appear here as you type.", MUTED)
            self._line(self.issues_box, "No password entered yet.", MUTED)
            self._line(self.tips_box, "Tips will appear here once you start typing.", MUTED)
            return

        result = analyze(pw)
        width = self.bar.winfo_width() or 480
        color = LEVEL_COLORS[result["level"]]
        fraction = 0 if result["rejected"] else result["points"] / result["max_points"]
        self.bar.create_rectangle(0, 0, width * fraction, 16, fill=color, width=0)

        if result["rejected"]:
            self.level_label.config(text=REJECT_TEXT[result["reason"]], fg=BAD)
        else:
            self.level_label.config(text=f"Strength: {result['level']}", fg=TEXT)

        for label, ok in result["checks"]:
            mark = "✔" if ok else "✘"
            self._line(self.checks_box, f"{mark}  {label}", GOOD if ok else BAD)

        if result["issues"]:
            for issue in result["issues"]:
                self._line(self.issues_box, f"•  {issue}", BAD)
        else:
            self._line(self.issues_box, "No mistakes found.", GOOD)

        if result["suggestions"]:
            for tip in result["suggestions"]:
                self._line(self.tips_box, f"•  {tip}", TEXT)
        else:
            self._line(self.tips_box, "Nothing to improve. Keep it private and don't reuse it.", GOOD)


if __name__ == "__main__":
    PasswordApp().mainloop()
