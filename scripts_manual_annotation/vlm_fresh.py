#!/usr/bin/env python3
"""Robust fresh VLM annotation of every ROI crop.

Calls z-ai vision once per image (no red line drawn), parses the JSON reply
from stdout, retries on 429 with cooldown. The prompt is shortened to reduce
degenerate repeats, and the output is logged per image so a crashed run can be
resumed.

Output: /tmp/annot/fresh/<category>__<stem>.json and merged /tmp/annot/vlm_fresh.json
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

OUT = Path("/tmp/annot")
FRESH = Path("/tmp/annot/fresh")
FRESH.mkdir(parents=True, exist_ok=True)

CATS = [("Low", "Low/3cm"), ("Medium", "Medium/7cm"), ("High", "High/17cm")]

PROMPT = (
    "A tall photo crop, exactly 500 px wide and 1840 px tall, of a transparent bottle with some "
    "water inside. The waterline is a curved oval: upper/back edge and lower/front edge. "
    "QUESTION: in which pixel row (counted from the TOP: top=0, bottom=1839) is the LOWEST point of "
    "the lower/front edge of that waterline oval? Look at the actual curve. Ignore the other edge of "
    "the oval, the container bottom, droplets and reflections. "
    'Reply with JSON only: {"y": <int>, "confidence": "high|medium|low", "comment": "<short>"}'
)


def ask(prompt: str, image: str, tries: int = 4) -> dict:
    for attempt in range(tries):
        r = subprocess.run(
            ["z-ai", "vision", "-p", prompt, "-i", image],
            capture_output=True, text=True, timeout=240,
        )
        raw = r.stdout
        if "429" in raw or "Too many requests" in raw:
            wait = 30 * (attempt + 1)
            print(f"  [429] cooldown {wait}s", flush=True)
            time.sleep(wait)
            continue
        m = re.search(r'"content":\s*"((?:[^"\\]|\\.)*)"', raw, re.S)
        if not m:
            m2 = re.search(r"\{.*\}", raw, re.S)  # maybe content is raw json
            if m2:
                cand = m2.group(0)
            else:
                print(f"  [unparsed]", flush=True)
                time.sleep(5)
                continue
        else:
            cand = m.group(1).encode().decode("unicode_escape")
        cand = cand.strip().removeprefix("```json").removesuffix("```").strip()
        try:
            return json.loads(cand)
        except Exception:
            print(f"  [bad json: {cand[:120]}]", flush=True)
            time.sleep(5)
    return {"error": "failed after retries"}


def main() -> None:
    results = {}
    for cat, _sub in CATS:
        for p in sorted((OUT / cat).glob("*.png")):
            if p.stem.endswith("_full") or p.stem.endswith("_marked") or p.stem.endswith("_v2"):
                continue
            key = f"{cat}__{p.stem}"
            cache = FRESH / f"{key}.json"
            if cache.exists():
                try:
                    results[key] = json.loads(cache.read_text())
                    print(f"{key}: (cached) {results[key].get('y')}", flush=True)
                    continue
                except Exception:
                    pass
            ans = ask(PROMPT, str(p))
            results[key] = ans
            cache.write_text(json.dumps(ans))
            print(f"{key}: {ans}", flush=True)
    json.dump(results, open(OUT / "vlm_fresh.json", "w"), indent=1)
    print(f"total: {len(results)}")


if __name__ == "__main__":
    main()
