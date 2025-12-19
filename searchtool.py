import sys
import json
import re
import requests

WIKI_API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "local-research-bot/0.1 (macOS; +contact: local)"}

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:3b"

def normalize_query(q: str) -> str:
    q = q.strip()
    q = re.sub(r"[?!.]+$", "", q).strip()
    patterns = [
        r"^what can you tell me about\s+",
        r"^tell me about\s+",
        r"^what is\s+",
        r"^who is\s+",
        r"^explain\s+",
    ]
    for pat in patterns:
        q2 = re.sub(pat, "", q, flags=re.IGNORECASE).strip()
        if q2 != q and q2:
            q = q2
            break
    return q

def wiki_search(query: str):
    params = {"action": "query", "list": "search", "srsearch": query, "format": "json"}
    r = requests.get(WIKI_API, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.json()["query"]["search"]

def wiki_intro_extract(title: str) -> str:
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "exintro": 1,
        "titles": title,
        "format": "json",
    }
    r = requests.get(WIKI_API, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    pages = r.json()["query"]["pages"]
    page = next(iter(pages.values()))
    return (page.get("extract") or "").strip()

def ollama_generate(prompt: str) -> str:
    payload = {"model": MODEL, "prompt": prompt, "stream": False}
    r = requests.post(
        OLLAMA_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=180,
    )
    r.raise_for_status()
    return r.json()["response"]

def _normalize_range(s: str):
    """
    Accept these:
      '3-7'
      '3' or '3:'  -> '3-3'
      '3:7'        -> '3-7'
      '3:7-'       -> '3-7'
      '3:8-' (model glitch) -> '3-3' (fallback)
    Return (a,b) or None.
    """
    s = s.strip()

    # Common model artifact: includes ":" copied from "1: line"
    s = s.replace(":", "-")

    # Strip trailing punctuation like '-' or '.'
    s = re.sub(r"[-.\s]+$", "", s)

    # Now accept either "a-b" or "a"
    m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", s)
    if m:
        return m.group(1), m.group(2)

    m2 = re.fullmatch(r"(\d+)", s)
    if m2:
        a = m2.group(1)
        return a, a

    return None

def parse_claims(raw: str):
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    out = []
    for ln in lines:
        if "|" not in ln:
            continue
        claim, rng = [p.strip() for p in ln.split("|", 1)]
        # remove any leading bullet markers the model may include
        claim = re.sub(r"^[\-•\*\s]+", "", claim).strip()
        if len(claim.split()) < 6:
            continue

        ab = _normalize_range(rng)
        if not ab:
            continue
        a, b = ab
        out.append((claim, a, b))
    return out

def main():
    raw_query = " ".join(sys.argv[1:])
    topic = normalize_query(raw_query)

    results = wiki_search(topic)
    if not results:
        print("No results.")
        return

    title = results[0]["title"]
    url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"

    text = wiki_intro_extract(title)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    numbered = "\n".join(f"{i+1}: {ln}" for i, ln in enumerate(lines))

    prompt = f"""
Return 10 lines.

FORMAT:
- <claim sentence> | <start>-<end>

Use ONLY the SOURCE.
Do NOT add explanations.

SOURCE:
{numbered}
"""

    raw = ollama_generate(prompt)
    claims = parse_claims(raw)

    print(f"RAW QUERY: {raw_query}")
    print(f"TOPIC QUERY: {topic}")
    print(f"TOP SOURCE: {title}")
    print(f"URL: {url}")
    print("-" * 60)

    if not claims:
        print("RAW_MODEL_OUTPUT_START")
        print(raw)
        print("RAW_MODEL_OUTPUT_END")
        return

    for c, a, b in claims[:10]:
        print(f"- {c} (SOURCE L{a}-L{b})")

if __name__ == "__main__":
    main()
