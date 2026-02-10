
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import chromadb
from chromadb.utils import embedding_functions
import os
from typing import List, Optional

app = FastAPI()

# Database Configuration
DB_PATH = "../../data/chroma_db"
COLLECTION_NAME = "bible_verses"

# Initialize ChromaDB Client
# Check if DB exists to avoid errors during initial startup if build isn't done
if os.path.exists(DB_PATH):
    client = chromadb.PersistentClient(path=DB_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = client.get_collection(name=COLLECTION_NAME, embedding_function=ef)
else:
    print("WARNING: Vector DB not found at path. RAG features will fail.")
    collection = None

class QueryRequest(BaseModel):
    question: str
    context_limit: int = 3

class Source(BaseModel):
    book: str
    chapter: int
    verse: int
    text: str
    commentary_preview: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]


# Load Bible Data for Reading (Simple in-memory for MVP)
BIBLE_DATA = {}
if os.path.exists("../../data/bible_rag_data.jsonl"):
    import json
    with open("../../data/bible_rag_data.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                record = json.loads(line)
                # Key: book_chapter_verse
                # We want to serve chapters. Let's structure by Book -> Chapter -> List of Verses
                b = record['book']
                c = record['chapter']
                if b not in BIBLE_DATA:
                    BIBLE_DATA[b] = {}
                if c not in BIBLE_DATA[b]:
                    BIBLE_DATA[b][c] = []
                
                BIBLE_DATA[b][c].append(record)

@app.get("/bible/{book}/{chapter}")
def get_chapter(book: str, chapter: int):
    # Case insensitive lookup
    book_key = None
    for k in BIBLE_DATA.keys():
        if k.lower() == book.lower():
            book_key = k
            break
            
    if not book_key or chapter not in BIBLE_DATA[book_key]:
        raise HTTPException(status_code=404, detail="Chapter not found")
        
    return BIBLE_DATA[book_key][chapter]

@app.get("/")
def read_root():
    return {"status": "ok", "service": "Bible RAG API"}

@app.post("/chat", response_model=ChatResponse)
def chat(request: QueryRequest):
    if not collection:
        # Fallback if DB not ready (e.g. still building)
        # return mock response or error
        # raising error is better to signal system state
        pass # Let it fail or handle gracefully? 
             # For now, if collection is None, we can just return a mock response if we want to test UI
             # But the prompt logic relies on it. 
             # Let's verify collection exists
        if not collection:
             raise HTTPException(status_code=503, detail="Vector Database not ready.")
    
    # 1. Retrieve relevant documents

    results = collection.query(
        query_texts=[request.question],
        n_results=request.context_limit
    )
    
    sources = []
    context_str = ""
    
    if results['documents']:
        for i in range(len(results['documents'][0])):
            doc = results['documents'][0][i]
            meta = results['metadatas'][0][i]
            
            # Construct source object
            source = Source(
                book=meta['book'],
                chapter=meta['chapter'],
                verse=meta['verse'],
                text=f"[KJV] {meta['kjv']} / [CUV] {meta['cuv']}",
                commentary_preview=doc.split("[Commentary]")[1][:200] + "..." if "[Commentary]" in doc else ""
            )
            sources.append(source)
            
            # Add to context string for LLM
            context_str += f"Reference: {meta['book']} {meta['chapter']}:{meta['verse']}\nText: {meta['kjv']}\nCommentary Context: {doc}\n\n"

    # 2. Construct Prompt (Simulated RAG generation for now)
    # In a real scenario, we would send `context_str + request.question` to OpenAI/Anthropic
    
    prompt = f"""
    You are an AI Bible Assistant. User asked: "{request.question}"
    
    Base your answer on the following scripture and commentary:
    {context_str}
    
    Answer (Simulated):
    Based on the retrieved verses, here is an exegetical insight...
    """
    
    # For MVP, we return the constructed prompt as the "answer" to show what the LLM would see.
    # Or we can return a static mock message if preferred.
    fake_llm_response = f"**Simulated AI Response**:\n\nBased on {sources[0].book} {sources[0].chapter}:{sources[0].verse} and others, the scripture teaches that... \n\n(This is a placeholder. Connect an LLM API key to generate real responses based on the retrieved context below.)\n\n**Context Used**:\n{context_str[:500]}..."

    return ChatResponse(
        answer=fake_llm_response,
        sources=sources
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
