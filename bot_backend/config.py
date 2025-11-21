"""
Configuration for TPM Estimator GitHub Bot
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # GitHub App
    GITHUB_APP_ID = os.getenv("GITHUB_APP_ID")
    GITHUB_PRIVATE_KEY = os.getenv("GITHUB_PRIVATE_KEY")
    GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")
    
    # Database
    CHROMA_DB_PATH = "./chroma_db"
    REPOS_DIR = "./repos"
    
    # Bot Settings
    BOT_NAME = "TPM Estimator Bot"
    MAX_CONTEXT_DOCS = 10  # Increased from 5
    
    # Performance
    CLONE_DEPTH = 1  # Shallow clone
    MAX_FILE_SIZE = 1_000_000  # 1MB max per file
    
    # File filtering
    IGNORE_PATTERNS = [
        "node_modules/**",
        ".git/**",
        "venv/**",
        "*.pyc",
        "__pycache__/**",
        "*.min.js",
        "*.min.css",
        "dist/**",
        "build/**",
        ".next/**",
        "coverage/**"
    ]
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        # Only require OpenAI key for testing
        if not cls.OPENAI_API_KEY:
            raise ValueError("Missing required config: OPENAI_API_KEY")
        
        # Warn about missing GitHub App credentials
        github_required = [
            "GITHUB_APP_ID",
            "GITHUB_PRIVATE_KEY",
            "GITHUB_WEBHOOK_SECRET"
        ]
        missing = [key for key in github_required if not getattr(cls, key)]
        if missing:
            print(f"⚠️  WARNING: Missing GitHub App config: {', '.join(missing)}")
            print(f"⚠️  Bot will start but webhooks won't work until configured.")
            print(f"⚠️  See QUICK_START.md for setup instructions.")
