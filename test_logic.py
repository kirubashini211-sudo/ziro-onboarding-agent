# Lightweight logic tests for the document classification rules.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import classify, mask_aadhaar

def test_classify_aadhaar():
    assert classify("Government of India Aadhaar Unique Identification", "sample.txt") == "Aadhaar"

def test_classify_degree():
    assert classify("Bachelor degree certificate awarded by university", "doc.txt") == "Degree Certificate"

def test_classify_experience():
    assert classify("This is an experience letter confirming employment", "doc.txt") == "Previous Experience Letter"

def test_mask_aadhaar():
    assert mask_aadhaar("1234 5678 9012") == "XXXX-XXXX-9012"
