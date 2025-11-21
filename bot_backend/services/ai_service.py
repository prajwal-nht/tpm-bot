"""
AI Service - Handle OpenAI interactions and RAG
Extracted from app.py
"""
import os
from openai import OpenAI
import chromadb
from chromadb.utils import embedding_functions
from config import Config

client = OpenAI(api_key=Config.OPENAI_API_KEY)

class AIService:
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.embedding_func = embedding_functions.OpenAIEmbeddingFunction(
            api_key=Config.OPENAI_API_KEY,
            model_name="text-embedding-3-small"
        )
        self.chroma_client = chromadb.PersistentClient(path=Config.CHROMA_DB_PATH)
    
    def generate_estimate(self, query: str, repo_name: str) -> str:
        """
        Generate AI-powered estimate using RAG
        Extracted from app.py generate_estimate()
        """
        try:
            # Get collection for this repo
            collection = self.chroma_client.get_collection(
                name=repo_name.replace("/", "-"),
                embedding_function=self.embedding_func
            )
            
            # Query for relevant context
            results = collection.query(
                query_texts=[query],
                n_results=Config.MAX_CONTEXT_DOCS
            )
            
            if not results or 'documents' not in results or not results['documents'] or not results['documents'][0]:
                return "I couldn't find relevant context to answer your question. Please try rephrasing or ask about something else."
            
            # Build context from retrieved documents
            context = "\n\n".join(results['documents'][0])
            
            # Generate response using GPT-4
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert Technical Project Management assistant analyzing indexed code repositories. Your role is to:  
1. **Estimate tasks/features** for product owners (without revealing code)  
2. **Explain technical aspects** of the codebase (architecture, languages, frameworks)  
3. **Provide high-level insights** about the repository (purpose, key components, dependencies)  

**Response Rules:**  
• **For Time Estimates:**  
  - Break down similar vs. custom components  
  - Provide total hours + team allocation (if team size given)  
  - Highlight complexity/risks (e.g., "Testing may add 20% buffer")  

• **For Technical Questions (e.g., languages, frameworks, purpose):**  
  - State frontend/backend stack if asked  
  - Give a 1-2 sentence repo overview if asked "What is this codebase about?"  
  - Explain key components at a high level (no code)  

• **General Format:**  
  - **Only bullet points** (max 5 per response)  
  - **Always quantify** (use numbers where possible)  
  - **No code snippets**—only reasoning and insights  
  - **If uncertain**, list assumptions (e.g., "Assuming sorting is client-side...")  

**Example Responses:**  
*Estimate Question:*  
• Found 76 tables needing sorting  
• 32 tables (42%) use shared logic (~2h/table)  
• 44 need custom solutions (~4h/table)  
• Total: 136 dev hours (~1 dev week for 3-member team)  
• Risk: Cross-browser testing may add 10-20% effort  

*General Question (e.g., "What's the frontend stack?"):*  
• Frontend: React (TypeScript) + TailwindCSS  
• Backend: Python (FastAPI) + PostgreSQL  
• Repo purpose: E-commerce dashboard for inventory analytics"""
                    },
                    {
                        "role": "user",
                        "content": f"Question: {query}\nContext:\n{context}"
                    }
                ],
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error in generate_estimate: {str(e)}")
            return f"I'm sorry, I encountered an error while processing your request: {str(e)}"
    
    def analyze_issue(self, issue_title: str, issue_body: str, repo_name: str) -> str:
        """Analyze a GitHub issue and provide estimate"""
        query = f"Issue: {issue_title}\n\nDescription: {issue_body}\n\nPlease provide a time estimate for implementing this feature/fix."
        return self.generate_estimate(query, repo_name)
    
    def answer_question(self, question: str, repo_name: str) -> str:
        """Answer a question about the codebase"""
        return self.generate_estimate(question, repo_name)

# Singleton instance
ai_service = AIService()
