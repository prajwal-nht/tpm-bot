# TPM Estimator GitHub Bot

AI-powered GitHub bot that provides work estimates and answers questions about your codebase.

## Features

- 🤖 **Automatic Estimates**: Analyzes issues and provides time estimates
- 💬 **Interactive Q&A**: Answer questions about your codebase via comments
- 📊 **RAG-Powered**: Uses Retrieval Augmented Generation for accurate responses
- 🔒 **Secure**: GitHub App authentication with webhook verification
- ⚡ **Fast**: Caches embeddings and tokens for quick responses

## Architecture

```
GitHub Issue/Comment
    ↓
Webhook → FastAPI
    ↓
Index Repository (if needed)
    ↓
Query ChromaDB (RAG)
    ↓
Generate Response (GPT-4)
    ↓
Post Comment
```

## Setup

### 1. Install Dependencies

```bash
cd bot_backend
pip install -r requirements.txt
```

### 2. Create GitHub App

1. Go to GitHub Settings → Developer Settings → GitHub Apps
2. Click "New GitHub App"
3. Fill in:
   - **Name**: TPM Estimator Bot
   - **Homepage URL**: Your domain
   - **Webhook URL**: `https://your-domain.com/webhooks/github`
   - **Webhook Secret**: Generate a strong secret
   
4. **Permissions**:
   - Repository contents: Read & Write
   - Issues: Read & Write
   - Pull requests: Read & Write
   - Metadata: Read-only

5. **Subscribe to events**:
   - Issues
   - Issue comments
   - Pull requests

6. Save and generate a private key

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your credentials
```

Required variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `GITHUB_APP_ID`: From GitHub App settings
- `GITHUB_WEBHOOK_SECRET`: The secret you generated
- `GITHUB_PRIVATE_KEY`: The private key file content

### 4. Run Locally (with ngrok)

```bash
# Terminal 1: Start the bot
python main.py

# Terminal 2: Expose with ngrok
ngrok http 8000
```

Update your GitHub App webhook URL to the ngrok URL.

### 5. Test

1. Install the GitHub App on a test repository
2. Create an issue
3. Bot should comment with an estimate
4. Comment with `@tpm-estimator What is this repo about?`
5. Bot should respond

## Usage

### Automatic Estimates

When you create an issue, the bot automatically:
1. Indexes the repository (if not already done)
2. Analyzes the issue description
3. Provides a time estimate

### Ask Questions

Mention the bot in any issue or PR comment:

```
@tpm-estimator What technologies does this project use?
```

```
@tpm-estimator How long would it take to add authentication?
```

## API Endpoints

### Webhooks
- `POST /webhooks/github` - GitHub webhook receiver
- `GET /webhooks/test` - Test webhook accessibility

### API (Optional)
- `GET /api/repos` - List indexed repositories
- `POST /api/analyze` - Manually analyze a repo

### Health
- `GET /` - Root endpoint
- `GET /health` - Health check

## Deployment

### Option 1: Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

### Option 2: Render

1. Create new Web Service
2. Connect your GitHub repo
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables

### Option 3: Docker

```bash
docker build -t tpm-bot .
docker run -p 8000:8000 --env-file .env tpm-bot
```

## Configuration

Edit `config.py` to customize:

- `MAX_CONTEXT_DOCS`: Number of code snippets to retrieve (default: 10)
- `CLONE_DEPTH`: Git clone depth (default: 1 for shallow clone)
- `MAX_FILE_SIZE`: Maximum file size to index (default: 1MB)
- `IGNORE_PATTERNS`: Files/folders to skip during indexing

## Troubleshooting

### Bot doesn't respond
- Check webhook delivery in GitHub App settings
- Verify webhook secret matches
- Check server logs for errors

### Estimates are inaccurate
- Increase `MAX_CONTEXT_DOCS` in config
- Ensure repository is fully indexed
- Check if relevant files are being indexed

### Indexing is slow
- Reduce `MAX_FILE_SIZE`
- Add more patterns to `IGNORE_PATTERNS`
- Use shallow clone (already default)

## Development

### Project Structure

```
bot_backend/
├── main.py              # FastAPI app entry
├── config.py            # Configuration
├── services/
│   ├── github_service.py    # GitHub API
│   ├── ai_service.py        # OpenAI/RAG
│   ├── indexing_service.py  # Repository indexing
│   └── webhook_service.py   # Event processing
├── routers/
│   ├── webhooks.py      # Webhook endpoints
│   └── api.py           # REST API
└── requirements.txt
```

### Adding New Features

1. **New webhook event**: Add handler in `webhook_service.py`
2. **New AI capability**: Extend `ai_service.py`
3. **New API endpoint**: Add to `routers/api.py`

## License

MIT
