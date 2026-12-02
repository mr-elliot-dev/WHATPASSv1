from core.analyzer import analyze_password

def audit_password(password: str, min_length: int = 12, require_upper: bool = True,
                   require_lower: bool = True, require_digit: bool = True,
                   require_symbol: bool = True) -> dict:
    result = analyze_password(password)
    checks = {
        "minimum_length": len(password) >= min_length,
        "uppercase": (not require_upper) or any(c.isupper() for c in password),
        "lowercase": (not require_lower) or any(c.islower() for c in password),
        "digit": (not require_digit) or any(c.isdigit() for c in password),
        "symbol": (not require_symbol) or any(not c.isalnum() for c in password),
    }
    return {"checks": checks, "passed": all(checks.values()), "analysis": result}
