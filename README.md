# Book Organizer Dashboard

A modern web interface for organizing e-books by subject, author, and publisher. This application provides a React-based dashboard to control the Python book organization scripts with real-time monitoring and statistics.

## Features

- **Control Panel**: Start organization or reprocess operations with dry-run mode
- **Directory Configuration**: Choose source and target directories through the web UI
- **Real-time Logs**: WebSocket-based live log streaming with error highlighting
- **Statistics Dashboard**: Visual breakdown of organized files by subject, author count, and efficiency metrics
- **Directory Tree**: Interactive visualization of the organized directory structure
- **Publisher-based Organization**: Organizes as `Publisher/Subject/Author` when publisher metadata is available
- **Parallel Duplicate Detection**: Fast duplicate detection using multiple CPU cores
- **Responsive Design**: Works on desktop and tablet devices

## Development Environment

### ⚠️ IMPORTANT - Always Use Conda Environment

This project uses a dedicated conda environment to avoid package conflicts. **Always activate the `organize-books` conda environment before development work.**

### Quick Setup

Run the setup script to create and configure the conda environment:

```bash
./setup-dev.sh
```

### Manual Setup

1. **Create conda environment:**
   ```bash
   conda create -n organize-books python=3.11 -y
   conda activate organize-books
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Node.js dependencies:**
   ```bash
   npm run install-all
   ```

### Development Workflow

Always activate the conda environment before starting development:

```bash
# Activate the environment
conda activate organize-books

# Start the application
npm run dev
```

**⚠️ Remember**: Never skip activating the conda environment! The project depends on specific package versions that are managed in the conda environment.

## Quick Start

1. **Setup (first time only):**
   ```bash
   ./setup-dev.sh
   ```

2. **Activate environment and start:**
   ```bash
   conda activate organize-books
   npm run dev
   ```

3. **Open browser:** http://localhost:5173

## Architecture

```
book-organizer/
├── backend/              # Node.js Express server
│   ├── server.js        # API endpoints and WebSocket server
│   └── package.json
├── frontend/            # React TypeScript application
│   ├── src/
│   │   ├── components/  # UI components
│   │   ├── types.ts     # TypeScript interfaces
│   │   └── App.tsx      # Main application
│   └── package.json
├── organize_books.py    # Main Python organizer script
├── reprocess_unknown.py # Unknown folder reprocessing
├── config.py           # Configuration and mappings
└── package.json        # Root project scripts
```

## Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- Python dependencies: `pip install -r requirements.txt`

## Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm run install-all
   ```
   Or manually:
   ```bash
   cd backend && npm install
   cd ../frontend && npm install
   ```

3. **Configure paths** in `config.py` if different from defaults:
   - `SOURCE_DIR`: Source directory with unprocessed books
   - `TARGET_DIR`: Target directory for organized structure

## Usage

### Development Mode

Start both backend and frontend servers concurrently:

```bash
npm run dev
```

This will start:
- Backend API on http://localhost:3001
- WebSocket server on ws://localhost:3002
- Frontend dev server on http://localhost:5173 (with proxy to backend)

### Production Build

Build the frontend for production:

```bash
npm run build
```

The built files will be in `frontend/dist/`. You can serve them with any static file server.

### Manual Startup

Start servers separately:

1. **Backend:**
   ```bash
   cd backend
   npm start
   ```

2. **Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

## API Endpoints

- `GET /api/status` - Get current process status and directory info
- `POST /api/organize` - Start main organization (body: `{ dryRun: boolean }`)
- `POST /api/reprocess-unknown` - Reprocess Unknown folder (body: `{ dryRun: boolean, limit?: number }`)
- `GET /api/stats` - Get organization statistics
- `GET /api/directory-structure` - Get organized directory tree
- `GET /api/logs` - Get recent logs from log file
- `WebSocket /ws` - Real-time log streaming

## Dashboard Features

### Control Panel
- Start full organization with optional dry-run mode
- Reprocess Unknown folder with file limit
- View source and target directory paths
- See last run information

### Real-time Logs
- Live streaming of Python script output
- Automatic scrolling option
- Error highlighting and filtering
- Download and clear log functions

### Statistics Dashboard
- File counts by subject with visual bars
- Efficiency metrics (classified vs unknown)
- Author distribution
- Source vs organized file counts

### Directory Tree
- Interactive folder navigation
- File size and modification dates
- Expand/collapse directories
- Counts of directories and files

## Python Scripts Integration

The backend executes the existing Python scripts:

- `organize_books.py` - Main organization with duplicate detection, metadata extraction, and subject classification
- `reprocess_unknown.py` - Specialized processing for files in Unknown folder using improved filename patterns

The scripts support:
- Multiple file formats (EPUB, PDF, MOBI, AZW3, DJVU, TXT, RAR)
- Metadata extraction from files
- Filename pattern parsing
- Duplicate detection with fuzzy matching
- Subject classification via Wikipedia lookups and keyword matching
- Clean directory structure: `Subject/Author/Book.ext`

## Configuration

Edit `config.py` to customize:

- **Paths**: `SOURCE_DIR`, `TARGET_DIR`
- **Filename patterns**: `FILENAME_PATTERNS` (regex patterns)
- **Subject keywords**: `SUBJECT_KEYWORDS` (title/subject matching)
- **Author mappings**: `AUTHOR_SUBJECT_MAPPING` (manual author classification)
- **Duplicate thresholds**: `DUPLICATE_SIMILARITY_THRESHOLD`

## Troubleshooting

### Backend won't start
- Check if port 3001 is available
- Verify Python dependencies are installed
- Ensure source/target directories exist

### Frontend can't connect to backend
- Check backend is running (`curl http://localhost:3001/api/status`)
- Verify WebSocket connection (`wscat -c ws://localhost:3002`)
- Check browser console for CORS errors (should be handled by proxy)

### Python scripts fail
- Check file permissions on source/target directories
- Verify Python dependencies: `pip list | grep -E "PyPDF2|fuzzywuzzy|slugify|tqdm|wikipedia|rarfile"`
- Check log file for detailed errors: `organize_books.log`

## License

MIT

## Acknowledgments

- Book organization logic based on existing Python scripts
- Icons from [Lucide React](https://lucide.dev/)
- Built with [React](https://react.dev/) and [Tailwind CSS](https://tailwindcss.com/)