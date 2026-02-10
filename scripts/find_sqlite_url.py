
import urllib.request
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://github.com/HistoricalChristianFaith/Commentaries-Database/releases/latest"
try:
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0'}
    )
    with urllib.request.urlopen(req, context=ctx) as response:
        html = response.read().decode('utf-8')
        # Look for links ending in .sqlite
        sqlite_links = re.findall(r'href=[\'"]?([^\'" >]+\.sqlite)', html)
        for link in sqlite_links:
            print(f"Found match: https://github.com{link}" if link.startswith('/') else link)
            
        # Also look for anything looking like a database download
        db_links = re.findall(r'href=[\'"]?([^\'" >]+database[^\'" >]*)', html)
        for link in db_links:
             print(f"Potential match: https://github.com{link}" if link.startswith('/') else link)

except Exception as e:
    print(e)
