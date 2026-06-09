import chromadb
from sentence_transformers import SentenceTransformer
import os

class VectorStore:
    def __init__(self, db_dir="chroma_db", model_name="all-MiniLM-L6-v2"):
        # Make path absolute relative to this file to avoid working dir issues
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        db_path = os.path.join(base_dir, db_dir)
        
        self.client = chromadb.PersistentClient(path=db_path)
        self.model = SentenceTransformer(model_name)
        self.collection = self.client.get_or_create_collection(name="projects")
        
    def add_projects(self, projects):
        """Adds structured project data to ChromaDB."""
        ids = []
        embeddings = []
        metadatas = []
        documents = []
        
        for p in projects:
            doc_id = p["id"]
            # A rich document representation for embedding
            doc_text = f"Project Name: {p['name']}. Domain: {p['domain']}. Tech Stack: {', '.join(p['technologies'])}. Problem: {p['problem']}. Solution: {p['solution']}."
            
            emb = self.model.encode(doc_text).tolist()
            
            meta = {
                "id": p["id"],
                "name": p["name"],
                "domain": p["domain"],
                "team_size": p["team_size"],
                "duration": p["duration"],
                "technologies": ", ".join(p["technologies"]),
                "slides": ", ".join(map(str, p["slides"])),
                "problem": p.get("problem", "N/A"),
                "solution": p.get("solution", "N/A"),
                "outcomes": p.get("outcomes", "N/A"),
                "project_type": p.get("project_type", "Other")
            }
            
            ids.append(doc_id)
            documents.append(doc_text)
            embeddings.append(emb)
            metadatas.append(meta)
            
        if ids:
            self.collection.upsert(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            print(f"Upserted {len(ids)} projects into ChromaDB.")

    def search(self, query: str, metadata_filters: dict = None, top_k: int = 50):
        """Searches for projects matching the query and metadata filters."""
        emb = self.model.encode(query).tolist()
        
        # We fetch up to top_k to allow manual python filtering
        results = self.collection.query(
            query_embeddings=[emb],
            n_results=top_k,
            where=metadata_filters if metadata_filters else None
        )
        return results
