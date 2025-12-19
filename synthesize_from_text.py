import sys
import json
import re
import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:3b"

CITE_RE = re.compile(r"\(SOURCE L\d+-L\d+\)$")
BULLET_RE = re.compile(r"^(\-|\*|•)\s+")

def call_ollama(prompt: str) -> str:
    payload = {"model": MODEL, "prompt": prompt, "stream": False}
    r = requests.post(OLLAMA_URL, headers={"Content-Type": "application/json"}, data=json.dumps(payload), timeout=180)
    r.raise_for_status()
    return r.json()["response"]

def validate(out: str) -> bool:
    bullets = [ln.strip() for ln in out.splitlines() if ln.strip()]
    if not (4 <= len(bullets) <= 8):
        return False
    for b in bullets:
        if not (BULLET_RE.search(b) and CITE_RE.search(b)):
            return False
    return True

def main():
    if len(sys.argv) != 2:
        print("Usage: python synthesize_from_text.py <textfile>")
        sys.exit(2)

    textfile = sys.argv[1]
    text = open(textfile, "r", encoding="utf-8").read()
    lines = text.splitlines()
    numbered = "\n".join([f"{i+1}: {ln}" for i, ln in enumerate(lines)])

    base_prompt = f"""
You are a STRICT citation machine.

You MUST output 4 to 8 bullet points.
Each bullet MUST:
- start with "-", "*", or "•"
- end with a citation that EXACTLY matches this template (copy it exactly):
  (SOURCE L12-L19)
- Replace 12 and 19 with the correct line numbers.
- The letter "L" must appear before both numbers.
- Use a range ALWAYS (two numbers). Never a single number.
- Use ONLY the SOURCE text. No outside knowledge.

No introduction. Bullets only.

SOURCE (line-numbered):
{numbered}
"""

    out = call_ollama(base_prompt).strip()
    if validate(out):
        print(out)
        return

    # One more try with an even stricter "only output bullets that pass a regex" hint
    repair_prompt = base_prompt + """
Your output MUST match this regex for every bullet's citation:
(SOURCE L[0-9]+-L[0-9]+)

Rewrite your bullets to comply exactly.
"""
    out2 = call_ollama(repair_prompt).strip()
    if validate(out2):
        print(out2)
        return

    print("MODEL_OUTPUT_INVALID")
    print(out2)
    sys.exit(1)

if __name__ == "__main__":
    main()
