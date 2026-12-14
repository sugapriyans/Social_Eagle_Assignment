import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

LIST_URL = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="
HEADERS = {"User-Agent": "Mozilla/5.0"}


def scrape_scheme_list(url: str) -> list[dict]:
    """Download the list page and return [{'name': ..., 'url': ...}, ...]."""
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    schemes, seen = [], set()
    for link in soup.find_all("a", href=True):
        href = link["href"]
        if "scheme_details.php" not in href:
            continue
        full_url = urljoin(url, href)
        name = link.get_text(strip=True)
        if name and full_url not in seen:
            seen.add(full_url)
            schemes.append({"name": name, "url": full_url})
    return schemes


if __name__ == "__main__":
    schemes = scrape_scheme_list(LIST_URL)
    print(f"Found {len(schemes)} schemes\n")
    for i, s in enumerate(schemes[:10], 1):
        print(f"{i:2}. {s['name']}\n    {s['url']}")

    with open("scheme_links.json", "w", encoding="utf-8") as f:
        json.dump(schemes, f, indent=2, ensure_ascii=False)
    print("\nSaved to scheme_links.json")