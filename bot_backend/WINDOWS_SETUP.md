# Windows Setup Guide for TPM Estimator Bot

## Issue: Python 3.13 Compatibility

If you're using Python 3.13 on Windows, you may encounter issues with `pydantic-core` requiring Rust compilation.

## Solution Options

### Option 1: Use Python 3.11 (Recommended)

Python 3.11 has the best compatibility with all dependencies.

```powershell
# Download Python 3.11 from python.org
# Install it
# Create a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Option 2: Install Without ChromaDB (Quick Start)

ChromaDB also has compilation issues on Windows with Python 3.13. You can start without it and add it later.

```powershell
# Install core dependencies
pip install fastapi uvicorn python-dotenv openai gitpython pyjwt cryptography requests pydantic

# Test the server
python main.py
```

**Note:** Without ChromaDB, the indexing service won't work. You'll need to add it later or use Option 1.

### Option 3: Install Rust (Advanced)

If you want to use Python 3.13, install Rust:

1. Download Rust from: https://rustup.rs/
2. Run the installer
3. Restart your terminal
4. Try installing again:
   ```powershell
   pip install -r requirements.txt
   ```

### Option 4: Use Pre-built Wheels (Easiest)

```powershell
# Update pip first
python -m pip install --upgrade pip

# Install with pre-built wheels
pip install --only-binary :all: fastapi uvicorn python-dotenv openai gitpython pyjwt cryptography requests

# Install pydantic (usually has wheels)
pip install pydantic

# Try ChromaDB last
pip install chromadb
```

## Recommended: Use Virtual Environment

Always use a virtual environment to avoid conflicts:

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# If that fails, try Option 2 or 4 above
```

## Quick Test

After installation, test if it works:

```powershell
python -c "import fastapi; import openai; print('Core dependencies OK')"
```

If you see "Core dependencies OK", you're good to go!

## Minimal Setup (No ChromaDB)

If you just want to test the webhook infrastructure without the AI features:

```powershell
pip install fastapi uvicorn python-dotenv pyjwt cryptography requests pydantic
```

Then modify `services/ai_service.py` to return mock responses instead of using ChromaDB.

## Full Setup with Docker (Alternative)

If you have Docker installed, you can avoid all Python dependency issues:

```powershell
# Create Dockerfile (see below)
docker build -t tpm-bot .
docker run -p 8000:8000 --env-file .env tpm-bot
```

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

## Troubleshooting

### "Rust not found"
- Install Rust from https://rustup.rs/
- Or use Python 3.11 instead

### "Permission denied"
- Run PowerShell as Administrator
- Or use `--user` flag: `pip install --user -r requirements.txt`

### "Module not found"
- Make sure virtual environment is activated
- Check: `where python` should point to venv

### Still having issues?
- Use Python 3.11 (most compatible)
- Or use Docker (no dependency issues)
- Or deploy to Railway/Render (they handle dependencies)

## Next Steps

Once dependencies are installed:

1. Copy `.env.example` to `.env`
2. Add your API keys
3. Run `python main.py`
4. Follow the QUICK_START.md guide

## Contact

If you're still stuck, the easiest solution is:
1. Use Python 3.11
2. Or deploy directly to Railway (they handle all dependencies)
