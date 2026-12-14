"""Password analysis logic. Kept separate from the GUI so it is easy to test."""

import re

MAX_POINTS = 7

COMMON_PASSWORDS = {
    "password", "password1", "password123", "passw0rd", "admin", "admin123",
    "welcome", "welcome123", "letmein", "login", "iloveyou", "monkey", "dragon",
    "football", "baseball", "sunshine", "princess", "master", "trustno1",
    "starwars", "hello123", "qwerty", "qwerty123", "qwertyuiop", "abc123",
    "abcd1234", "111111", "000000", "123123", "123456", "1234567", "12345678",
    "123456789", "1234567890", "987654321", "11111111", "00000000",
}

# 10 to 13 digits, optionally starting with +, e.g. 9876543210 or +919876543210
PHONE_RE = re.compile(r"\+?\d{10,13}")


def _has_sequence(password, length=3):
    """Detect runs like 'abc', 'cba', '123' or '321'."""
    s = password.lower()
    for i in range(len(s) - length + 1):
        chunk = s[i:i + length]
        if not all(c.isalnum() for c in chunk):
            continue
        diffs = [ord(chunk[j + 1]) - ord(chunk[j]) for j in range(length - 1)]
        if all(d == 1 for d in diffs) or all(d == -1 for d in diffs):
            return True
    return False


def _level_for(points):
    if points <= 1:
        return "Very weak"
    if points == 2:
        return "Weak"
    if points <= 4:
        return "Fair"
    if points == 5:
        return "Good"
    return "Strong"


def analyze(password):
    """Return a dict describing the strength of a password."""
    issues = []       # mistakes found in the password
    suggestions = []  # how to fix them
    length = len(password)
    compact = re.sub(r"[\s\-()]", "", password)

    # Hard rejections: these passwords are never acceptable, whatever else they contain
    reason = None
    if password.lower() in COMMON_PASSWORDS:
        reason = "common"
        issues.append("This is a very common password that attackers try first.")
        suggestions.append("Never use this password. Pick something unique that nobody could guess.")
    elif PHONE_RE.fullmatch(compact):
        reason = "phone"
        issues.append("This looks like a phone number. Anyone who knows or guesses your number could crack it quickly.")
        suggestions.append("Don't use phone numbers, birthdays or other personal numbers. Use a phrase of 12+ mixed characters instead.")
    elif password.isdigit():
        reason = "numbers"
        issues.append("It contains only numbers, which is very easy to brute-force.")
        suggestions.append("Mix letters, numbers and symbols, and make it at least 12 characters long.")

    # Requirement checks
    checks = [
        ("At least 8 characters", length >= 8),
        ("At least 12 characters", length >= 12),
        ("Uppercase letter (A-Z)", bool(re.search(r"[A-Z]", password))),
        ("Lowercase letter (a-z)", bool(re.search(r"[a-z]", password))),
        ("Number (0-9)", bool(re.search(r"\d", password))),
        ("Special character (!@#$%...)", bool(re.search(r"[^A-Za-z0-9\s]", password))),
    ]
    points = sum(1 for _, ok in checks if ok)
    if length >= 16:
        points += 1  # bonus for long passwords

    if length < 8:
        issues.append(f"Too short: only {length} characters.")
        suggestions.append("Use at least 8 characters. 12 or more is much safer.")
    elif length < 12:
        suggestions.append("Make it at least 12 characters. Length matters most.")
    if not re.search(r"[A-Z]", password):
        issues.append("No uppercase letters.")
        suggestions.append("Add at least one capital letter (A-Z).")
    if not re.search(r"[a-z]", password):
        issues.append("No lowercase letters.")
        suggestions.append("Add at least one small letter (a-z).")
    if not re.search(r"\d", password):
        issues.append("No numbers.")
        suggestions.append("Add at least one number (0-9).")
    if not re.search(r"[^A-Za-z0-9\s]", password):
        issues.append("No special characters.")
        suggestions.append("Add a symbol such as ! @ # $ % &.")

    # Penalties for predictable patterns
    if re.search(r"(.)\1{2,}", password):
        points -= 1
        issues.append("Same character repeated three or more times (e.g. 'aaa' or '111').")
        suggestions.append("Avoid repeating the same character in a row.")
    if _has_sequence(password):
        points -= 1
        issues.append("Contains a sequence like 'abc' or '123'.")
        suggestions.append("Avoid running sequences of letters or numbers.")

    points = max(0, min(points, MAX_POINTS))
    if length < 8:
        points = min(points, 1)  # too short to be anything better than Very weak

    if reason:
        level = "Rejected"
        points = 0
    else:
        level = _level_for(points)

    return {
        "level": level,
        "rejected": reason is not None,
        "reason": reason,
        "points": points,
        "max_points": MAX_POINTS,
        "checks": checks,
        "issues": issues,
        "suggestions": suggestions,
    }
