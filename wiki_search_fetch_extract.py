import sys
import requests
from bs4 import BeautifulSoup

API = "https://en.wikipedia.org/w/api.php"

HEADERS = {
    "User-Agent": "local-research-bot/0.1 (macOS; +contact: local)"
}

def wiki_search(query: str):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
    }
    r = requests.get(API, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.json()["query"]["search"]

def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n".join(lines)

def main():
    if len(sys.argv) < 2:
        print("Usage: python wiki_search_fetch_extract.py <query>")
        sys.exit(2)

    query = " ".join(sys.argv[1:])
    results = wiki_search(query)
    if not results:
        print("No results.")
        sys.exit(0)

    top = results[0]["title"]
    url = f"https://en.wikipedia.org/wiki/{top.replace(' ', '_')}"
    print("TOP RESULT:", top)
    print("URL:", url)
    print("=" * 60)

    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()

    text = extract_text(r.text)
    print(text[:4000])

if __name__ == "__main__":
    main()
