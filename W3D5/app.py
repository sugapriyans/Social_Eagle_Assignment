import requests
from bs4 import BeautifulSoup

URL = "https://www.bbc.com/news"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

page = requests.get(URL, headers=headers, timeout=10)
if page.status_code != 200:
    print(f"Failed to load page: {page.status_code}")
    exit()

soup = BeautifulSoup(page.text, "html.parser")
items = soup.select('h2[data-testid="card-headline"]')

headlines = []
for item in items:
    text = item.get_text(strip=True)
    if text and text not in headlines:   # skip empty + duplicates
        headlines.append(text)
    if len(headlines) == 5:
        break

if len(headlines) < 5:
    print(f"Only found {len(headlines)} headlines.")

for i, h in enumerate(headlines, 1):
    print(f"{i}. {h}")