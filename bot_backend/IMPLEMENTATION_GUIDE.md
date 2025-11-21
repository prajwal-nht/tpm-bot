# TPM Estimator Bot - Complete Implementation Guide

## 📊 Current Progress: 40% → 100%

### ✅ What's Done (40%)
- [x] Backend core logic (from app.py)
- [x] AI/RAG system (OpenAI + ChromaDB)
- [x] Repository indexing
- [x] GitHub OAuth (for web app)

### 🚧 What We Just Built (30%)
- [x] Bot backend structure
- [x] Webhook receiver
- [x] GitHub App authentication
- [x] Event handlers (issues, comments)
- [x] Indexing service (optimized)
- [x] Configuration system

### 📝 What's Left (30%)
- [ ] GitHub App setup
- [ ] Testing & debugging
- [ ] Deployment
- [ ] Documentation

---

## 🚀 Implementation Timeline

### Week 1: Setup & Testing (Days 1-5)

#### Day 1: Environment Setup (2-3 hours)
**Tasks:**
1. Install dependencies
2. Configure environment variables
3. Test local server

**Commands:**
```bash
cd bot_backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
python main.py
```

**Verification:**
- Visit http://localhost:8000
- Should see: `{"name": "TPM Estimator Bot", "status": "running"}`

---

#### Day 2: GitHub App Creation (1-2 hours)

**Step-by-Step:**

1. **Create GitHub App**
   - Go to: https://github.com/settings/apps/new
   - Fill in:
     ```
     Name: TPM Estimator Bot
     Homepage URL: https://github.com/yourusername/tpm-bot
     Webhook URL: https://your-ngrok-url.ngrok.io/webhooks/github
     Webhook Secret: [generate strong secret]
     ```

2. **Set Permissions**
   ```
   Repository permissions:
   - Contents: Read & write
   - Issues: Read & write
   - Pull requests: Read & write
   - Metadata: Read-only
   ```

3. **Subscribe to Events**
   - [x] Issues
   - [x] Issue comments
   - [x] Pull requests

4. **Generate Private Key**
   - Click "Generate a private key"
   - Download the .pem file
   - Copy content to .env as GITHUB_PRIVATE_KEY

5. **Note Your App ID**
   - Copy the App ID from the settings page
   - Add to .env as GITHUB_APP_ID

**Update .env:**
```bash
OPENAI_API_KEY=sk-proj-your-key-here
GITHUB_APP_ID=123456
GITHUB_WEBHOOK_SECRET=your-webhook-secret
GITHUB_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
-----END RSA PRIVATE KEY-----"
```

---

#### Day 3: Local Testing with ngrok (2-3 hours)

**Setup ngrok:**
```bash
# Install ngrok
# Windows: Download from https://ngrok.com/download
# Mac: brew install ngrok
# Linux: snap install ngrok

# Start ngrok
ngrok http 8000
```

**Update GitHub App:**
1. Copy the ngrok URL (e.g., https://abc123.ngrok.io)
2. Go to your GitHub App settings
3. Update Webhook URL to: `https://abc123.ngrok.io/webhooks/github`
4. Save changes

**Test Webhook:**
```bash
# In GitHub App settings, go to "Advanced" tab
# Click "Redeliver" on the ping event
# Check your terminal for: "📥 Received webhook: ping"
```

**Install App on Test Repo:**
1. Go to your GitHub App page
2. Click "Install App"
3. Select a test repository
4. Install

---

#### Day 4: End-to-End Testing (3-4 hours)

**Test Scenario 1: Issue Creation**
1. Create an issue in your test repo:
   ```
   Title: Add user authentication
   Body: We need to add login/logout functionality with JWT tokens
   ```

2. **Expected Behavior:**
   - Bot receives webhook
   - Clones and indexes repo (first time)
   - Generates estimate
   - Posts comment with estimate

3. **Check Logs:**
   ```
   📥 Received webhook: issues
   🎫 Processing new issue #1 in username/repo
   📦 Repository not indexed, indexing now...
   ⬇️ Cloning repository...
   📄 Indexing files...
   ✅ Successfully indexed 45 files
   🤖 Generating estimate...
   💬 Posting comment...
   ✅ Successfully processed issue #1
   ```

**Test Scenario 2: Comment Q&A**
1. Comment on the issue:
   ```
   @tpm-estimator What authentication libraries does this project use?
   ```

2. **Expected Behavior:**
   - Bot receives webhook
   - Repo already indexed (fast)
   - Queries AI
   - Posts response

**Test Scenario 3: Error Handling**
1. Create issue with vague description
2. Bot should still respond (with assumptions)

---

#### Day 5: Debugging & Optimization (2-3 hours)

**Common Issues:**

**Issue 1: Webhook not received**
```bash
# Check ngrok is running
curl https://your-ngrok-url.ngrok.io/health

# Check GitHub webhook deliveries
# Go to App settings → Advanced → Recent Deliveries
# Look for failed deliveries and error messages
```

**Issue 2: Signature verification fails**
```python
# Verify webhook secret matches
# Check config.py has correct GITHUB_WEBHOOK_SECRET
```

**Issue 3: Bot doesn't comment**
```bash
# Check installation ID
# Verify private key is correct
# Check GitHub API rate limits
```

**Issue 4: Indexing fails**
```bash
# Check disk space
# Verify OpenAI API key
# Check file permissions
```

**Performance Optimization:**
```python
# In config.py, adjust:
MAX_CONTEXT_DOCS = 15  # Increase for better context
MAX_FILE_SIZE = 500_000  # Reduce for faster indexing
IGNORE_PATTERNS = [
    "node_modules/**",
    "*.min.js",
    # Add more patterns
]
```

---

### Week 2: Deployment (Days 6-10)

#### Day 6-7: Choose & Setup Hosting

**Option A: Railway (Recommended - Easiest)**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Add environment variables
railway variables set OPENAI_API_KEY=sk-...
railway variables set GITHUB_APP_ID=123456
railway variables set GITHUB_WEBHOOK_SECRET=your-secret
railway variables set GITHUB_PRIVATE_KEY="-----BEGIN RSA..."

# Deploy
railway up
```

**Option B: Render**
1. Create account at render.com
2. New Web Service → Connect GitHub repo
3. Settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables
5. Deploy

**Option C: AWS EC2**
```bash
# Launch EC2 instance (t2.micro for testing)
# SSH into instance
ssh -i your-key.pem ubuntu@your-ip

# Install dependencies
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt

# Run with systemd
sudo nano /etc/systemd/system/tpm-bot.service
# [Service]
# ExecStart=/usr/bin/python3 /path/to/main.py
# Restart=always

sudo systemctl enable tpm-bot
sudo systemctl start tpm-bot
```

---

#### Day 8: Update GitHub App

**Update Webhook URL:**
1. Get your production URL (e.g., https://tpm-bot.railway.app)
2. Go to GitHub App settings
3. Update Webhook URL to: `https://tpm-bot.railway.app/webhooks/github`
4. Save

**Test Production:**
1. Create issue in test repo
2. Verify bot responds
3. Check production logs

---

#### Day 9: Monitoring & Logging

**Add Logging:**
```python
# In main.py, add:
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
```

**Monitor:**
- Check logs regularly
- Monitor API usage (OpenAI)
- Track webhook deliveries
- Monitor disk space (for repos)

---

#### Day 10: Documentation & Handoff

**Create User Guide:**
1. How to install bot on repos
2. How to use bot (examples)
3. Troubleshooting guide

**Create Admin Guide:**
1. How to deploy updates
2. How to monitor
3. How to debug issues

---

## 📋 Checklist

### Pre-Launch
- [ ] All environment variables set
- [ ] GitHub App created and configured
- [ ] Webhook signature verification working
- [ ] Bot responds to issues
- [ ] Bot responds to comments
- [ ] Indexing works correctly
- [ ] AI responses are accurate
- [ ] Error handling works

### Launch
- [ ] Deployed to production
- [ ] GitHub App webhook updated
- [ ] Tested on production
- [ ] Monitoring set up
- [ ] Documentation complete

### Post-Launch
- [ ] Monitor for 24 hours
- [ ] Fix any issues
- [ ] Gather feedback
- [ ] Optimize based on usage

---

## 🎯 Success Metrics

**Week 1:**
- Bot responds to 100% of issues
- Average response time < 30 seconds
- Indexing completes successfully
- No webhook errors

**Week 2:**
- Production deployment stable
- 99% uptime
- User feedback positive
- Ready for wider rollout

---

## 🆘 Support

**If you get stuck:**
1. Check logs first
2. Verify environment variables
3. Test webhook delivery in GitHub
4. Check OpenAI API status
5. Review this guide

**Common Commands:**
```bash
# Check if server is running
curl http://localhost:8000/health

# Test webhook endpoint
curl http://localhost:8000/webhooks/test

# View logs
tail -f bot.log

# Restart server
# Ctrl+C then python main.py
```

---

## 🎉 Next Steps After Completion

1. **Add More Features:**
   - PR review automation
   - Code quality checks
   - Automated testing suggestions

2. **Improve AI:**
   - Fine-tune prompts
   - Add more context
   - Implement caching

3. **Scale:**
   - Add database for persistence
   - Implement job queue
   - Add rate limiting

4. **Monitor:**
   - Set up alerts
   - Track metrics
   - Gather analytics

---

**You're now ready to build your GitHub bot! Start with Day 1 and work through each step. Good luck! 🚀**
