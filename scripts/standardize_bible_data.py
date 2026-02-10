
import json
import sqlite3
import re
import gzip

DATA_DIR = "data"
KJV_PATH = f"{DATA_DIR}/en_kjv.json"
CUV_PATH = f"{DATA_DIR}/zh_cuv.json"
SQLITE_PATH = f"{DATA_DIR}/commentaries.sqlite"
OUTPUT_PATH = f"{DATA_DIR}/bible_rag_data.jsonl.gz"

def normalize_book_name(name):
    # Remove spaces and lowercase
    name = name.lower().replace(" ", "")
    # Handle specific mapping if needed (e.g. "songofsolomon" matches sqlite)
    return name

def main():
    print("Loading Bible texts...")
    with open(KJV_PATH, 'r', encoding='utf-8-sig') as f:
        kjv_data = json.load(f)
    try:
        with open(CUV_PATH, 'r', encoding='utf-8-sig') as f:
            cuv_data = json.load(f)
    except Exception as e:
        print(f"Warning: Could not load CUV data: {e}")
        cuv_data = []

    conn = sqlite3.connect(SQLITE_PATH)
    cursor = conn.cursor()

    # Create a map for CUV books if structure differs, preventing index errors
    # Assuming CUV has same number of books and order for now.
    
    with gzip.open(OUTPUT_PATH, 'wt', encoding='utf-8') as out_f:
        for book_idx, kjv_book in enumerate(kjv_data):
            book_name = kjv_book['name']
            sqlite_book = normalize_book_name(book_name)
            
            # Find corresponding CUV book
            cuv_book = cuv_data[book_idx] if book_idx < len(cuv_data) else None
            
            print(f"Processing {book_name}...")
            
            chapters = kjv_book['chapters']
            for ch_idx, verses in enumerate(chapters):
                chapter_num = ch_idx + 1
                for v_idx, verse_text in enumerate(verses):
                    verse_num = v_idx + 1
                    
                    # Calculate location ID for SQLite
                    location = chapter_num * 1000000 + verse_num
                    
                    # Query commentaries
                    # Check ranges using location_start and location_end
                    cursor.execute("""
                        SELECT txt, source_title FROM commentary 
                        WHERE book = ? 
                        AND location_start <= ? 
                        AND location_end >= ?
                    """, (sqlite_book, location, location))
                    
                    commentaries = []
                    for row in cursor.fetchall():
                        commentaries.append({
                            "text": row[0],
                            "source": row[1]
                        })
                    
                    # Get CUV text
                    cuv_text = ""
                    if cuv_book and ch_idx < len(cuv_book['chapters']):
                        cuv_chapters = cuv_book['chapters']
                        if v_idx < len(cuv_chapters[ch_idx]):
                            cuv_text = cuv_chapters[ch_idx][v_idx]

                    record = {
                        "book": book_name,
                        "chapter": chapter_num,
                        "verse": verse_num,
                        "kjv": verse_text,
                        "cuv": cuv_text,
                        "commentaries": commentaries
                    }
                    
                    out_f.write(json.dumps(record, ensure_ascii=False) + "\n")

    conn.close()
    print(f"Data standardized to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
