# Development Environment Rules

## CRITICAL: Always Use Conda Environment

This project requires the `organize-books` conda environment to be activated for ALL development work.

### Required Workflow

1. **Always activate conda environment first:**
   ```bash
   conda activate organize-books
   ```

2. **Then start development:**
   ```bash
   npm run dev
   ```

### Why This Is Required

- Python dependencies are managed in conda environment
- Specific package versions are pinned to avoid conflicts
- System Python packages may cause compatibility issues

### Verification

Before doing any development work, verify:
```bash
# Check you're in the correct environment
python --version  # Should show Python 3.11.x
which python       # Should point to conda environment
```

### Quick Start

```bash
# First time setup
./setup-dev.sh

# Development (always do this)
conda activate organize-books
npm run dev
```

### Common Issues

If you encounter package-related errors:
1. Deactivate: `conda deactivate`
2. Reactivate: `conda activate organize-books`
3. Reinstall: `pip install -r requirements.txt`
