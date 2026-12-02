from pathlib import Path
from core.generator import generate_synthetic_candidates

def create_wordlist(tokens: list[str], limit: int = 1000) -> list[str]:
    return generate_synthetic_candidates(tokens, limit)

def save_wordlist(words: list[str], path: str) -> Path:
    target = Path(path).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\\n".join(words) + ("\\n" if words else ""), encoding="utf-8")
    return target
