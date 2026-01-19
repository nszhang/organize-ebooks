#!/usr/bin/env python3
import re

# Test patterns on unmatched filenames
filenames = [
    "12040085.pdf",
    "Challenging Problems In Geometry Alfred Posamentier.pdf",
    "Data Structures & Algorithms in Python.mobi",
    "Perl Pocket Reference, 5th Edition.pdf",
    "[Lu_Xun]_Selected_Works(BookZZ.org)(1).pdf",
    "[Lu_Xun]_Selected_Works(BookZZ.org).pdf",
    "[Lu_Xun]_Selected_Works,_Vol._I(BookZZ.org).pdf",
    "[Lu_Xun]_Selected_Works,_Vol._II(BookZZ.org).pdf",
    "[Lu_Xun]_Selected_Works,_Vol._III(BookZZ.org).pdf",
    "[Lu_Xun]_Selected_Works,_Vol._IV(BookZZ.org).pdf",
]

# Proposed pattern for bracket-underscore files
pattern1 = r'^\[([^\]]+)\]_([^\(]+)\([^\)]+\)(?:\s*\(\d+\))?\.[a-z0-9]+$'
print("Testing pattern1:", pattern1)
for f in filenames:
    m = re.match(pattern1, f, re.IGNORECASE)
    if m:
        print(f"✓ {f}")
        print(f"  author: {m.group(1)}")
        print(f"  title: {m.group(2)}")
    else:
        print(f"✗ {f}")

# Pattern for title-only (no dash)
pattern2 = r'^([^\-]*?)\.[a-z0-9]+$'
print("\n\nTesting pattern2:", pattern2)
for f in filenames:
    m = re.match(pattern2, f, re.IGNORECASE)
    if m:
        print(f"✓ {f}")
        print(f"  title: {m.group(1)}")
    else:
        print(f"✗ {f}")

# Check if any have dash
print("\n\nChecking for dash:")
for f in filenames:
    if '-' in f:
        print(f"Has dash: {f}")