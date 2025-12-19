import sys
import requests

API = "https://en.wikipedia.org/w/api.php"

HEADERS = {
    "User-Agent": "local-research-bot/0.1 (macOS; +contact: local)"
}

def search(query: str):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
    }
    r = requests.get(API, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.json()["query"]["search"]

def main():
    if len(sys.argv) < 2:
        print("Usage: python wiki_search.py <query>")
        sys.exit(2)

    query = " ".join(sys.argv[1:])
    results = search(query)

    for i, r in enumerate(results[:5], 1):
        print(f"{i}. {r['title']}")
        print(f"   https://en.wikipedia.org/wiki/{r['title'].replace(' ', '_')}")
        print()

if __name__ == "__main__":
    main()
