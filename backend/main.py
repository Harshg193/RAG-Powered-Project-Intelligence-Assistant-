from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

from backend.core.rag_pipeline import RAGPipeline
from backend.ingestion.ppt_parser import extract_project_data

app = FastAPI(title="Project Intelligence Assistant")

# Initialize Pipeline globally (or cache it)
rag = None

# Set up static files for frontend
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frontend_dir = os.path.join(base_dir, "frontend")

import asyncio

@app.on_event("startup")
async def startup_event():
    print("Starting background task to initialize RAG Pipeline...")
    asyncio.create_task(initialize_rag())

async def initialize_rag():
    global rag
    print("Initializing RAG Pipeline (downloading models if necessary)...")
    # This runs in a thread since it's blocking
    loop = asyncio.get_event_loop()
    rag = await loop.run_in_executor(None, RAGPipeline)
    
    # Check if ChromaDB is populated
    try:
        count = rag.vector_store.collection.count()
        if count == 0:
            print("ChromaDB is empty. Ingesting DOCX files from Separated Documents...")
            from backend.ingestion.doc_parser import extract_project_data
            import glob
            
            dir1 = os.path.join(base_dir, "Word Doc (Dataset_project_repository)")
            dir2 = os.path.join(base_dir, "Separated Documents")
            
            doc_files = []
            if os.path.exists(dir1):
                doc_files.extend(glob.glob(os.path.join(dir1, "*.docx")))
            if os.path.exists(dir2):
                doc_files.extend(glob.glob(os.path.join(dir2, "*.docx")))

            if doc_files:
                project_dict = {}
                for doc_path in doc_files:
                    print(f"Parsing {doc_path}...")
                    projects = await loop.run_in_executor(None, extract_project_data, doc_path)
                    for p in projects:
                        pid = p['id']
                        if pid not in project_dict:
                            project_dict[pid] = p
                        else:
                            # Merge: keep non-empty / non-zero fields
                            for k, v in p.items():
                                if v and (not project_dict[pid].get(k) or project_dict[pid].get(k) == 0):
                                    project_dict[pid][k] = v
                
                all_projects = list(project_dict.values())
                if all_projects:
                    await loop.run_in_executor(None, rag.vector_store.add_projects, all_projects)
                    print(f"Ingestion complete. Extracted and deduplicated {len(all_projects)} unique projects.")
                else:
                    print("Warning: No projects extracted from DOCX files.")
            else:
                print(f"Warning: No DOCX files found in directories.")
        else:
            print(f"ChromaDB already contains {count} projects. Skipping ingestion.")
    except Exception as e:
        print(f"Startup ingestion error: {e}")

class QueryRequest(BaseModel):
    query: str

@app.post("/api/chat")
async def chat_endpoint(req: QueryRequest):
    if not rag:
        return {"answer": "System is still initializing. Please try again in a moment."}
    
    response = rag.query(req.query)
    return response

@app.get("/api/projects")
async def get_all_projects():
    if not rag:
        return {"projects": []}
    
    # Retrieve all documents
    try:
        results = rag.vector_store.collection.get()
        metadatas = results.get("metadatas", [])
        return {"projects": metadatas}
    except Exception as e:
        print("Error fetching projects:", e)
        return {"projects": []}

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(frontend_dir, "index.html"))

# Mount static folder for CSS and JS
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=9010)
