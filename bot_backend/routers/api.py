"""
API Router - Optional REST API endpoints
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.indexing_service import indexing_service
from services.ai_service import ai_service

router = APIRouter()

class AnalyzeRequest(BaseModel):
    repo_full_name: str
    question: str

@router.get("/repos")
async def list_repos():
    """List all indexed repositories"""
    try:
        collections = indexing_service.chroma_client.list_collections()
        repos = [
            {
                "name": col.name,
                "count": col.count()
            }
            for col in collections
        ]
        return {"repositories": repos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze")
async def analyze_repo(request: AnalyzeRequest):
    """Manually analyze a repository (for testing)"""
    try:
        repo_name = request.repo_full_name.replace("/", "-")
        
        if not indexing_service.is_repo_indexed(repo_name):
            raise HTTPException(
                status_code=404,
                detail="Repository not indexed. Please trigger via GitHub issue first."
            )
        
        answer = ai_service.answer_question(request.question, repo_name)
        
        return {
            "repo": request.repo_full_name,
            "question": request.question,
            "answer": answer
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
