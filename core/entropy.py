import math
import string

def entropy_bits(password: str) -> float:
    """Estimate Shannon-style search entropy from the observed character pool."""
    if not password:
        return 0.0
    pool = 0
    if any(c.islower() for c in password): pool += 26
    if any(c.isupper() for c in password): pool += 26
    if any(c.isdigit() for c in password): pool += 10
    if any(c in string.punctuation for c in password): pool += len(string.punctuation)
    if any(not c.isalnum() and c not in string.punctuation for c in password):
        pool +=  UnicodePoolSize(password)
    return len(password) * math.log2(max(pool, 1))

def UnicodePoolSize(value: str) -> int:
    return 100 if any(ord(c) > 127 for c in value) else 0

def strength_label(bits: float) -> str:
    if bits < 28: return "Very weak"
    if bits < 36: return "Weak"
    if bits < 60: return "Fair"
    if bits < 80: return "Strong"
    return "Very strong"
