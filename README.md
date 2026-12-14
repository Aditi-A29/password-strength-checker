# Password Strength Checker

A small Python app that checks how strong a password is. It shows which
requirements are met, lists the mistakes it finds, gives suggestions to
improve, and rejects common passwords, numbers-only passwords and phone numbers.

## Features
- Live strength meter that updates as you type
- Requirement checklist: length, uppercase, lowercase, numbers, special characters
- Lists mistakes and gives a fix for each one
- Rejects common passwords (e.g. `password`, `123456`, `qwerty`)
- Rejects numbers-only passwords and phone-number-like passwords
- Detects repeated characters (`aaa`) and sequences (`abc`, `123`)
- Show/hide password toggle
- Runs fully offline; the password is never saved or sent anywhere

## Requirements
- Python 3.8 or newer (Tkinter is included with most Python installs)

## How to run
```bash
python app.py
```

## Run the tests
```bash
python -m unittest test_strength -v
```

## Project structure
```
password-strength-checker/
├── app.py            # Graphical interface (Tkinter)
├── strength.py       # Strength rules and analysis (no GUI code)
├── test_strength.py  # Unit tests
├── README.md
└── .gitignore
```

## How the score works
Each of the 6 requirements gives 1 point, and a 16+ character password gets 1 bonus point.
Repeated characters and sequences take away 1 point each.

| Points | Strength  |
|--------|-----------|
| 0-1    | Very weak |
| 2      | Weak      |
| 3-4    | Fair      |
| 5      | Good      |
| 6-7    | Strong    |

Common passwords, phone numbers and numbers-only passwords are always rejected.
