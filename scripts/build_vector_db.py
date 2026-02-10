
import json
import chromadb
from chromadb.utils import embedding_functions
import os
import gzip

DATA_FILE = "data/bible_rag_data.jsonl.gz"
DB_PATH = "data/chroma_db"
COLLECTION_NAME = "bible_verses"

def main():
    print("Initializing ChromaDB...")
    client = chromadb.PersistentClient(path=DB_PATH)
    
    # Use a standard, high-quality model for sentence embeddings
    # 'all-MiniLM-L6-v2' is a good balance of speed and performance
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    
    try:
        client.delete_collection(name=COLLECTION_NAME)
        print(f"Deleted existing collection '{COLLECTION_NAME}'")
    except Exception as e:
        print(f"Collection '{COLLECTION_NAME}' not found or could not be deleted: {e}")
        
    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=ef)
    
    print("Loading data...")
    documents = []
    metadatas = []
    ids = []
    
    with gzip.open(DATA_FILE, 'rt', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            if not line.strip():
                continue
                
            record = json.loads(line)
            
            # Construct the text to be embedded
            # We want to embed the scripture text primarily, but maybe include commentary snippets 
            # if they are highly relevant. For now, let's focus on the scripture content (KJV + CUV)
            # and potentially the commentary text as context.
            # A good strategy is: "Book Chapter:Verse \n KJV Text \n CUV Text \n Commentary Summary"
            
            book = record['book']
            chapter = record['chapter']
            verse = record['verse']
            kjv_text = record.get('kjv', '')
            cuv_text = record.get('cuv', '')
            
            # Combine commentaries
            commentary_text = "\n".join([c['text'] for c in record.get('commentaries', [])])
            
            # Limit commentary text length to avoid token limits if using a very small model, 
            # though generic sentence transformers handle truncation.
            # Let's keep the chunk text focused.
            
            text_chunk = f"{book} {chapter}:{verse}\n[KJV] {kjv_text}\n[CUV] {cuv_text}\n[Commentary] {commentary_text[:500]}..." 
            
            # Metadata for filtering/retrieval
            metadata = {
                "book": book,
                "chapter": chapter,
                "verse": verse,
                "kjv": kjv_text,
                "cuv": cuv_text,
                "has_commentary": len(record.get('commentaries', [])) > 0
            }
            
            documents.append(text_chunk)
            metadatas.append(metadata)
            ids.append(f"{book}_{chapter}_{verse}")
            
            # Upsert in batches of 100 to avoid memory issues
            if len(documents) >= 100:
                print(f"Upserting batch up to {book} {chapter}:{verse}...")
                collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
                documents = []
                metadatas = []
                ids = []

    # Upsert remaining
    if documents:
        print(f"Upserting final batch...")
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
    print(f"Database built at {DB_PATH}")
    print(f"Total count: {collection.count()}")

if __name__ == "__main__":
    main()
