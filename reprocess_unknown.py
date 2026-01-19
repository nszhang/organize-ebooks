#!/usr/bin/env python3
"""
Reprocess books in Unknown folder using Wikipedia classification.
"""

import os
import sys
import shutil
import logging
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# Add current directory to path to import organize_books modules
sys.path.insert(0, str(Path(__file__).parent))

import config
from organize_books import BookMetadata, MetadataExtractor, FilenameParser, wikipedia_lookup, logger
from slugify import slugify

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    datefmt=config.LOG_DATE_FORMAT,
    handlers=[
        logging.StreamHandler()
    ]
)

# Paths
UNKNOWN_DIR = config.TARGET_DIR / "Unknown"
SUBJECT_DIRS = [
    "Art", "History", "Literature", "Philosophy", "Politics",
    "Religion", "Science", "Technology", "Unknown"
]

def extract_author_from_directory(dirname: str) -> Optional[str]:
    """
    Attempt to extract author name from slugified directory name.
    Very basic - just replace hyphens with spaces and title case.
    """
    if not dirname or dirname == 'a' or dirname == 'an':
        return None

    # Remove common prefixes/suffixes
    if dirname.endswith('-t'):
        dirname = dirname[:-2]

    # Replace hyphens with spaces
    author = dirname.replace('-', ' ')

    # Simple title case (capitalize each word)
    author = ' '.join(word.capitalize() for word in author.split())

    return author

def process_file(filepath: Path, dry_run: bool = True) -> Tuple[bool, str, Optional[str]]:
    """
    Process a single file from Unknown folder.
    Returns (success, message, target_path)
    """
    try:
        # Create book metadata
        book = BookMetadata(filepath)

        # Extract metadata (same logic as original organizer)
        metadata_found = MetadataExtractor.extract(book)

        # If metadata extraction failed or incomplete, parse filename
        if not metadata_found or not book.author or not book.title:
            FilenameParser.parse(book)

        # If still no author, try to infer from directory name
        if not book.author:
            author_dir = filepath.parent.name
            inferred_author = extract_author_from_directory(author_dir)
            if inferred_author:
                book.author = inferred_author
                # Use filename without extension as title if title is missing
                if not book.title:
                    book.title = filepath.stem
                logger.debug(f"Inferred author '{inferred_author}' from directory name")
            else:
                logger.warning(f"Could not extract metadata or infer author for {filepath}")
                return (False, f"Metadata extraction failed for {filepath.name}", None)

        # Normalize
        book.normalize()

        # Infer subject
        subject = book.infer_subject()
        if subject == config.DEFAULT_SUBJECT:
            logger.debug(f"Could not determine subject for {filepath.name}, keeping in Unknown")
            return (False, f"Could not determine subject for {filepath.name}", None)

        # Determine target directory
        if not book.normalized_author:
            logger.warning(f"No author for {filepath.name}, cannot organize")
            return (False, f"No author for {filepath.name}", None)

        # Create author directory name using slugify
        author_dir = slugify(book.author)
        if not author_dir:
            author_dir = "unknown-author"

        target_dir = config.TARGET_DIR / subject / author_dir
        target_path = target_dir / filepath.name

        # Check if target already exists
        if target_path.exists():
            # Compare file sizes and modification dates
            source_stat = filepath.stat()
            target_stat = target_path.stat()

            if source_stat.st_size == target_stat.st_size:
                logger.info(f"File already exists at {target_path}, identical size")
                return (True, f"File already exists at {target_path}", str(target_path))
            else:
                logger.warning(f"File already exists at {target_path} with different size")
                # Create unique filename
                stem = filepath.stem
                suffix = filepath.suffix
                counter = 1
                while target_path.exists():
                    new_name = f"{stem}_{counter}{suffix}"
                    target_path = target_dir / new_name
                    counter += 1
                logger.info(f"Will use unique name: {target_path.name}")

        # Move the file
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(filepath), str(target_path))
            logger.info(f"Moved {filepath} to {target_path}")
        else:
            logger.info(f"[DRY RUN] Would move {filepath} to {target_path}")

        return (True, f"Would move to {subject}/{author_dir}/", str(target_path))

    except Exception as e:
        logger.error(f"Error processing {filepath}: {e}")
        return (False, f"Error: {e}", None)

def clean_empty_directories(root_dir: Path, dry_run: bool = True):
    """Remove empty directories starting from deepest level."""
    removed = []
    for dirpath, dirnames, filenames in os.walk(root_dir, topdown=False):
        path = Path(dirpath)
        if path == root_dir:
            continue
        if not dirnames and not filenames:
            if not dry_run:
                try:
                    path.rmdir()
                    removed.append(str(path))
                    logger.debug(f"Removed empty directory: {path}")
                except OSError as e:
                    logger.warning(f"Could not remove directory {path}: {e}")
            else:
                logger.debug(f"[DRY RUN] Would remove empty directory: {path}")
    return removed

def main():
    parser = argparse.ArgumentParser(description='Reprocess Unknown folder books')
    parser.add_argument('--dry-run', action='store_true', default=False,
                       help='Dry run (default: False)')
    parser.add_argument('--force', action='store_true', default=False,
                       help='Force move even if target exists')
    parser.add_argument('--limit', type=int, default=0,
                       help='Limit processing to N files (for testing)')
    args = parser.parse_args()

    if not UNKNOWN_DIR.exists():
        logger.error(f"Unknown directory not found: {UNKNOWN_DIR}")
        return 1

    logger.info(f"Reprocessing Unknown folder: {UNKNOWN_DIR}")
    logger.info(f"Dry run: {args.dry_run}")
    if args.limit:
        logger.info(f"Limit: {args.limit} files")

    # Collect all files
    all_files = []
    for root, dirs, files in os.walk(UNKNOWN_DIR):
        for file in files:
            filepath = Path(root) / file
            all_files.append(filepath)

    logger.info(f"Found {len(all_files)} files to process")

    # Process files
    processed = 0
    succeeded = 0
    failed = 0

    for filepath in all_files:
        if args.limit and processed >= args.limit:
            logger.info(f"Reached limit of {args.limit} files")
            break

        processed += 1
        logger.debug(f"Processing {filepath.relative_to(UNKNOWN_DIR)}")

        success, message, target_path = process_file(filepath, dry_run=args.dry_run)
        if success:
            succeeded += 1
            logger.info(f"✓ {message}")
        else:
            failed += 1
            logger.warning(f"✗ {message}")

    # Clean up empty directories
    if succeeded > 0 and not args.dry_run:
        logger.info("Cleaning up empty directories...")
        removed = clean_empty_directories(UNKNOWN_DIR, dry_run=args.dry_run)
        if removed:
            logger.info(f"Removed {len(removed)} empty directories")

    logger.info(f"Processing complete: {succeeded} succeeded, {failed} failed out of {processed} processed")

    if args.dry_run:
        logger.info("This was a dry run. Omit --dry-run flag to actually move files.")

    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())