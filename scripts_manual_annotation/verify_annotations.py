#!/usr/bin/env python3
"""Batch verification of every annotation with two independent zoom-strip verdicts.

For each image:
  1. Take the fresh VLM y.
  2. Draw a zoom strip around it, ask verdict 1.
  3. Draw a strip around the corrected y from verdict 1, ask verdict 2.
  4. Final roi_y = median(fresh_y, v1_corrected, v2_corrected).
Rate limit: sleeps between calls; retries on 429.
Results: /tmp/annot/verify/<key>.json, merged /tmp/annot/verify_all.json
"""
import json
import re
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

OUT = Path("/tmp/annot")
VER = Path("/tmp/annot/verify")
VER.mkdir(parents=True, exist_ok=True)
FRESH = json.load(open(OUT / "vlm_fresh.json"))

PROMPT_FULL = (
    "A zoomed strip (280 rows tall) from a photo of a transparent bottle containing water "
    "({level}). A red horizontal line marks a candidate waterline position at row {y} "
    "(yellow labels on the left show absolute row numbers). "
    "The waterline looks like an oval: an upper/back edge and a lower/front edge. "
    "{extra}"
    "QUESTION: is the red line ON the lowest point of the lower/front edge of the waterline "
    "oval, ABOVE it, or BELOW it? Give the corrected absolute row number for the lowest point "
    "of the front edge (use the yellow labels). "
    'Reply JSON only: {{"verdict": "on|above|below", "corrected_y": <int>}}'
)

LEVELS = {"Low": "only a little water at the bottom",
          "Medium": "about half full",
          "High": "nearly full"}
EXTRA = {"Low": "Ignore the bottle's thick glass base below the waterline. ",
         "Medium": "",
         "High": "Ignore the bottle cap above. "}


def make_strip(cat, stem, y):
    roi = cv2.imread(str(OUT / cat / f"{stem}.png"))
    h = 280
    lo = max(0, y - 200)
    hi = min(roi.shape[0], lo + h)
    if hi - lo < h:
        lo = hi - h
    strip = roi[lo:hi].copy()
    big = cv2.resize(strip, (strip.shape[1] * 3, h), interpolation=cv2.INTER_NEAREST)
    for t in range(0, h, 20):
        cv2.line(big, (5, t), (13, t), (255, 255, 0), 1)
        cv2.putText(big, str(lo + t), (18, t + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 0), 1, cv2.LINE_AA)
    yy = y - lo
    cv2.line(big, (0, yy), (big.shape[1] - 1, yy), (0, 0, 255), 2)
    return big


def ask(prompt, image, tries=4):
    for a in range(tries):
        try:
            r = subprocess.run(["z-ai", "vision", "-p", prompt, "-i", image],
                               capture_output=True, text=True, timeout=240)
        except subprocess.TimeoutExpired:
            print("    [timeout] retry", flush=True)
            time.sleep(10)
            continue
        raw = r.stdout
        if "429" in raw or "Too many requests" in raw:
            w = 30 * (a + 1)
            print(f"    [429] sleep {w}", flush=True)
            time.sleep(w)
            continue
        m = re.search(r'"content":\s*"((?:[^"\\]|\\.)*)"', raw, re.S)
        if not m:
            time.sleep(4)
            continue
        try:
            return json.loads(m.group(1).encode().decode("unicode_escape"))
        except Exception:
            time.sleep(4)
    return {"verdict": "error", "corrected_y": None}


def main() -> None:
    results = {}
    keys = sorted(FRESH.keys())
    for key in keys:
        cache = VER / f"{key}.json"
        if cache.exists():
            results[key] = json.loads(cache.read_text())
            continue
        cat, stem = key.split("__", 1)
        y0 = int(FRESH[key]["y"])
        tmp = VER / "tmp_strip.png"
        # verdict 1: iterate up to 3 corrections from y0
        cur = y0
        v1 = None
        for _ in range(3):
            cv2.imwrite(str(tmp), make_strip(cat, stem, cur))
            p = PROMPT_FULL.format(level=LEVELS[cat], y=cur, extra=EXTRA[cat])
            v1 = ask(p, str(tmp))
            if v1.get("verdict") == "on" or v1.get("corrected_y") is None:
                break
            cur = int(v1["corrected_y"])
        # verdict 2: independent, starting from the converged y
        cv2.imwrite(str(tmp), make_strip(cat, stem, cur))
        v2 = ask(PROMPT_FULL.format(level=LEVELS[cat], y=cur, extra=EXTRA[cat]), str(tmp))
        cands = [y0]
        if v1.get("corrected_y") is not None:
            cands.append(int(v1["corrected_y"]))
        if v2.get("corrected_y") is not None:
            cands.append(int(v2["corrected_y"]))
        final = int(np.median(cands))
        rec = {"y0": y0, "v1": v1, "v2": v2, "final": final}
        results[key] = rec
        cache.write_text(json.dumps(rec))
        print(f"{key}: y0={y0} v1={v1.get('corrected_y')}({v1.get('verdict')}) v2={v2.get('corrected_y')}({v2.get('verdict')}) final={final}", flush=True)
        time.sleep(2)
    json.dump(results, open(OUT / "verify_all.json", "w"), indent=1)
    print("done", len(results))


if __name__ == "__main__":
    main()
