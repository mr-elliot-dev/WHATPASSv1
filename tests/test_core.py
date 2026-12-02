from core.entropy import entropy_bits
from core.analyzer import analyze_password, pattern_summary
from core.generator import generate_synthetic_candidates
from modules.audit import audit_password

def test_entropy_empty():
    assert entropy_bits("") == 0

def test_analysis_flags_short_password():
    assert analyze_password("abc")["strength"] == "Very weak"

def test_generator_deduplicates():
    result = generate_synthetic_candidates(["lab", "lab"], 20)
    assert len(result) == len(set(result))
    assert result

def test_policy_requires_length():
    assert not audit_password("short")["passed"]

def test_pattern_detects_classes():
    assert "digits" in pattern_summary("Lab123!")["classes"]
