#!/usr/bin/env python3
"""
E-book organizer for /mnt/c/Books/unprocessed
Organizes e-books by subject and author, handles duplicates, and creates clean directory structure.
"""

import os
import re
import shutil
import zipfile
import rarfile
import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Set
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing

import PyPDF2
from fuzzywuzzy import fuzz
from slugify import slugify
from tqdm import tqdm

import config
import json
import time
from typing import Dict, List, Optional, Tuple, Set, Any

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    datefmt=config.LOG_DATE_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# LLM-based classifier
try:
    from llm_classifier import classify_author as llm_classify_author
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    llm_classify_author = None
    logger.debug("LLM classifier not available. Install with 'pip install python-dotenv requests' for LLM-based author classification.")

try:
    import wikipedia
    import wikipedia.exceptions
    WIKIPEDIA_AVAILABLE = True
except ImportError:
    WIKIPEDIA_AVAILABLE = False
    logger.warning("Wikipedia module not available. Install with 'pip install wikipedia' for dynamic author classification.")

# Cache file for Wikipedia lookups
WIKIPEDIA_CACHE_FILE = Path(__file__).parent / "wikipedia_cache.json"

# Mapping from Wikipedia occupations/categories to subject categories
OCCUPATION_TO_SUBJECT = {
    # Philosophy
    'philosopher': 'philosophy',
    'philosophy': 'philosophy',
    'logician': 'philosophy',
    'ethicist': 'philosophy',
    'metaphysics': 'philosophy',
    'epistemology': 'philosophy',

    # Literature
    'writer': 'literature',
    'author': 'literature',
    'novelist': 'literature',
    'poet': 'literature',
    'playwright': 'literature',
    'dramatist': 'literature',
    'essayist': 'literature',
    'literary critic': 'literature',
    'journalist': 'literature',
    'biographer': 'literature',

    # Science
    'scientist': 'science',
    'physicist': 'science',
    'chemist': 'science',
    'biologist': 'science',
    'mathematician': 'science',
    'astronomer': 'science',
    'geologist': 'science',
    'engineer': 'science',
    'inventor': 'science',

    # Art
    'artist': 'art',
    'painter': 'art',
    'sculptor': 'art',
    'musician': 'art',
    'composer': 'art',
    'architect': 'art',
    'photographer': 'art',
    'designer': 'art',
    'filmmaker': 'art',
    'actor': 'art',

    # Religion
    'theologian': 'religion',
    'clergy': 'religion',
    'priest': 'religion',
    'rabbi': 'religion',
    'imam': 'religion',
    'religious': 'religion',

    # Politics
    'politician': 'politics',
    'statesman': 'politics',
    'diplomat': 'politics',
    'lawyer': 'politics',
    'judge': 'politics',
    'economist': 'politics',
    'sociologist': 'politics',
    'psychologist': 'politics',

    # History
    'historian': 'history',
    'archaeologist': 'history',

    # Technology
    'computer scientist': 'technology',
    'programmer': 'technology',
    'software engineer': 'technology',
    'entrepreneur': 'technology',
    'businessperson': 'technology',
}

# Priority order for occupations (higher priority first)
OCCUPATION_PRIORITY = [
    # Philosophy
    'philosopher', 'philosophy', 'logician', 'ethicist', 'metaphysics', 'epistemology',
    # Literature
    'writer', 'author', 'novelist', 'poet', 'playwright', 'dramatist', 'essayist', 'literary critic', 'journalist', 'biographer',
    # Art
    'artist', 'painter', 'sculptor', 'musician', 'composer', 'architect', 'photographer', 'designer', 'filmmaker', 'actor',
    # Science
    'scientist', 'physicist', 'chemist', 'biologist', 'mathematician', 'astronomer', 'geologist', 'engineer', 'inventor',
    # Religion
    'theologian', 'clergy', 'priest', 'rabbi', 'imam', 'religious',
    # Politics
    'politician', 'statesman', 'diplomat', 'lawyer', 'judge', 'economist', 'sociologist', 'psychologist',
    # History
    'historian', 'archaeologist',
    # Technology
    'computer scientist', 'programmer', 'software engineer', 'entrepreneur', 'businessperson',
]


class WikipediaLookup:
    """Handle Wikipedia API lookups with caching."""

    def __init__(self):
        self.cache = self._load_cache()
        self._setup_wikipedia()
        self.last_request_time = 0.0
        self.MIN_REQUEST_INTERVAL = 1.0  # seconds

    def _setup_wikipedia(self):
        """Configure Wikipedia library settings."""
        if not WIKIPEDIA_AVAILABLE:
            return
        # Set language to English
        wikipedia.set_lang("en")
        # Set rate limit - be polite to Wikipedia servers
        # Note: Disabled due to bug in wikipedia library (datetime + float error)
        # wikipedia.set_rate_limiting(True, min_wait=1.0)

    def _wait_if_needed(self):
        """Wait to respect rate limiting."""
        if not WIKIPEDIA_AVAILABLE:
            return
        elapsed = time.time() - self.last_request_time
        if elapsed < self.MIN_REQUEST_INTERVAL:
            time.sleep(self.MIN_REQUEST_INTERVAL - elapsed)
        self.last_request_time = time.time()

    def _load_cache(self) -> Dict[str, str]:
        """Load cache from JSON file."""
        if WIKIPEDIA_CACHE_FILE.exists():
            try:
                with open(WIKIPEDIA_CACHE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Failed to load Wikipedia cache: {e}")
                return {}
        return {}

    def _save_cache(self):
        """Save cache to JSON file."""
        try:
            with open(WIKIPEDIA_CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False)
        except IOError as e:
            logger.warning(f"Failed to save Wikipedia cache: {e}")

    def get_subject_for_author(self, author_name: str) -> Optional[str]:
        """
        Get subject category for an author using Wikipedia data.
        Returns None if not found or Wikipedia unavailable.
        """
        if not WIKIPEDIA_AVAILABLE:
            logger.debug(f"Wikipedia module not available, skipping lookup for {author_name}")
            return None

        # Check cache first
        normalized_author = author_name.lower().strip()
        if normalized_author in self.cache:
            logger.debug(f"Cache hit for author: {author_name}")
            return self.cache[normalized_author]

        logger.debug(f"Querying Wikipedia for author: {author_name}")
        subject = self._query_wikipedia(author_name)

        # Cache the result (even if None to avoid repeated failed lookups)
        self.cache[normalized_author] = subject
        self._save_cache()

        return subject

    def _query_wikipedia(self, author_name: str) -> Optional[str]:
        """Query Wikipedia API for author information."""
        try:
            # Rate limiting
            self._wait_if_needed()
            # Search for pages matching author name
            search_results = wikipedia.search(author_name, results=5)
            if not search_results:
                logger.debug(f"No Wikipedia search results for {author_name}")
                return None

            # Try to find a page that seems to be about the author
            # (often the first result is correct)
            for page_title in search_results:
                try:
                    page = wikipedia.page(page_title, auto_suggest=False)
                    # Extract categories
                    categories = page.categories

                    # Skip pages that don't match the author name
                    if not self._author_matches_page_title(author_name, page_title):
                        logger.debug(f"Page {page_title} doesn't match author name {author_name}, skipping")
                        continue

                    # Skip non-person pages
                    if not self._is_person_page(categories):
                        logger.debug(f"Page {page_title} does not appear to be about a person, skipping")
                        continue

                    # Try to determine occupation from categories
                    occupation = self._extract_occupation_from_categories(categories)
                    if occupation:
                        subject = self._occupation_to_subject(occupation)
                        if subject:
                            logger.debug(f"Found occupation '{occupation}' for {author_name} -> subject {subject}")
                            return subject

                except wikipedia.exceptions.DisambiguationError as e:
                    # This is a disambiguation page, skip
                    continue
                except wikipedia.exceptions.PageError:
                    # Page doesn't exist, try next result
                    continue
                except Exception as e:
                    logger.debug(f"Error processing Wikipedia page {page_title}: {e}")
                    continue

            # If we get here, no suitable page found
            logger.debug(f"No suitable Wikipedia page found for {author_name}")
            return None

        except Exception as e:
            logger.warning(f"Error querying Wikipedia for {author_name}: {e}")
            return None

    def _is_person_page(self, categories: List[str]) -> bool:
        """Check if Wikipedia page is about a person."""
        for category in categories:
            category_lower = category.lower()
            # Person pages often have categories like "births", "deaths", "people"
            if any(person_indicator in category_lower for person_indicator in
                   [' births', ' deaths', ' people', ' philosophers', ' writers', ' artists', ' scientists']):
                return True
        return False

    def _author_matches_page_title(self, author_name: str, page_title: str) -> bool:
        """Check if page title likely refers to the author."""
        # Convert to lowercase for comparison
        author_lower = author_name.lower()
        page_lower = page_title.lower()

        # Split into words, remove common words
        author_words = [w for w in author_lower.split() if w not in ['the', 'of', 'and', 'de', 'la', 'le']]
        page_words = page_lower.split()

        # Check if any author word appears in page title (excluding very short words)
        for word in author_words:
            if len(word) > 2 and word in page_lower:
                return True

        # Special handling for names like "Leonardo da Vinci"
        # Check if last word of author appears in page title
        if author_words:
            last_word = author_words[-1]
            if len(last_word) > 2 and last_word in page_lower:
                return True

        return False

    def _extract_occupation_from_categories(self, categories: List[str]) -> Optional[str]:
        """Extract occupation from Wikipedia category names using priority order."""
        # First, normalize categories: remove "Category:" prefix, lowercase
        normalized_categories = []
        for category in categories:
            if ':' in category:
                category = category.split(':', 1)[1].strip().lower()
            else:
                category = category.lower()
            normalized_categories.append(category)

        # Check each category for occupation keywords in priority order
        for occupation in OCCUPATION_PRIORITY:
            for category in normalized_categories:
                # Check if occupation appears in category (allowing for plurals)
                if occupation in category:
                    return occupation
                # Also check plural form (occupation + 's')
                if occupation + 's' in category:
                    return occupation
                # Check for hyphenated or combined forms
                if occupation.replace(' ', '_') in category:
                    return occupation
                if occupation.replace(' ', '-') in category:
                    return occupation

        return None

    def _occupation_to_subject(self, occupation: str) -> Optional[str]:
        """Map occupation to subject category."""
        return OCCUPATION_TO_SUBJECT.get(occupation)


# Global Wikipedia lookup instance
wikipedia_lookup = WikipediaLookup()


class BookMetadata:
    """Container for book metadata extracted from files."""

    def __init__(self, filepath: Path):
        self.filepath = filepath
        self.filename = filepath.name
        self.extension = filepath.suffix.lower()
        self.modification_date = datetime.fromtimestamp(filepath.stat().st_mtime)

        # Metadata fields
        self.author = ""
        self.title = ""
        self.subject = ""
        self.year = ""
        self.publisher = ""

        # Normalized versions for comparison
        self.normalized_author = ""
        self.normalized_title = ""

        # Processing flags
        self.is_duplicate = False
        self.keep_copy = True

    def __repr__(self):
        return f"BookMetadata({self.filename}, author={self.author}, title={self.title})"

    def normalize(self):
        """Normalize author and title for comparison."""
        if self.author:
            # Clean author name first (format, remove extra info)
            self.author = self._clean_author_name(self.author)
            self.normalized_author = self._normalize_text(self.author)
        if self.title:
            self.normalized_title = self._normalize_text(self.title)

    def _clean_author_name(self, author: str) -> str:
        """Clean and format author name for directory naming."""
        if not author or not isinstance(author, str):
            # Return empty string if author is None, empty, or not a string (e.g., IndirectObject)
            return '' if not author else str(author) if author != '' else ''

        # Remove any bracketed content at beginning (should already be handled by regex)
        author = re.sub(r'^\[[^\]]*\]\s*', '', author)

        # Handle multiple authors (separated by _, &, or ,)
        # For directory naming, take first author only
        if '_' in author:
            # Split by underscore, take first part
            author = author.split('_')[0]
        elif ' & ' in author:
            # Split by ampersand, take first part
            author = author.split(' & ')[0]
        elif ' and ' in author:
            # Split by 'and', take first part
            author = author.split(' and ')[0]

        # Clean up: remove extra spaces
        author = author.strip()

        # Apply cleanup patterns (similar to _normalize_text but for display)
        # Remove parenthetical content like "(author)", "(translator)", etc.
        author = re.sub(r'\([^)]*\)', '', author)

        # Remove trailing punctuation
        author = re.sub(r'[.,;]+$', '', author)

        # Remove multiple spaces
        author = re.sub(r'\s+', ' ', author).strip()

        # Convert "Lastname, Firstname Middle" to "Firstname Lastname"
        # Handle pattern like "Chekhov, Anton Pavlovich"
        match = re.match(r'^([^,]+),\s*(.+)$', author)
        if match:
            lastname = match.group(1).strip()
            firstnames = match.group(2).strip()
            # Take only first firstname for simplicity (e.g., "Anton" from "Anton Pavlovich")
            firstname_parts = firstnames.split()
            if firstname_parts:
                firstname = firstname_parts[0]
                author = f"{firstname} {lastname}"
            else:
                author = f"{firstnames} {lastname}"
        else:
            # Even if not "Lastname, Firstname" format, clean up
            # Remove any remaining parentheticals (in case they were missed)
            author = re.sub(r'\([^)]*\)', '', author)
            author = re.sub(r'[.,;]+$', '', author)
            author = re.sub(r'\s+', ' ', author).strip()

        return author

    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison."""
        if not text or not isinstance(text, str):
            # Return empty string if text is None, empty, or not a string (e.g., IndirectObject)
            return '' if not text else str(text) if text != '' else ''

        # Convert to lowercase, remove extra spaces, special chars
        text = text.lower().strip()
        for pattern, replacement in config.CLEANUP_PATTERNS:
            text = re.sub(pattern, replacement, text)
        return text

    def infer_subject(self) -> str:
        """Infer subject from metadata or filename.

        Priority order:
        1. LLM classification (GLM API) - most accurate
        2. Author mapping (static or Wikipedia)
        3. Subject metadata keywords
        4. Title keywords
        5. Default (Unknown)
        """
        # Check author mapping first (highest priority)
        if self.normalized_author:
            # First try LLM classification if available
            if LLM_AVAILABLE and llm_classify_author:
                subject = llm_classify_author(self.normalized_author)
                if subject:
                    logger.debug(f"LLM classified {self.normalized_author} as {subject}")
                    return subject.capitalize()

            # Then try dynamic Wikipedia lookup if enabled
            if config.ENABLE_WIKIPEDIA_LOOKUP:
                subject = wikipedia_lookup.get_subject_for_author(self.normalized_author)
                if subject:
                    logger.debug(f"Wikipedia lookup classified {self.normalized_author} as {subject}")
                    return subject.capitalize()

            # Fallback to static mapping
            subject = config.AUTHOR_SUBJECT_MAPPING.get(self.normalized_author)
            if subject:
                logger.debug(f"Static mapping classified {self.normalized_author} as {subject}")
                return subject.capitalize()

        # Check subject metadata for keywords
        if self.subject:
            normalized_subject = self.subject.lower()
            for subject, keywords in config.SUBJECT_KEYWORDS.items():
                for keyword in keywords:
                    if keyword in normalized_subject:
                        return subject.capitalize()

        # Check title for keywords
        if self.title:
            normalized_title = self.title.lower()
            for subject, keywords in config.SUBJECT_KEYWORDS.items():
                for keyword in keywords:
                    if keyword in normalized_title:
                        return subject.capitalize()

        return config.DEFAULT_SUBJECT


class MetadataExtractor:
    """Extract metadata from various e-book formats."""

    @staticmethod
    def extract(book: BookMetadata) -> bool:
        """Extract metadata based on file extension."""
        extractors = {
            '.epub': MetadataExtractor._extract_epub,
            '.pdf': MetadataExtractor._extract_pdf,
            '.mobi': MetadataExtractor._extract_mobi,
            '.azw3': MetadataExtractor._extract_azw3,
            '.djvu': MetadataExtractor._extract_djvu,
            '.txt': MetadataExtractor._extract_txt,
            '.rar': MetadataExtractor._extract_rar,
        }

        extractor = extractors.get(book.extension)
        if extractor:
            return extractor(book)
        return False

    @staticmethod
    def _extract_epub(book: BookMetadata) -> bool:
        """Extract metadata from EPUB file."""
        try:
            # EPUB is a ZIP archive with metadata in META-INF/container.xml
            with zipfile.ZipFile(book.filepath, 'r') as epub:
                # Look for OPF file (contains metadata)
                container_content = epub.read('META-INF/container.xml').decode('utf-8')
                root = ET.fromstring(container_content)

                # Find OPF file path
                ns = {'ns': 'urn:oasis:names:tc:opendocument:xmlns:container'}
                opf_path = root.find('.//ns:rootfile', ns).get('full-path')

                # Read OPF file
                opf_content = epub.read(opf_path).decode('utf-8')
                opf_root = ET.fromstring(opf_content)

                # Extract metadata from DC namespace
                dc_ns = {'dc': 'http://purl.org/dc/elements/1.1/'}

                author_elem = opf_root.find('.//dc:creator', dc_ns)
                if author_elem is not None:
                    book.author = author_elem.text or ""

                title_elem = opf_root.find('.//dc:title', dc_ns)
                if title_elem is not None:
                    book.title = title_elem.text or ""

                subject_elem = opf_root.find('.//dc:subject', dc_ns)
                if subject_elem is not None:
                    book.subject = subject_elem.text or ""

                # Extract publisher
                publisher_elem = opf_root.find('.//dc:publisher', dc_ns)
                if publisher_elem is not None:
                    book.publisher = publisher_elem.text or ""

                return True

        except Exception as e:
            logger.warning(f"Failed to extract EPUB metadata from {book.filename}: {e}")
            return False

    @staticmethod
    def _extract_pdf(book: BookMetadata) -> bool:
        """Extract metadata from PDF file."""
        try:
            with open(book.filepath, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                metadata = pdf_reader.metadata

                if metadata:
                    # PDF metadata can contain IndirectObject, need to extract string value
                    author = metadata.get('/Author', '')
                    title = metadata.get('/Title', '')
                    subject = metadata.get('/Subject', '')
                    publisher = metadata.get('/Publisher', '')

                    # Convert to string if it's an IndirectObject or other type
                    book.author = str(author) if author and not isinstance(author, str) else author
                    book.title = str(title) if title and not isinstance(title, str) else title
                    book.subject = str(subject) if subject and not isinstance(subject, str) else subject
                    book.publisher = str(publisher) if publisher and not isinstance(publisher, str) else publisher

                return True

        except Exception as e:
            logger.warning(f"Failed to extract PDF metadata from {book.filename}: {e}")
            return False

    @staticmethod
    def _extract_mobi(book: BookMetadata) -> bool:
        """Extract metadata from MOBI file."""
        # MOBI format is complex - for now, rely on filename parsing
        logger.info(f"MOBI metadata extraction not implemented for {book.filename}, using filename parsing")
        return False

    @staticmethod
    def _extract_azw3(book: BookMetadata) -> bool:
        """Extract metadata from AZW3 file."""
        # AZW3 is Amazon's format - complex to parse
        logger.info(f"AZW3 metadata extraction not implemented for {book.filename}, using filename parsing")
        return False

    @staticmethod
    def _extract_djvu(book: BookMetadata) -> bool:
        """Extract metadata from DJVU file."""
        # DJVU requires specialized library
        logger.info(f"DJVU metadata extraction not implemented for {book.filename}, using filename parsing")
        return False

    @staticmethod
    def _extract_txt(book: BookMetadata) -> bool:
        """Extract metadata from TXT file."""
        # TXT files have no metadata
        return False

    @staticmethod
    def _extract_rar(book: BookMetadata) -> bool:
        """Extract metadata from RAR archive."""
        # RAR archives need to be extracted and processed separately
        return False


class FilenameParser:
    """Parse author and title from filename patterns."""

    @staticmethod
    def parse(book: BookMetadata) -> bool:
        """Parse author and title from filename using regex patterns."""
        filename = book.filename

        for pattern in config.FILENAME_PATTERNS:
            match = re.match(pattern, filename, re.IGNORECASE)
            if match:
                groups = match.groups()

                # First group is always author(s)
                if len(groups) >= 1:
                    book.author = groups[0].strip()

                # Second group is title
                if len(groups) >= 2:
                    book.title = groups[1].strip()

                # Third group might be year/publisher info
                if len(groups) >= 3:
                    year_pub = groups[2]
                    # Try to extract year (4-digit number)
                    year_match = re.search(r'(\d{4})', year_pub)
                    if year_match:
                        book.year = year_match.group(1)

                    # Try to extract publisher (common publisher names)
                    # Look for patterns like "Penguin", "Oxford", "Vintage", "Routledge", etc.
                    publisher_patterns = [
                        r'(Penguin|Random House|Oxford University Press|Cambridge University Press|Vintage|Routledge|Norton|Liveright|Modern Library|Bantam|HarperCollins|Simon & Schuster|Macmillan|Hachette|Springer|Elsevier|Taylor & Francis|Wiley|McGraw-Hill|Pearson|Addison-Wesley|O\'Reilly|Manning|Pragmatic|No Starch|Apress|Packt|Sybex|For Dummies|Dummies)'
                    ]

                    for pub_pattern in publisher_patterns:
                        pub_match = re.search(pub_pattern, year_pub, re.IGNORECASE)
                        if pub_match and not book.publisher:
                            book.publisher = pub_match.group(1)

                logger.debug(f"Parsed filename: author='{book.author}', title='{book.title}', publisher='{book.publisher}'")
                return True

        logger.warning(f"Could not parse filename pattern: {filename}")
        return False


class DuplicateDetector:
    """Detect duplicate books using fuzzy matching."""

    @staticmethod
    def _process_author_group(author_books: List[BookMetadata]) -> List[Tuple]:
        """Process a single author group for duplicates (for parallel processing)."""
        duplicates_found = []

        # Compare each pair of books by this author
        for i in range(len(author_books)):
            book1 = author_books[i]
            if book1.is_duplicate:
                continue

            for j in range(i + 1, len(author_books)):
                book2 = author_books[j]
                if book2.is_duplicate:
                    continue

                # Check title similarity
                if book1.normalized_title and book2.normalized_title:
                    similarity = fuzz.ratio(book1.normalized_title, book2.normalized_title)
                    if similarity >= config.DUPLICATE_SIMILARITY_THRESHOLD:
                        # Found duplicate - keep newer file
                        if book1.modification_date >= book2.modification_date:
                            book_to_keep, book_to_mark = book1, book2
                        else:
                            book_to_keep, book_to_mark = book2, book1

                        # We need to return indices to mark duplicates after parallel processing
                        duplicates_found.append((i, j, similarity))

        return duplicates_found

    @staticmethod
    def detect(books: List[BookMetadata]) -> List[BookMetadata]:
        """Identify duplicate books and mark which ones to keep using parallel processing."""
        # Normalize all books first
        for book in books:
            book.normalize()

        # Group by normalized author
        author_groups: Dict[str, List[BookMetadata]] = {}
        for book in books:
            if book.normalized_author:
                author_groups.setdefault(book.normalized_author, []).append(book)

        # Filter out single-book groups (no duplicates possible)
        multi_book_groups = {author: books for author, books in author_groups.items() if len(books) > 1}

        if not multi_book_groups:
            logger.info("No author groups with multiple books found")
            return books

        # Determine number of workers (use CPU count, capped at 8 for safety)
        num_workers = min(multiprocessing.cpu_count(), 8)
        logger.info(f"Detecting duplicates using {num_workers} parallel workers for {len(multi_book_groups)} author groups")

        duplicates_found = []

        # Process author groups in parallel
        with ProcessPoolExecutor(max_workers=num_workers) as executor:
            # Submit all author groups for processing
            future_to_author = {
                executor.submit(DuplicateDetector._process_author_group, author_books): author
                for author, author_books in multi_book_groups.items()
            }

            # Collect results as they complete with progress bar
            with tqdm(total=len(future_to_author), desc="Detecting duplicates", unit="author") as pbar:
                for future in as_completed(future_to_author):
                    author = future_to_author[future]
                    try:
                        group_duplicates = future.result()
                        # Mark duplicates directly on the book objects
                        author_books = multi_book_groups[author]
                        for i, j, similarity in group_duplicates:
                            book1 = author_books[i]
                            book2 = author_books[j]

                            if book1.modification_date >= book2.modification_date:
                                book_to_keep, book_to_mark = book1, book2
                            else:
                                book_to_keep, book_to_mark = book2, book1

                            book_to_mark.is_duplicate = True
                            book_to_mark.keep_copy = False
                            duplicates_found.append((book_to_keep, book_to_mark, similarity))

                        # Batch log messages for this author group
                        if group_duplicates:
                            logger.info(
                                f"Found {len(group_duplicates)} duplicates for author '{author}'"
                            )
                    except Exception as e:
                        logger.error(f"Error processing author group '{author}': {e}")

                    pbar.update(1)

        logger.info(f"Found {len(duplicates_found)} total duplicate pairs")
        return [book for book in books if not book.is_duplicate]


class Organizer:
    """Organize books into directory structure."""

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run

    def organize(self, books: List[BookMetadata]) -> Dict[str, int]:
        """Organize books into subject/author directories."""
        stats = {
            'total': len(books),
            'organized': 0,
            'skipped': 0,
            'errors': 0
        }

        # Ensure target directory exists
        if not self.dry_run:
            config.TARGET_DIR.mkdir(parents=True, exist_ok=True)

        for book in tqdm(books, desc="Organizing books"):
            if not book.keep_copy:
                stats['skipped'] += 1
                continue

            try:
                # Determine subject
                subject = book.infer_subject()

                # Determine author directory name
                if book.author:
                    author_dir = slugify(book.author, max_length=50)
                else:
                    author_dir = "Unknown_Author"

                # Determine publisher directory if available
                if book.publisher and book.publisher.strip():
                    publisher_clean = slugify(book.publisher, max_length=50)
                    # Structure: Publisher -> Subject -> Author
                    target_dir = config.TARGET_DIR / publisher_clean / subject / author_dir
                else:
                    # Structure: Subject -> Author (original structure)
                    target_dir = config.TARGET_DIR / subject / author_dir

                if not self.dry_run:
                    target_dir.mkdir(parents=True, exist_ok=True)

                # Create clean filename
                clean_filename = self._create_clean_filename(book)
                target_path = target_dir / clean_filename

                # Copy file
                if not self.dry_run:
                    shutil.copy2(book.filepath, target_path)
                    logger.debug(f"Copied {book.filename} to {target_path}")
                else:
                    logger.debug(f"[DRY RUN] Would copy {book.filename} to {target_path}")

                stats['organized'] += 1

            except Exception as e:
                logger.error(f"Failed to organize {book.filename}: {e}")
                stats['errors'] += 1

        return stats

    def _create_clean_filename(self, book: BookMetadata) -> str:
        """Create a clean filename without libgen.li suffix."""
        # Start with author and title
        if book.author and book.title:
            base_name = f"{book.author} - {book.title}"
        elif book.title:
            base_name = book.title
        else:
            base_name = book.filename.rsplit('.', 1)[0]  # Remove extension

        # Clean up the name
        base_name = re.sub(r'\s*-\s*libgen\.li\s*', ' ', base_name)
        base_name = re.sub(r'\s+', ' ', base_name).strip()

        # Replace filesystem-illegal characters
        # Replace path separators and other problematic characters
        illegal_chars = r'[<>:"/\\|?*]'
        base_name = re.sub(illegal_chars, '-', base_name)

        # Remove leading/trailing dots and spaces (Windows issues)
        base_name = base_name.strip('. ')

        # Truncate if too long (Windows max path length considerations)
        max_length = 200
        if len(base_name) > max_length:
            base_name = base_name[:max_length]

        # Add extension
        return f"{base_name}{book.extension}"


class RARProcessor:
    """Process RAR archives containing e-books."""

    @staticmethod
    def process(rar_path: Path, dry_run: bool = False) -> Tuple[List[BookMetadata], Optional[Path]]:
        """Extract and process contents of RAR archive."""
        logger.info(f"Processing RAR archive: {rar_path.name}")

        books = []
        temp_dir = None

        try:
            # Create temporary directory for extraction
            temp_dir = Path("/tmp") / f"ebook_extract_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            if not dry_run:
                temp_dir.mkdir(parents=True, exist_ok=True)

                # Extract RAR archive
                with rarfile.RarFile(rar_path) as rf:
                    rf.extractall(temp_dir)

                # Process extracted files
                for extracted_file in temp_dir.rglob('*'):
                    if extracted_file.is_file() and extracted_file.suffix.lower() in config.SUPPORTED_EXTENSIONS:
                        # Create BookMetadata for extracted file
                        book = BookMetadata(extracted_file)
                        books.append(book)

            logger.info(f"Extracted {len(books)} files from RAR archive")
            return books, temp_dir

        except Exception as e:
            logger.error(f"Failed to process RAR archive {rar_path}: {e}")
            # Clean up temporary directory on error
            if temp_dir and temp_dir.exists() and not dry_run:
                shutil.rmtree(temp_dir, ignore_errors=True)
            return [], None

    @staticmethod
    def cleanup(temp_dir: Optional[Path], dry_run: bool = False) -> None:
        """Clean up temporary directory if it exists."""
        if temp_dir and temp_dir.exists() and not dry_run:
            shutil.rmtree(temp_dir, ignore_errors=True)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Organize e-books by subject and author')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without executing')
    parser.add_argument('--source', type=Path, default=config.SOURCE_DIR, help='Source directory')
    parser.add_argument('--target', type=Path, default=config.TARGET_DIR, help='Target directory')
    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info(f"Starting e-book organization")
    logger.info(f"Source: {args.source}")
    logger.info(f"Target: {args.target}")
    logger.info(f"Dry run: {args.dry_run}")
    logger.info("=" * 60)

    # Update config with command line arguments
    config.SOURCE_DIR = args.source
    config.TARGET_DIR = args.target

    # Step 1: Discover files
    logger.info("Discovering files...")
    all_books = []

    for ext in config.SUPPORTED_EXTENSIONS:
        files = list(args.source.glob(f"*{ext}"))
        logger.info(f"Found {len(files)} {ext.upper()} files")

        for filepath in files:
            book = BookMetadata(filepath)
            all_books.append(book)

    logger.info(f"Total files discovered: {len(all_books)}")

    # Step 2: Extract metadata
    logger.info("Extracting metadata...")
    for book in tqdm(all_books, desc="Extracting metadata"):
        # Try metadata extraction first
        metadata_found = MetadataExtractor.extract(book)

        # If metadata extraction failed or incomplete, parse filename
        if not metadata_found or not book.author or not book.title:
            FilenameParser.parse(book)

    # Step 3: Separate RAR files for special processing
    regular_books = []
    rar_books = []

    for book in all_books:
        if book.extension == '.rar':
            rar_books.append(book)
        else:
            regular_books.append(book)

    # Step 4: Process RAR archives
    temp_dirs = []
    if rar_books:
        logger.info(f"Processing {len(rar_books)} RAR archive(s)...")
        rar_processor = RARProcessor()

        for rar_book in rar_books:
            extracted_books, temp_dir = rar_processor.process(rar_book.filepath, args.dry_run)
            if temp_dir:
                temp_dirs.append(temp_dir)

            # Process extracted books
            for extracted_book in extracted_books:
                metadata_found = MetadataExtractor.extract(extracted_book)
                if not metadata_found or not extracted_book.author or not extracted_book.title:
                    FilenameParser.parse(extracted_book)
                regular_books.append(extracted_book)

    # Step 5: Detect duplicates
    logger.info("Detecting duplicates...")
    unique_books = DuplicateDetector.detect(regular_books)
    logger.info(f"After duplicate removal: {len(unique_books)} unique books")

    # Step 6: Organize books
    logger.info("Organizing books...")
    organizer = Organizer(args.dry_run)
    stats = organizer.organize(unique_books)

    # Clean up temporary directories from RAR extraction
    if temp_dirs:
        logger.info("Cleaning up temporary directories...")
        for temp_dir in temp_dirs:
            try:
                RARProcessor.cleanup(temp_dir, args.dry_run)
            except Exception as e:
                logger.warning(f"Failed to clean up temporary directory {temp_dir}: {e}")

    # Step 7: Generate report
    logger.info("=" * 60)
    logger.info("ORGANIZATION COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Total files processed: {stats['total']}")
    logger.info(f"Successfully organized: {stats['organized']}")
    logger.info(f"Skipped (duplicates): {stats['skipped']}")
    logger.info(f"Errors: {stats['errors']}")

    if args.dry_run:
        logger.info("DRY RUN COMPLETE - No files were modified")

    logger.info(f"Log file: {config.LOG_FILE}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()