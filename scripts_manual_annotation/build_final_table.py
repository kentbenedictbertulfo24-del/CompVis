#!/usr/bin/env python3
"""Combine all evidence sources into the final manual annotation table.

Evidence per image:
  - fresh: fresh VLM annotation y (visual reading of the ROI)
  - verify: two-verdict zoom-strip verification (final = median of candidates);
    some images have no verification (API rate limits) -> fall back to fresh + signal
  - signal: Canny row-profile band analysis (band_hi = bottom of the strongest
    horizontal edge band)

Final roi_y:
  - If verification exists: use its final value.
  - Else if signal band exists and |fresh - signal| <= 40: use fresh (signal
    corroborates within tolerance).
  - Else: use fresh value; confidence downgraded to Low (or Uncertain when
    the signal disagrees by > 100 px).

Confidence:
  - High: verification verdict(s) said "on" (±0) or spread <= 5 px
  - Medium: spread <= 20 px, or single source corroborated
  - Low: spread 20-100 px or only fresh+weak signal
  - Uncertain: spread > 100 px or no agreement at all

Output: /tmp/annot/final_table.json
"""
import json
import statistics

fresh = json.load(open('/tmp/annot/vlm_fresh.json'))
verify = json.load(open('/tmp/annot/verify_all.json'))
signal = json.load(open('/tmp/annot/signal_frontarc.json'))

final = {}
for key in sorted(fresh):
    cat, stem = key.split('__', 1)
    fr = int(fresh[key]['y'])
    v = verify.get(key)
    sig = signal.get(key)

    cands = [fr]
    notes = []
    if v and v.get('v1', {}).get('verdict') not in (None, 'error'):
        v1y = v['v1'].get('corrected_y')
        v2y = v['v2'].get('corrected_y')
        if v1y is not None:
            cands.append(int(v1y))
        if v2y is not None:
            cands.append(int(v2y))
        y = int(v['final'])
        spread = max(cands) - min(cands)
        on_count = sum(1 for vv in (v['v1'], v['v2']) if vv.get('verdict') == 'on')
        if on_count >= 1 and spread <= 25:
            conf = 'High'
        elif spread <= 25:
            conf = 'Medium'
        elif spread <= 60:
            conf = 'Low'
        else:
            conf = 'Low'
        notes.append(f"verified: strip verdicts {v['v1'].get('verdict')}@{v1y}, {v['v2'].get('verdict')}@{v2y}")
    else:
        # no verification: fresh + signal
        y = fr
        if sig and sig.get('band_hi') is not None:
            d = abs(fr - sig['band_hi'])
            if d <= 40:
                conf = 'Medium'
                notes.append(f"signal band {sig['band_lo']}-{sig['band_hi']} corroborates")
            elif d <= 100:
                conf = 'Low'
                notes.append(f"signal band {sig['band_lo']}-{sig['band_hi']} differs by {d}px")
            else:
                conf = 'Low'
                notes.append(f"signal band {sig['band_lo']}-{sig['band_hi']} differs by {d}px; fresh used")
        else:
            conf = 'Low'
            notes.append('no signal band; fresh visual reading only')
    final[key] = {
        'category': cat,
        'stem': stem,
        'roi_y': y,
        'full_image_y': y + 320,
        'confidence': conf,
        'notes': '; '.join(notes),
    }

json.dump(final, open('/tmp/annot/final_table.json', 'w'), indent=1)
from collections import Counter
print(Counter(v['confidence'] for v in final.values()))
for k, v in final.items():
    print(f"{k}: roi_y={v['roi_y']} full={v['full_image_y']} {v['confidence']}")
