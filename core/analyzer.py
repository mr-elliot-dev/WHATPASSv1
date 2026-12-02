from collections import Counter
from .entropy import entropy_bits, strength_label

COMMON = {"password", "123456", "qwerty", "admin", "letmein", "welcome"}

def analyze_password(password: str) -> dict:
    if not isinstance(password, str):
        raise TypeError("Password must be text.")
    if not password:
        return {"length": 0, "entropy_bits": 0.0, "strength": "Very weak",
                "issues": ["Password is empty."], "score": 0}
    issues = []
    if len(password) < 12: issues.append("Use at least 12 characters.")
    if password.lower() in COMMON: issues.append("This is a commonly used password.")
    if password.isalpha() or password.isdigit(): issues.append("Avoid a single character class.")
    if len(set(password)) <= 3: issues.append("Very low character diversity.")
    if password.lower() in COMMON or len(password) < 8: score = 1
    else: score = min(5, max(1, round(entropy_bits(password) / 20)))
    bits = entropy_bits(password)
    return {"length": len(password), "entropy_bits": round(bits, 2),
            "strength": strength_label(bits), "issues": issues, "score": score}

def pattern_summary(password: str) -> dict:
    if not password: return {"length": 0, "classes": [], "repeated_characters": 0, "has_sequence": False}
    classes = []
    if any(c.islower() for c in password): classes.append("lowercase")
    if any(c.isupper() for c in password): classes.append("uppercase")
    if any(c.isdigit() for c in password): classes.append("digits")
    if any(not c.isalnum() for c in password): classes.append("symbols")
    counts = Counter(password)
    repeated = sum(n - 1 for n in counts.values() if n > 1)
    has_sequence = any(password[i:i+3].isdigit() and
                       int(password[i+1]) == int(password[i])+1 and
                       int(password[i+2]) == int(password[i+1])+1
                       for i in range(max(0, len(password)-2)))
    return {"length": len(password), "classes": classes,
            "repeated_characters": repeated, "has_sequence": has_sequence}
