"""
Indexing Service - Handle repository cloning and indexing
Extracted and optimized from app.py
"""
import os
import shutil
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions
from git import Repo
from config import Config
from services.github_service import github_service

class IndexingService:
    def __init__(self):
        self.chroma_client = chromadb.PersistentClient(path=Config.CHROMA_DB_PATH)
        self.embedding_func = embedding_functions.OpenAIEmbeddingFunction(
            api_key=Config.OPENAI_API_KEY,
            model_name="text-embedding-3-small"
        )
        os.makedirs(Config.REPOS_DIR, exist_ok=True)
    
    def is_repo_indexed(self, repo_name: str) -> bool:
        """Check if repository is already indexed"""
        try:
            collection = self.chroma_client.get_collection(
                name=repo_name,
                embedding_function=self.embedding_func
            )
            return collection.count() > 0
        except:
            return False
    
    def should_index_file(self, file_path: str) -> bool:
        """Determine if file should be indexed"""
        # Skip binary files
        binary_extensions = {
            '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg',
            '.pdf', '.zip', '.tar', '.gz', '.exe', '.dll',
            '.so', '.dylib', '.woff', '.woff2', '.ttf', '.eot'
        }
        
        if Path(file_path).suffix.lower() in binary_extensions:
            return False
        
        # Skip files matching ignore patterns
        for pattern in Config.IGNORE_PATTERNS:
            if Path(file_path).match(pattern):
                return False
        
        # Check file size
        try:
            if os.path.getsize(file_path) > Config.MAX_FILE_SIZE:
                return False
        except:
            return False
        
        return True
    
    async def index_repository(self, repo_full_name: str, installation_id: int):
        """Clone and index a repository"""
        try:
            repo_name = repo_full_name.replace("/", "-")
            local_path = os.path.join(Config.REPOS_DIR, repo_name)
            
            print(f"📦 Indexing repository: {repo_full_name}")
            
            # 1. Clone repository
            if os.path.exists(local_path):
                print(f"🗑️ Removing existing clone...")
                try:
                    shutil.rmtree(local_path)
                except Exception as e:
                    print(f"⚠️ Error removing directory: {e}")
                    # Try harder to remove
                    import time
                    time.sleep(1)
                    try:
                        shutil.rmtree(local_path, ignore_errors=True)
                    except:
                        pass
            
            print(f"⬇️ Cloning repository...")
            github_service.clone_repo(repo_full_name, installation_id, local_path)
            
            # 2. Create or get collection
            try:
                # Try to delete existing collection
                self.chroma_client.delete_collection(name=repo_name)
                print(f"🗑️ Deleted existing collection: {repo_name}")
            except:
                pass
            
            # Create new collection
            collection = self.chroma_client.create_collection(
                name=repo_name,
                embedding_function=self.embedding_func
            )
            
            # 3. Index files
            print(f"📄 Indexing files...")
            documents = []
            metadatas = []
            ids = []
            file_count = 0
            
            for root, dirs, files in os.walk(local_path):
                # Skip .git directory
                if '.git' in root:
                    continue
                
                for file in files:
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, local_path)
                    
                    if not self.should_index_file(file_path):
                        continue
                    
                    try:
                        # Read file content
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        if not content.strip():
                            continue
                        
                        # Chunk large files (max ~6000 chars to stay under token limit)
                        max_chunk_size = 6000
                        if len(content) > max_chunk_size:
                            # Split into chunks
                            chunks = [content[i:i+max_chunk_size] for i in range(0, len(content), max_chunk_size)]
                            for chunk_idx, chunk in enumerate(chunks):
                                documents.append(chunk)
                                metadatas.append({
                                    "file_path": f"{relative_path} (part {chunk_idx+1}/{len(chunks)})",
                                    "file_type": Path(file).suffix
                                })
                                ids.append(f"{repo_name}_{file_count}_{chunk_idx}")
                            file_count += 1
                        else:
                            # Add to batch
                            documents.append(content)
                            metadatas.append({
                                "file_path": relative_path,
                                "file_type": Path(file).suffix
                            })
                            ids.append(f"{repo_name}_{file_count}")
                            file_count += 1
                        
                        # Batch insert every 100 files
                        if len(documents) >= 100:
                            collection.add(
                                documents=documents,
                                metadatas=metadatas,
                                ids=ids
                            )
                            print(f"  ✅ Indexed {file_count} files...")
                            documents = []
                            metadatas = []
                            ids = []
                    
                    except Exception as e:
                        print(f"  ⚠️ Error indexing {relative_path}: {str(e)}")
                        continue
            
            # Insert remaining files
            if documents:
                collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
            
            print(f"✅ Successfully indexed {file_count} files from {repo_full_name}")
            return True
            
        except Exception as e:
            print(f"❌ Error indexing repository: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

# Singleton instance
indexing_service = IndexingService()
