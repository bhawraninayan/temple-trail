"""Niche research with yt-dlp (open source): top temple Shorts on YouTube by views.
Usage: python3 yt_research.py  -> prints top titles, views, durations. No login needed."""
import json, subprocess, statistics
QUERIES = ["temple facts shorts", "mandir rahasya shorts", "indian temple mystery shorts",
           "ancient temple india shorts hindi", "मंदिर रहस्य shorts", "temple architecture india shorts"]
seen = {}
for q in QUERIES:
    out = subprocess.run(["yt-dlp", "--flat-playlist", "-j", f"ytsearch25:{q}"], capture_output=True, text=True, timeout=120).stdout
    for l in out.splitlines():
        d = json.loads(l)
        if d.get("view_count") and (d.get("duration") or 999) <= 90: seen[d["id"]] = d
L = sorted(seen.values(), key=lambda d: -d["view_count"])
for d in L[:30]: print(d["view_count"], d.get("duration"), d.get("channel"), "|", d["title"][:90])
print("median duration", statistics.median([d["duration"] for d in L if d.get("duration")]))
