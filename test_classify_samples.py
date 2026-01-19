#!/usr/bin/env python3
"""
Test classification on sample files from Unknown folder.
"""
import sys
sys.path.insert(0, '.')
from organize_books import BookMetadata, MetadataExtractor
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)

# Sample files from Unknown
sample_files = [
    "/mnt/c/Books/organized/Unknown/aeschylus/Aeschylus - The Oresteia.epub",
    "/mnt/c/Books/organized/Unknown/albert-camus/Albert Camus - The Myth of Sisyphus_ And Other Essays.azw3",
    "/mnt/c/Books/organized/Unknown/alfred-north-whitehead/Alfred North Whitehead - The axioms of projective geometry-Nabu Press.djvu",
    "/mnt/c/Books/organized/Unknown/andreas-m-antonopoulos/Andreas M. Antonopoulos - Mastering Bitcoin.pdf",
    "/mnt/c/Books/organized/Unknown/a/A - COLD.pdf",  # weird one
]

for filepath in sample_files:
    path = Path(filepath)
    if not path.exists():
        print(f"File not found: {filepath}")
        continue

    print(f"\nProcessing: {path.name}")
    book = BookMetadata(path)

    # Try to extract metadata
    success = MetadataExtractor.extract(book)
    print(f"  Metadata extraction success: {success}")
    print(f"  Author: '{book.author}'")
    print(f"  Title: '{book.title}'")
    print(f"  Subject from metadata: '{book.subject}'")

    # Normalize
    book.normalize()
    print(f"  Normalized author: '{book.normalized_author}'")

    # Infer subject
    subject = book.infer_subject()
    print(f"  Inferred subject: {subject}")