from core.analyzer import pattern_summary

def inspect_pattern(password: str) -> dict:
    return pattern_summary(password)
