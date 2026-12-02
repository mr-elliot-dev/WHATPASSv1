import re
from itertools import product

LEET_MAP = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$", "t": "7"})
SEPARATORS = ["", "_", "-"]
SUFFIXES = ["", "1", "12", "123", "2026", "!", "@", "#"]

def _clean_tokens(tokens: list[str]) -> list[str]:
    cleaned = []
    for token in tokens:
        value = re.sub(r"[^A-Za-z0-9_-]", "", token.strip())
        if value and value not in cleaned:
            cleaned.append(value[:24])
    return cleaned

def generate_synthetic_candidates(tokens: list[str], limit: int = 1000,
                                   include_leet: bool = True) -> list[str]:
    """Create bounded lab-only candidates from synthetic tokens supplied by the operator."""
    if not 1 <= limit <= 50000:
        raise ValueError("Limit must be between 1 and 50000.")
    cleaned = _clean_tokens(tokens)
    if not cleaned:
        raise ValueError("Provide at least one synthetic lab token.")
    candidates = []
    seen = set()

    def add(value: str):
        if value and value not in seen and len(candidates) < limit:
            seen.add(value)
            candidates.append(value)

    for token in cleaned:
        variants = [token, token.lower(), token.upper(), token.capitalize()]
        if include_leet:
            variants.append(token.lower().translate(LEET_MAP))
        for base in variants:
            for suffix in SUFFIXES:
                add(base + suffix)
                if len(candidates) >= limit:
                    return candidates

    for left, right in product(cleaned, repeat=2):
        if left == right:
            continue
        for separator in SEPARATORS:
            add(left + separator + right)
            if len(candidates) >= limit:
                return candidates
    return candidates
