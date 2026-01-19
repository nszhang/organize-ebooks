#!/usr/bin/env python3
"""
Configuration constants for e-book organizer
"""

import os
from pathlib import Path

# Paths
SOURCE_DIR = Path("/mnt/c/Books/unprocessed")
TARGET_DIR = Path("/mnt/c/Books/organized")
LOG_FILE = Path("/home/nzhang/projects/organize-books/organize_books.log")

# Supported file extensions
SUPPORTED_EXTENSIONS = {
    '.epub', '.pdf', '.mobi', '.azw3', '.djvu', '.txt', '.rar'
}

# Wikipedia integration
ENABLE_WIKIPEDIA_LOOKUP = True

# File type categories for organization
DEFAULT_SUBJECT = "Unknown"
SUBJECT_KEYWORDS = {
    'philosophy': ['philosophy', 'ethics', 'metaphysics', 'epistemology', 'existential', 'phenomenology', 'aesthetics'],
    'science': ['science', 'physics', 'chemistry', 'biology', 'astronomy', 'geology', 'botany', 'zoology'],
    'mathematics': ['mathematics', 'math', 'calculus', 'algebra', 'geometry', 'statistics', 'probability', 'number theory'],
    'literature': ['poem', 'poetry', 'novel', 'fiction', 'drama', 'play', 'tragedies', 'classics', 'literature', 'poems', 'stories', 'short stories', 'anthology', 'tragedy', 'classic', 'greek', 'roman'],
    'history': ['history', 'historical', 'biography', 'autobiography', 'war', 'revolution', 'empire', 'medieval', 'ancient'],
    'technology': ['technology', 'computer', 'programming', 'software', 'engineering', 'electronics', 'artificial intelligence', 'machine learning', 'data science'],
    'art': ['art', 'music', 'painting', 'sculpture', 'architecture', 'photography', 'design', 'film'],
    'religion': ['religion', 'theology', 'bible', 'quran', 'spiritual', 'mythology', 'myths', 'buddhism', 'christianity', 'judaism', 'hinduism', 'islam'],
    'politics': ['politics', 'government', 'law', 'economics', 'sociology', 'political science', 'democracy', 'socialism'],
    'psychology': ['psychology', 'psychoanalysis', 'cognitive', 'behavior', 'mental health', 'therapy'],
}

# Author to subject mapping
AUTHOR_SUBJECT_MAPPING = {
    # LITERATURE AUTHORS
    'aeschylus': 'literature',
    'anna akhmatova': 'literature',
    'anton chekhov': 'literature',
    'albert camus': 'literature',
    'alexandre dumas': 'literature',
    'anthony trollope': 'literature',
    'charles dickens': 'literature',
    'fyodor dostoevsky': 'literature',
    'leo tolstoy': 'literature',
    'william shakespeare': 'literature',
    'jane austen': 'literature',
    'mark twain': 'literature',
    'virginia woolf': 'literature',
    'james joyce': 'literature',
    'marcel proust': 'literature',
    'gustave flaubert': 'literature',
    'emile zola': 'literature',
    'honore de balzac': 'literature',
    'john steinbeck': 'literature',
    'ernest hemingway': 'literature',
    'william faulkner': 'literature',
    'leo tolstoy': 'literature',
    'alexander pushkin': 'literature',
    'ivan turgenev': 'literature',
    'nikolai gogol': 'literature',
    'boris pasternak': 'literature',
    'vladimir nabokov': 'literature',
    'mikhail bulgakov': 'literature',
    'anton chekhov': 'literature',
    'maxim gorky': 'literature',
    'lewis carroll': 'literature',
    'oscar wilde': 'literature',
    'charles baudelaire': 'literature',
    'arthur rimbaud': 'literature',
    'marcel proust': 'literature',
    'thomas mann': 'literature',
    'franz kafka': 'literature',
    'thomas hardy': 'literature',
    'd h lawrence': 'literature',
    'joseph conrad': 'literature',
    'henry james': 'literature',
    'edith wharton': 'literature',
    'bronte sisters': 'literature',
    'emily bronte': 'literature',
    'charlotte bronte': 'literature',
    'anne bronte': 'literature',
    'george eliot': 'literature',
    'sir walter scott': 'literature',
    'robert louis stevenson': 'literature',
    'rudyard kipling': 'literature',
    'h g wells': 'literature',
    'jules verne': 'literature',
    'alexandre dumas': 'literature',
    'victor hugo': 'literature',
    'guy de maupassant': 'literature',
    'stendhal': 'literature',
    'giovanni boccaccio': 'literature',
    'dante alighieri': 'literature',
    'petrarch': 'literature',
    'miguel de cervantes': 'literature',
    'lorca': 'literature',
    'gabriel garcia marquez': 'literature',
    'jorge luis borges': 'literature',
    'pablo neruda': 'literature',
    'octavio paz': 'literature',
    'jorge amado': 'literature',
    'clarice lispector': 'literature',
    'juan rulfo': 'literature',
    'mario vargas llosa': 'literature',
    'carlos fuentes': 'literature',
    'julio cortazar': 'literature',
    'ernesto sabato': 'literature',

    # PHILOSOPHY AUTHORS
    'aristotle': 'philosophy',
    'plato': 'philosophy',
    'socrates': 'philosophy',
    'augustine': 'philosophy',
    'thomas aquinas': 'philosophy',
    'alfred north whitehead': 'philosophy',
    'bertrand russell': 'philosophy',
    'ludwig wittgenstein': 'philosophy',
    'martin heidegger': 'philosophy',
    'jean-paul sartre': 'philosophy',
    'simone de beauvoir': 'philosophy',
    'albert camus': 'philosophy',
    'friedrich nietzsche': 'philosophy',
    'soren kierkegaard': 'philosophy',
    'edmund husserl': 'philosophy',
    'maurice merleau-ponty': 'philosophy',
    'hans-georg gadamer': 'philosophy',
    'paul ricoeur': 'philosophy',
    'emmanuel levinas': 'philosophy',
    'jacques derrida': 'philosophy',
    'michel foucault': 'philosophy',
    'gilles deleuze': 'philosophy',
    'felix guattari': 'philosophy',
    'jean baudrillard': 'philosophy',
    'pierre bourdieu': 'philosophy',
    'julia kristeva': 'philosophy',
    'roland barthes': 'philosophy',
    'jacques lacan': 'philosophy',
    'louis althusser': 'philosophy',
    'slavoj zizek': 'philosophy',
    'jurgan habermas': 'philosophy',
    'theodor adorno': 'philosophy',
    'max horkheimer': 'philosophy',
    'herbert marcuse': 'philosophy',
    'walter benjamin': 'philosophy',
    'hannah arendt': 'philosophy',
    'karl jaspers': 'philosophy',
    'josé ortega y gasset': 'philosophy',
    'miguel de unamuno': 'philosophy',
    'xavier zubiri': 'philosophy',
    'fernando savater': 'philosophy',
    'gilles lipovetsky': 'philosophy',

    # MATHEMATICS AUTHORS
    'andrew m gleason': 'mathematics',
    'isaac newton': 'mathematics',
    'carl friedrich gauss': 'mathematics',
    'leonhard euler': 'mathematics',
    'pythagoras': 'mathematics',
    'euclid': 'mathematics',
    'archimedes': 'mathematics',
    'rené descartes': 'mathematics',
    'gottfried leibniz': 'mathematics',
    'bernhard riemann': 'mathematics',
    'georg cantor': 'mathematics',
    'david hilbert': 'mathematics',
    'henri poincaré': 'mathematics',
    'andrey kolmogorov': 'mathematics',
    'john von neumann': 'mathematics',
    'alan turing': 'mathematics',
    'kurt gödel': 'mathematics',
    'andré weil': 'mathematics',
    'alexander grothendieck': 'mathematics',
    'john nash': 'mathematics',
    'claude shannon': 'mathematics',
    'norbert wiener': 'mathematics',
    'stephen wolfram': 'mathematics',
    'benoit mandelbrot': 'mathematics',
    'robert penrose': 'mathematics',
    'john conway': 'mathematics',
    'john stillwell': 'mathematics',
    'william dunham': 'mathematics',
    'marcus du sautoy': 'mathematics',
    'ian stewart': 'mathematics',
    'keith devlin': 'mathematics',

    # SCIENCE AUTHORS
    'charles darwin': 'science',
    'albert einstein': 'science',
    'richard feynman': 'science',
    'stephen hawking': 'science',
    'carl sagan': 'science',
    'neil degrasse tyson': 'science',
    'brian greene': 'science',
    'michio kaku': 'science',
    'james watson': 'science',
    'francis crick': 'science',
    'rosalind franklin': 'science',
    'gregor mendel': 'science',
    'louis pasteur': 'science',
    'alexander fleming': 'science',
    'marie curie': 'science',
    'galileo galilei': 'science',
    'nicolaus copernicus': 'science',
    'johannes kepler': 'science',
    'tycho brahe': 'science',
    'michael faraday': 'science',
    'james clerk maxwell': 'science',
    'ernest rutherford': 'science',
    'niels bohr': 'science',
    'werner heisenberg': 'science',
    'erwin schrödinger': 'science',
    'max planck': 'science',
    'richard dawkins': 'science',
    'jane goodall': 'science',
    'david attenborough': 'science',
    'jared diamond': 'science',
    'stephen jay gould': 'science',
    'e o wilson': 'science',
    'arkadii m slinko': 'science',

    # TECHNOLOGY AUTHORS
    'andreas m antonopoulos': 'technology',
    'adam erik siegel': 'technology',
    'andriy burkov': 'technology',
    'aurelien géron': 'technology',
    'donald knuth': 'technology',
    'brian kernighan': 'technology',
    'dennis ritchie': 'technology',
    'ken thompson': 'technology',
    'linus torvalds': 'technology',
    'richard stallman': 'technology',
    'bjarne stroustrup': 'technology',
    'guido van rossum': 'technology',
    'james gosling': 'technology',
    'anders hejlsberg': 'technology',
    'martin fowler': 'technology',
    'kent beck': 'technology',
    'robert c martin': 'technology',
    'erich gamma': 'technology',
    'richard helm': 'technology',
    'ralph johnson': 'technology',
    'john vlissides': 'technology',
    'andrew hunt': 'technology',
    'david thomas': 'technology',
    'steve mcconnell': 'technology',
    'fred brooks': 'technology',
    'donald norman': 'technology',
    'ben shneiderman': 'technology',
    'jeff rasley': 'technology',

    # HISTORY AUTHORS
    'herodotus': 'history',
    'thucydides': 'history',
    'tacitus': 'history',
    'livy': 'history',
    'edward gibbon': 'history',
    'leopold von ranke': 'history',
    'fernand braudel': 'history',
    'emanuel le roy ladurie': 'history',
    'pierre nora': 'history',
    'jacques le goff': 'history',
    'marc bloch': 'history',
    'lucien febvre': 'history',
    'eric hobsbawm': 'history',
    'e p thompson': 'history',
    'christopher hill': 'history',
    'geoffrey elton': 'history',
    'a j p taylor': 'history',
    'simon schama': 'history',
    'niall ferguson': 'history',
    'paul kennedy': 'history',
    'john keegan': 'history',
    'martin van creveld': 'history',
    'victor davis hanson': 'history',

    # POLITICS/ECONOMICS AUTHORS
    'karl marx': 'politics',
    'friedrich engels': 'politics',
    'vladimir lenin': 'politics',
    'leon trotsky': 'politics',
    'mao zedong': 'politics',
    'john maynard keynes': 'politics',
    'friedrich hayek': 'politics',
    'milton friedman': 'politics',
    'adam smith': 'politics',
    'david ricardo': 'politics',
    'thomas malthus': 'politics',
    'joseph schumpeter': 'politics',
    'max weber': 'politics',
    'émile durkheim': 'politics',
    'john rawls': 'politics',
    'robert nozick': 'politics',
    'chomsky': 'politics',
    'noam chomsky': 'politics',
    'slavoj zizek': 'politics',
    'judith butler': 'politics',
    'gayatri spivak': 'politics',
    'edward said': 'politics',
    'homi bhabha': 'politics',
    'frantz fanon': 'politics',
    'antonio gramsci': 'politics',
    'louis althusser': 'politics',

    # PSYCHOLOGY AUTHORS
    'sigmund freud': 'psychology',
    'carl jung': 'psychology',
    'b f skinner': 'psychology',
    'ivan pavlov': 'psychology',
    'john watson': 'psychology',
    'jean piaget': 'psychology',
    'lev vygotsky': 'psychology',
    'erik erikson': 'psychology',
    'karen horney': 'psychology',
    'melanie klein': 'psychology',
    'daniel kahneman': 'psychology',
    'amos tversky': 'psychology',
    'philip zimbardo': 'psychology',
    'stanley milgram': 'psychology',
    'elizabeth loftus': 'psychology',
    'elizabeth loftus': 'psychology',

    # RELIGION AUTHORS
    'st augustine': 'religion',
    'st thomas aquinas': 'religion',
    'martin luther': 'religion',
    'john calvin': 'religion',
    'desiderius erasmus': 'religion',
    'teresa of avila': 'religion',
    'john of the cross': 'religion',
    'ignatius of loyola': 'religion',
    'thomas merton': 'religion',
    'dietrich bonhoeffer': 'religion',
    'karl barth': 'religion',
    'paul tillich': 'religion',
    'reinhold niebuhr': 'religion',
    'johann bach': 'religion',

    # ART AUTHORS
    'vasari': 'art',
    'giorgio vasari': 'art',
    'john ruskin': 'art',
    'robert hughes': 'art',
    'kenneth clark': 'art',
    'ernst gombrich': 'art',
    'heinrich wolfflin': 'art',
    ' Alois riegl': 'art',
    'erwin panofsky': 'art',
    'rudolf wittkower': 'art',
}

# Duplicate detection settings
DUPLICATE_SIMILARITY_THRESHOLD = 85  # Percentage
AUTHOR_SIMILARITY_THRESHOLD = 90

# Filename parsing patterns
FILENAME_PATTERNS = [
    # Pattern with bracketed prefix: "[Series] Author - Title (year, publisher) - libgen.li.ext"
    r'^\[[^\]]*\]\s*(.*?)\s*-\s*(.*?)\s*\(([^)]+)\)\s*-\s*libgen\.li(?:\s*\(\d+\))?\.[a-z0-9]+$',
    # Pattern with bracketed prefix: "[Series] Author - Title - libgen.li.ext"
    r'^\[[^\]]*\]\s*(.*?)\s*-\s*(.*?)\s*-\s*libgen\.li(?:\s*\(\d+\))?\.[a-z0-9]+$',
    # Pattern: "Author - Title (year, publisher) - libgen.li (n).ext"
    r'^(.*?)\s*-\s*(.*?)\s*\(([^)]+)\)\s*-\s*libgen\.li(?:\s*\(\d+\))?\.[a-z0-9]+$',
    # Pattern: "Author - Title - libgen.li (n).ext"
    r'^(.*?)\s*-\s*(.*?)\s*-\s*libgen\.li(?:\s*\(\d+\))?\.[a-z0-9]+$',
    # Pattern with bracketed prefix: "[Series] Author - Title (year, publisher).ext"
    r'^\[[^\]]*\]\s*(.*?)\s*-\s*(.*?)\s*\(([^)]+)\)\.[a-z0-9]+$',
    # Pattern: "Author - Title (year, publisher).ext"
    r'^(.*?)\s*-\s*(.*?)\s*\(([^)]+)\)\.[a-z0-9]+$',
    # Pattern with bracketed prefix: "[Series] Author - Title.ext"
    r'^\[[^\]]*\]\s*(.*?)\s*-\s*(.*?)\.[a-z0-9]+$',
    # Pattern: "Author - Title.ext"
    r'^(.*?)\s*-\s*(.*?)\.[a-z0-9]+$',
    # Pattern for "[Author]_Title(publisher).ext" (no dash, underscore separator)
    r'^\[([^\]]+)\]_([^\(]+)\([^\)]+\)(?:\s*\(\d+\))?\.[a-z0-9]+$',
    # Pattern for title-only files (no dash)
    r'^()([^\-]*?)\.[a-z0-9]+$',
]

# Cleanup patterns for author/title names
CLEANUP_PATTERNS = [
    (r'^\s+|\s+$', ''),  # Trim whitespace
    (r'\s+', ' '),       # Multiple spaces to single space
    (r'[,_]+', ' '),     # Replace underscores/commas with spaces
    (r'\([^)]*\)', ''),  # Remove parenthetical content
]

# Logging configuration
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'
LOG_LEVEL = 'INFO'