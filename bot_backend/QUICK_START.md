# 🚀 Quick Start Guide

Get your TPM Estimator Bot running in 15 minutes!

## Prerequisites

- Python 3.8+
- OpenAI API key
- GitHub account
- ngrok (for local testing)

## Step 1: Install (2 minutes)

```bash
cd bot_backend
pip install -r requirements.txt
```

## Step 2: Configure (3 minutes)

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI key
# OPENAI_API_KEY=sk-proj-your-key-here
```

## Step 3: Test Locally (2 minutes)

```bash
# Start the server
python main.py

# In another terminal, test it
curl http://localhost:8000/health
# Should return: {"status":"healthy"}
```

## Step 4: Expose with ngrok (2 minutes)

```bash
# In another terminal
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
```

## Step 5: Create GitHub App (5 minutes)

1. Go to: https://github.com/settings/apps/new

2. Fill in:
   - **Name**: TPM Estimator Bot (or your preferred name)
   - **Homepage URL**: https://github.com/yourusername
   - **Webhook URL**: `https://abc123.ngrok.io/webhooks/github` (your ngrok URL)
   - **Webhook Secret**: Generate a random string (save it!)

3. **Permissions** (Repository permissions):
   - Contents: Read & write
   - Issues: Read & write
   - Pull requests: Read & write
   - Metadata: Read-only

4. **Subscribe to events**:
   - ✅ Issues
   - ✅ Issue comments
   - ✅ Pull requests

5. Click "Create GitHub App"

6. **Generate Private Key**:
   - Scroll down and click "Generate a private key"
   - Download the .pem file

7. **Note your App ID** (shown at the top of the page)

## Step 6: Update .env (1 minute)

```bash
# Edit .env and add:
GITHUB_APP_ID=123456  # Your App ID
GITHUB_WEBHOOK_SECRET=your-webhook-secret  # The secret you generated

# For the private key, open the .pem file and copy its content:
GITHUB_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
(paste the entire key here)
-----END RSA PRIVATE KEY-----"
```

## Step 7: Restart & Test (2 minutes)

```bash
# Stop the server (Ctrl+C) and restart
python main.py

# You should see:
# INFO: Application startup complete
```

## Step 8: Install on Test Repo (2 minutes)

1. Go to your GitHub App page: https://github.com/settings/apps
2. Click on your app name
3. Click "Install App" in the left sidebar
4. Select a test repository
5. Click "Install"

## Step 9: Test It! (1 minute)

1. Go to your test repository
2. Create a new issue:
   ```
   Title: Add user authentication
   Body: We need to implement login and logout functionality
   ```

3. Wait 10-30 seconds

4. **The bot should comment with an estimate!** 🎉

## Step 10: Test Q&A (1 minute)

1. Comment on the issue:
   ```
   @your-bot-name What technologies does this project use?
   ```

2. The bot should respond with information about your codebase!

---

## ✅ Success!

Your bot is now running! Here's what happens:

1. **Issue Created** → Bot indexes repo (first time only) → Posts estimate
2. **Comment with @mention** → Bot answers question about codebase
3. **PR Created** → (Coming soon) Bot reviews changes

---

## 🐛 Troubleshooting

### Bot doesn't respond?

**Check 1: Is the server running?**
```bash
curl http://localhost:8000/health
```

**Check 2: Is ngrok running?**
```bash
curl https://your-ngrok-url.ngrok.io/health
```

**Check 3: Check webhook deliveries**
1. Go to your GitHub App settings
2. Click "Advanced" tab
3. Look at "Recent Deliveries"
4. Click on a delivery to see the response

**Check 4: Check server logs**
Look for errors in your terminal where `python main.py` is running

### Common Issues

**"Invalid signature"**
- Make sure GITHUB_WEBHOOK_SECRET in .env matches what you set in GitHub App

**"Repository not found"**
- Make sure you installed the app on the repository
- Check that the app has correct permissions

**"OpenAI API error"**
- Verify your OPENAI_API_KEY is correct
- Check you have credits in your OpenAI account

---

## 📚 Next Steps

1. **Read the full guide**: See `IMPLEMENTATION_GUIDE.md` for deployment
2. **Customize**: Edit `config.py` to adjust bot behavior
3. **Deploy**: Follow deployment guide to move to production

---

## 🎯 Quick Commands Reference

```bash
# Start bot
python main.py

# Start ngrok
ngrok http 8000

# Test health
curl http://localhost:8000/health

# View logs
# Just watch the terminal where python main.py is running

# Stop bot
# Press Ctrl+C in the terminal
```

---

**Need help? Check the logs first, then review the IMPLEMENTATION_GUIDE.md for detailed troubleshooting!**
