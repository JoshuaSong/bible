
import urllib.request
import os
import ssl

# Ignore SSL certificate errors
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

DATA_DIR = "data"
# URL for the compiled SQLite database (using a specific tag or latest if possible, but hardcoding a recent tag is safer if latest link is unstable. I'll try latest first.)
# Based on search, it's HistoricalChristianFaith/Commentaries-Database
SQLITE_URL = "https://github.com/HistoricalChristianFaith/Commentaries-Database/releases/download/latest/commentaries.sqlite"

def download_file(url, filename):
    print(f"Downloading {filename} from {url}...")
    file_path = os.path.join(DATA_DIR, filename)
    try:
        # User-Agent is often required for GitHub releases
        req = urllib.request.Request(
            url, 
            data=None, 
            headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_9_3) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/35.0.1916.47 Safari/537.36'
            }
        )
        with urllib.request.urlopen(req, context=ctx) as response, open(file_path, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print(f"Saved to {file_path}")
    except Exception as e:
         print(f"Failed to download {filename}: {e}")

def main():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    download_file(SQLITE_URL, "commentaries.sqlite")

if __name__ == "__main__":
    main()
