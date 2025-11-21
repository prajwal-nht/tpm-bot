"""
GitHub API Service - Handle all GitHub interactions
"""
import requests
import jwt
import time
from typing import Optional, Dict, Any
from config import Config

class GitHubService:
    def __init__(self):
        self.app_id = Config.GITHUB_APP_ID
        self.private_key = Config.GITHUB_PRIVATE_KEY
        self._installation_tokens = {}  # Cache tokens
    
    def generate_jwt(self) -> str:
        """Generate JWT for GitHub App authentication"""
        payload = {
            "iat": int(time.time()),
            "exp": int(time.time()) + 600,  # 10 minutes
            "iss": self.app_id
        }
        return jwt.encode(payload, self.private_key, algorithm="RS256")
    
    def get_installation_token(self, installation_id: int) -> str:
        """Get installation access token (cached)"""
        # Check cache
        if installation_id in self._installation_tokens:
            token_data = self._installation_tokens[installation_id]
            if token_data["expires_at"] > time.time() + 60:  # 1 min buffer
                return token_data["token"]
        
        # Generate new token
        jwt_token = self.generate_jwt()
        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Accept": "application/vnd.github+json"
        }
        
        url = f"https://api.github.com/app/installations/{installation_id}/access_tokens"
        response = requests.post(url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        token = data["token"]
        expires_at = time.time() + 3600  # 1 hour
        
        # Cache token
        self._installation_tokens[installation_id] = {
            "token": token,
            "expires_at": expires_at
        }
        
        return token
    
    def post_comment(self, repo_full_name: str, issue_number: int, 
                    comment_body: str, installation_id: int):
        """Post a comment on an issue or PR"""
        token = self.get_installation_token(installation_id)
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json"
        }
        
        url = f"https://api.github.com/repos/{repo_full_name}/issues/{issue_number}/comments"
        data = {"body": comment_body}
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    
    def get_repo_contents(self, repo_full_name: str, path: str, 
                         installation_id: int) -> Dict[str, Any]:
        """Get repository contents"""
        token = self.get_installation_token(installation_id)
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json"
        }
        
        url = f"https://api.github.com/repos/{repo_full_name}/contents/{path}"
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    
    def clone_repo(self, repo_full_name: str, installation_id: int, 
                   local_path: str):
        """Clone repository using installation token"""
        token = self.get_installation_token(installation_id)
        clone_url = f"https://x-access-token:{token}@github.com/{repo_full_name}.git"
        
        from git import Repo
        Repo.clone_from(clone_url, local_path, depth=Config.CLONE_DEPTH)
        
        return local_path

# Singleton instance
github_service = GitHubService()
