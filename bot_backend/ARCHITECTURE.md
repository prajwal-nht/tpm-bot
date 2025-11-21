# TPM Estimator Bot - Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         GitHub                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │  Issue   │  │ Comment  │  │    PR    │                      │
│  │  Created │  │  Posted  │  │  Opened  │                      │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                      │
│       │             │             │                              │
│       └─────────────┴─────────────┘                              │
│                     │                                            │
│              Webhook Event                                       │
└─────────────────────┼────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    TPM Estimator Bot                             │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  FastAPI Server (main.py)                                  │ │
│  │  ┌──────────────────────────────────────────────────────┐ │ │
│  │  │  Webhook Router (/webhooks/github)                   │ │ │
│  │  │  • Verify signature                                  │ │ │
│  │  │  • Parse event                                       │ │ │
│  │  │  • Route to handler                                  │ │ │
│  │  └──────────────┬───────────────────────────────────────┘ │ │
│  └─────────────────┼──────────────────────────────────────────┘ │
│                    │                                             │
│         ┌──────────┼──────────┐                                 │
│         │          │          │                                 │
│         ▼          ▼          ▼                                 │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                       │
│  │  Issue   │ │ Comment  │ │    PR    │                       │
│  │ Handler  │ │ Handler  │ │ Handler  │                       │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘                       │
│       │            │            │                               │
│       └────────────┴────────────┘                               │
│                    │                                             │
│                    ▼                                             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Webhook Service (services/webhook_service.py)          │   │
│  │  • Process events                                       │   │
│  │  • Coordinate services                                  │   │
│  │  • Handle errors                                        │   │
│  └──────────┬──────────────────────────────────────────────┘   │
│             │                                                    │
│    ┌────────┼────────┐                                          │
│    │        │        │                                          │
│    ▼        ▼        ▼                                          │
│  ┌────┐  ┌────┐  ┌────┐                                        │
│  │ GH │  │ AI │  │IDX │                                        │
│  │Svc │  │Svc │  │Svc │                                        │
│  └─┬──┘  └─┬──┘  └─┬──┘                                        │
│    │       │       │                                            │
└────┼───────┼───────┼────────────────────────────────────────────┘
     │       │       │
     ▼       ▼       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  GitHub  │  │  OpenAI  │  │ ChromaDB │  │   Git    │       │
│  │   API    │  │   API    │  │  Vector  │  │  Clone   │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Webhook Router (`routers/webhooks.py`)

**Responsibilities:**
- Receive GitHub webhooks
- Verify HMAC signature
- Parse event type
- Route to appropriate handler
- Return 200 OK quickly

**Flow:**
```
POST /webhooks/github
  ↓
Verify Signature
  ↓
Parse Event Type
  ↓
Add to Background Task
  ↓
Return 200 OK (< 1 second)
```

### 2. Webhook Service (`services/webhook_service.py`)

**Responsibilities:**
- Process events in background
- Coordinate between services
- Handle business logic
- Error handling & retry

**Handlers:**
- `handle_issue_opened()` - New issue created
- `handle_comment_created()` - Comment posted
- `handle_pr_opened()` - PR created

### 3. GitHub Service (`services/github_service.py`)

**Responsibilities:**
- GitHub App authentication (JWT)
- Get installation tokens
- Make GitHub API calls
- Post comments
- Clone repositories

**Key Methods:**
```python
generate_jwt()              # Create JWT for app auth
get_installation_token()    # Get token for installation
post_comment()              # Post comment on issue/PR
clone_repo()                # Clone repository
```

### 4. AI Service (`services/ai_service.py`)

**Responsibilities:**
- Query ChromaDB for context
- Generate prompts
- Call OpenAI API
- Format responses

**Flow:**
```
User Question
  ↓
Query ChromaDB (RAG)
  ↓
Get Top 10 Relevant Docs
  ↓
Build Prompt with Context
  ↓
Call GPT-4
  ↓
Return Formatted Response
```

### 5. Indexing Service (`services/indexing_service.py`)

**Responsibilities:**
- Clone repositories
- Filter files
- Read file contents
- Create embeddings
- Store in ChromaDB

**Flow:**
```
Repository URL
  ↓
Clone with Git
  ↓
Walk File Tree
  ↓
Filter Files (ignore patterns)
  ↓
Read File Contents
  ↓
Create Embeddings (OpenAI)
  ↓
Store in ChromaDB
```

## Data Flow

### Issue Created Flow

```
1. User creates issue on GitHub
   ↓
2. GitHub sends webhook to bot
   ↓
3. Bot verifies signature
   ↓
4. Bot checks if repo is indexed
   ↓
5a. If NOT indexed:
    • Clone repository
    • Index all files
    • Create embeddings
    • Store in ChromaDB
   ↓
5b. If indexed:
    • Skip to step 6
   ↓
6. Extract issue title & body
   ↓
7. Query ChromaDB for relevant code
   ↓
8. Build prompt with context
   ↓
9. Call GPT-4 for estimate
   ↓
10. Format response
   ↓
11. Post comment on GitHub
   ↓
12. Done! (Total time: 10-30 seconds)
```

### Comment Q&A Flow

```
1. User comments with @bot-name
   ↓
2. GitHub sends webhook
   ↓
3. Bot checks if mentioned
   ↓
4. Extract question
   ↓
5. Query ChromaDB
   ↓
6. Call GPT-4
   ↓
7. Post response
   ↓
8. Done! (Total time: 2-5 seconds)
```

## Authentication Flow

### GitHub App Authentication

```
1. Bot generates JWT
   • Uses App ID
   • Signs with Private Key
   • Valid for 10 minutes
   ↓
2. Bot requests installation token
   • Uses JWT to authenticate
   • Gets token for specific installation
   • Token valid for 1 hour
   ↓
3. Bot caches token
   • Reuses until expiry
   • Reduces API calls
   ↓
4. Bot makes API calls
   • Uses installation token
   • Can access repos
   • Can post comments
```

## Storage Architecture

### ChromaDB Collections

```
Collection: "username-repo"
  ↓
Documents: [
  {
    id: "username-repo_0",
    content: "file contents...",
    metadata: {
      file_path: "src/main.py",
      file_type: ".py"
    },
    embedding: [0.123, 0.456, ...]
  },
  ...
]
```

### File System

```
bot_backend/
├── chroma_db/              # ChromaDB storage
│   └── username-repo/      # Per-repo collection
├── repos/                  # Cloned repositories
│   └── username-repo/      # Local clone
└── bot.log                 # Application logs
```

## Performance Optimizations

### 1. Caching
- **Installation tokens**: Cached for 1 hour
- **Embeddings**: Persistent in ChromaDB
- **Repository clones**: Reused if exists

### 2. Background Processing
- Webhooks return immediately
- Indexing happens in background
- No timeout issues

### 3. File Filtering
- Skip binary files
- Skip node_modules, .git, etc.
- Limit file size (1MB default)

### 4. Shallow Clones
- Only clone latest commit
- Faster cloning
- Less disk space

### 5. Batch Processing
- Index files in batches of 100
- Reduces API calls
- Faster indexing

## Security

### 1. Webhook Verification
```python
HMAC-SHA256(webhook_secret, payload) == signature
```

### 2. GitHub App Authentication
- JWT signed with private key
- Short-lived tokens (1 hour)
- Scoped permissions

### 3. Environment Variables
- API keys in .env
- Never committed to Git
- Loaded at runtime

### 4. Input Validation
- Verify event types
- Sanitize user input
- Handle errors gracefully

## Scalability

### Current Limits
- **Concurrent requests**: ~100 (FastAPI default)
- **Repository size**: Limited by disk space
- **API rate limits**: GitHub (5000/hour), OpenAI (varies)

### Scaling Strategies

**Horizontal Scaling:**
```
Load Balancer
  ↓
┌─────┬─────┬─────┐
│Bot 1│Bot 2│Bot 3│
└─────┴─────┴─────┘
  ↓     ↓     ↓
Shared ChromaDB
```

**Vertical Scaling:**
- Increase server resources
- More CPU for faster indexing
- More RAM for larger repos
- More disk for more repos

**Optimization:**
- Add Redis for caching
- Add job queue (Celery)
- Add database for metadata
- Implement rate limiting

## Monitoring

### Key Metrics
- Webhook response time
- Indexing duration
- API call latency
- Error rate
- Disk usage

### Logging
```python
INFO: Webhook received: issues
INFO: Processing issue #123
INFO: Repository indexed: 45 files
INFO: AI response generated: 2.3s
INFO: Comment posted successfully
```

### Alerts
- Webhook failures
- API errors
- Disk space low
- High latency

## Error Handling

### Retry Strategy
```
Attempt 1 → Fail
  ↓ (wait 1s)
Attempt 2 → Fail
  ↓ (wait 2s)
Attempt 3 → Fail
  ↓
Log error & notify
```

### Graceful Degradation
- If indexing fails → Use cached data
- If AI fails → Return generic message
- If GitHub API fails → Retry later

## Future Enhancements

### Phase 1 (Next Month)
- PR review automation
- Code quality checks
- Custom prompts per repo

### Phase 2 (3-6 Months)
- Multi-language support
- Integration with Jira/Linear
- Team collaboration features

### Phase 3 (6-12 Months)
- Enterprise features
- Analytics dashboard
- Custom AI models
- Self-hosted option
