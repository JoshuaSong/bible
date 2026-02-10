
import urllib.request
import json
import os
import ssl

# Ignore SSL certificate errors
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

DATA_DIR = "data"
SOURCES = {
    "en_kjv": "https://raw.githubusercontent.com/thiagobodruk/bible/master/json/en_kjv.json",
    "zh_cuv": "https://raw.githubusercontent.com/thiagobodruk/bible/master/json/zh_cuv.json"
}

def download_file(url, filename):
    print(f"Downloading {filename} from {url}...")
    file_path = os.path.join(DATA_DIR, filename)
    try:
        with urllib.request.urlopen(url, context=ctx) as response, open(file_path, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print(f"Saved to {file_path}")
    except Exception as e:
         print(f"Failed to download {filename}: {e}")

def main():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    for name, url in SOURCES.items():
        download_file(url, f"{name}.json")

if __name__ == "__main__":
    main()
