#!/usr/bin/env python3
"""Guard the one colour rule that has broken a shipped build twice: alpha goes first."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vector_art import alpha_hex

CASES = [("#FFFFFF", 0x26, "#26FFFFFF"), ("#2F67F4", 0x00, "#002F67F4"),
         ("#0A0A12", 0xFF, "#FF0A0A12"), ("#abcdef", 0x80, "#80ABCDEF")]

bad = 0
for col, a, want in CASES:
    got = alpha_hex(col, a)
    if got != want:
        print("FAIL %s@%02X -> %s, wanted %s" % (col, a, got, want)); bad += 1
    if not re.match(r"^#[0-9A-F]{8}$", got):
        print("FAIL %s@%02X -> %s is not #AARRGGBB" % (col, a, got)); bad += 1
print("test_alpha: %d case(s) failed" % bad)
sys.exit(1 if bad else 0)
