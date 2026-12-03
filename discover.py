"""One-off: why did the Nueplex check fire? Inspect the showtime dropdown and Doomsday's showtimes."""
import re
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
s = requests.Session(); s.headers.update(UA)
r = s.get("https://www.nueplex.com/", timeout=30)
h = r.text
print("HOME", r.status_code, len(h))
m = re.search(r"<select[^>]*id=[\"']dateShowMovie[\"'][^>]*>([\s\S]*?)</select>", h, re.I)
opts = re.findall(r"<option[^>]*value=[\"']?([^\"'>]*)[\"']?[^>]*>([\s\S]*?)</option>", m.group(1), re.I) if m else []
print("DROPDOWN:", [(v, re.sub(r'\s+', ' ', t).strip()) for v, t in opts])
for sel in re.findall(r"<select[^>]*>[\s\S]*?</select>", h, re.I):
    print("SELECT:", re.sub(r"\s+", " ", sel)[:700])
for mm in list(re.finditer("doomsday", h, re.I))[:12]:
    print("DOOMSDAY CTX:", re.sub(r"\s+", " ", h[max(0, mm.start()-300):mm.end()+300]))
g = re.search(r"function\s+generateQueryStr[\s\S]{0,2500}?\n\s*\}", h)
print("generateQueryStr:", g.group(0) if g else "not found")
for blk in re.findall(r"<script(?![^>]*src)[^>]*>([\s\S]*?)</script>", h, re.I):
    if "showtime" in blk.lower():
        print("SHOWTIME SCRIPT:", re.sub(r"[ \t]+", " ", blk)[:4000])
dd = [(v, t) for v, t in opts if "doomsday" in t.lower()]
print("DD OPTIONS:", dd)
links = sorted(set(re.findall(r"href=[\"']([^\"']*(?:oomsday|vengers)[^\"']*)", h, re.I)))
print("DD LINKS:", links)
for l in links[:3]:
    u = l if l.startswith("http") else "https://www.nueplex.com/" + l.lstrip("/")
    rr = s.get(u, timeout=30)
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", rr.text)
    t = re.sub(r"<[^>]+>", " ", t); t = re.sub(r"\s+", " ", t)
    i = t.lower().find("doomsday")
    print(f"MOVIE PAGE {u} -> {rr.status_code}: ...{t[max(0,i-200):i+1500]}")
    for k in ("showtime", "book", "ticket", "coming soon", "release"):
        j = t.lower().find(k); print(f"  [{k}]", t[max(0,j-150):j+300] if j >= 0 else "-")
