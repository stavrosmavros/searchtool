import sys
import requests
from bs4 import BeautifulSoup

def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")

    # Remove non-content elements
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n".join(lines)

def main():
    if len(sys.argv) != 2:
        print("Usage: python fetch_and_extract.py <url>")
        sys.exit(2)

    url = sys.argv[1]
    r = requests.get(
        url,
        timeout=20,
        headers={"User-Agent": "local-research-bot/0.1 (+macOS)"},
    )
    r.raise_for_status()

    text = extract_text(r.text)
    print(text[:4000])  # show first 4000 chars for now

if __name__ == "__main__":
    main()
