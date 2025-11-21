"""
Webhook Router - Handle GitHub webhook events
"""
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
import hmac
import hashlib
from config import Config
from services.webhook_service import webhook_service

router = APIRouter()

def verify_signature(payload_body: bytes, signature_header: str) -> bool:
    """Verify GitHub webhook signature"""
    if not signature_header:
        return False
    
    hash_object = hmac.new(
        Config.GITHUB_WEBHOOK_SECRET.encode('utf-8'),
        msg=payload_body,
        digestmod=hashlib.sha256
    )
    expected_signature = "sha256=" + hash_object.hexdigest()
    
    return hmac.compare_digest(expected_signature, signature_header)

@router.post("/github")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Main webhook endpoint for GitHub events
    """
    # Get raw body for signature verification
    body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256")
    
    # Verify signature
    if not verify_signature(body, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Parse payload
    payload = await request.json()
    event_type = request.headers.get("X-GitHub-Event")
    
    print(f"📥 Received webhook: {event_type}")
    
    # Route to appropriate handler (run in background)
    if event_type == "issues":
        action = payload.get("action")
        if action == "opened":
            background_tasks.add_task(
                webhook_service.handle_issue_opened,
                payload
            )
        elif action == "edited":
            background_tasks.add_task(
                webhook_service.handle_issue_edited,
                payload
            )
    
    elif event_type == "issue_comment":
        action = payload.get("action")
        if action == "created":
            background_tasks.add_task(
                webhook_service.handle_comment_created,
                payload
            )
    
    elif event_type == "pull_request":
        action = payload.get("action")
        if action == "opened":
            background_tasks.add_task(
                webhook_service.handle_pr_opened,
                payload
            )
    
    elif event_type == "ping":
        return {"message": "pong"}
    
    else:
        print(f"⚠️ Unhandled event type: {event_type}")
    
    return {"status": "accepted"}

@router.get("/test")
async def test_webhook():
    """Test endpoint to verify webhook is accessible"""
    return {
        "status": "ok",
        "message": "Webhook endpoint is accessible"
    }
