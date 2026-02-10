
import chromadb
from chromadb.utils import embedding_functions
import sys

DB_PATH = "data/chroma_db"
COLLECTION_NAME = "bible_verses"

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 query_rag.py 'Your question here'")
        sys.exit(1)
        
    query_text = sys.argv[1]
    
    print(f"Querying: {query_text}")
    print("Loading ChromaDB...")
    
    client = chromadb.PersistentClient(path=DB_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = client.get_collection(name=COLLECTION_NAME, embedding_function=ef)
    
    results = collection.query(
        query_texts=[query_text],
        n_results=5
    )
    
    print("\nResults:")
    for i in range(len(results['documents'][0])):
        doc = results['documents'][0][i]
        meta = results['metadatas'][0][i]
        dist = results['distances'][0][i]
        
        print(f"--- Result {i+1} (Distance: {dist:.4f}) ---")
        print(f"Ref: {meta['book']} {meta['chapter']}:{meta['verse']}")
        print(f"Content:\n{doc[:200]}...") # Print first 200 chars
        print("-" * 30)

if __name__ == "__main__":
    main()
