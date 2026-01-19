#!/usr/bin/env python3
"""
Analyze filename patterns for remaining Unknown files.
"""
import sys
sys.path.insert(0, '.')
import re
from pathlib import Path
import os
import config

def test_patterns():
    unknown_dir = Path("/mnt/c/Books/organized/Unknown")
    if not unknown_dir.exists():
        print(f"Unknown directory not found: {unknown_dir}")
        return

    patterns = config.FILENAME_PATTERNS
    print(f"Loaded {len(patterns)} filename patterns")
    for i, pattern in enumerate(patterns):
        print(f"{i}: {pattern}")

    # Collect all files
    all_files = []
    for root, dirs, files in os.walk(unknown_dir):
        for f in files:
            all_files.append(Path(root) / f)

    print(f"\nFound {len(all_files)} files total")

    matched = 0
    unmatched = []

    for filepath in all_files:
        filename = filepath.name
        matched_pattern = False
        for i, pattern in enumerate(patterns):
            match = re.match(pattern, filename, re.IGNORECASE)
            if match:
                matched_pattern = True
                groups = match.groups()
                author = groups[0].strip() if len(groups) >= 1 else ""
                title = groups[1].strip() if len(groups) >= 2 else ""
                #print(f"✓ {filename}")
                #print(f"  Pattern {i}: author='{author}', title='{title}'")
                break
        if matched_pattern:
            matched += 1
        else:
            unmatched.append((filepath, filename))

    print(f"\nSummary: {matched} matched, {len(unmatched)} unmatched")

    if unmatched:
        print("\nFirst 20 unmatched filenames:")
        for filepath, filename in unmatched[:20]:
            print(f"  {filename}")
            # Also print parent directory to see author directory
            print(f"    dir: {filepath.parent.name}")
        if len(unmatched) > 20:
            print(f"  ... and {len(unmatched) - 20} more")

    # Analyze common patterns in unmatched
    print("\n\nAnalyzing unmatched patterns...")
    # Group by parent directory name (author slug)
    dir_counts = {}
    for filepath, filename in unmatched:
        dir_name = filepath.parent.name
        dir_counts[dir_name] = dir_counts.get(dir_name, 0) + 1

    print("Top directories with unmatched files:")
    for dir_name, count in sorted(dir_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {dir_name}: {count} files")

if __name__ == "__main__":
    test_patterns()