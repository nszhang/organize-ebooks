#!/usr/bin/env python3
"""
Test new filename patterns.
"""
import sys
sys.path.insert(0, '.')
from organize_books import BookMetadata, FilenameParser
from pathlib import Path
import os

def main():
    unknown_dir = Path("/mnt/c/Books/organized/Unknown")
    # Get all files
    all_files = []
    for root, dirs, files in os.walk(unknown_dir):
        for f in files:
            all_files.append(Path(root) / f)

    print(f"Total files: {len(all_files)}")

    matched = 0
    unmatched = []

    for filepath in all_files:
        book = BookMetadata(filepath)
        success = FilenameParser.parse(book)
        if success:
            matched += 1
            print(f"✓ {book.filename}")
            print(f"  author: '{book.author}'")
            print(f"  title: '{book.title}'")
            # Also normalize and infer subject
            book.normalize()
            from organize_books import wikipedia_lookup
            import config
            subject = book.infer_subject()
            print(f"  inferred subject: {subject}")
        else:
            unmatched.append(book.filename)
            print(f"✗ {book.filename}")

    print(f"\nSummary: {matched} matched, {len(unmatched)} unmatched")

if __name__ == "__main__":
    main()