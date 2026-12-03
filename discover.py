"""One-off: Nueplex per-branch dropdowns/dates and showtime.html for Doomsday (1117) vs a showing film."""
import re
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
AJ = {"X-Requested-With": "XMLHttpRequest", "Referer": "https://www.nueplex.com/",
      "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"}


def text(h):
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", h)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def select(h, sid):
    m = re.search(rf"<select[^>]*id=[\"']{sid}[\"'][^>]*>([\s\S]*?)</select>", h, re.I)
    return re.findall(r"<option[^>]*?(?:value=[\"']?([^\"'>]*)[\"']?)?[^>]*>([^<]*)</option>", m.group(1)) if m else None


for branch in (1, 2):
    s = requests.Session(); s.headers.update(UA)
    s.get("https://www.nueplex.com/", timeout=30)
    rb = s.post("https://www.nueplex.com/branch", data={"branch": branch}, headers=AJ, timeout=30)
    home = s.get("https://www.nueplex.com/", timeout=30).text
    movies = select(home, "dateShowMovie") or []
    dates = select(home, "dateShowTime") or []
    cinemas = select(home, "dateShowCinema") or []
    print(f"\n######## BRANCH {branch}: /branch -> {rb.status_code} '{rb.text[:80]}'")
    print("MOVIES:", [(v, t.strip()) for v, t in movies])
    print("DATES:", dates[:20])
    print("CINEMAS:", cinemas[:20])
    first_date = next((v or t for v, t in dates if (v or t) and "select" not in (v or t).lower()), "Select Date")
    tests = [("All", first_date), ("1117", first_date)]
    tests += [("1117", v or t) for v, t in dates[1:8]]
    showing = next((v for v, t in movies if v not in ("All", "1117")), None)
    if showing:
        tests.append((showing, first_date))
    for movie, d in tests:
        qs = f"showDateTime={d}&showMovie={movie}&showCinema=All"
        r = s.post("https://www.nueplex.com/showtime.html", data=qs, headers=AJ, timeout=30)
        h = r.text
        print(f"  -- POST movie={movie} date={d!r} -> {r.status_code} len={len(h)} doomsday={'doomsday' in h.lower()} nodata={'no data found' in h.lower()}")
        print("     TEXT:", text(h)[:700])
        links = sorted(set(re.findall(r"(?:href|onclick)=[\"']([^\"']+)", h)))
        print("     LINKS:", links[:10])
        i = h.lower().find("doomsday")
        if i >= 0:
            print("     DD RAW:", re.sub(r"\s+", " ", h[max(0, i-500):i+1200]))
