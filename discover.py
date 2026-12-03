"""One-off: Nueplex showtime.html responses for Doomsday (1117) vs a showing film."""
import re
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
s = requests.Session(); s.headers.update(UA)
s.get("https://www.nueplex.com/", timeout=30)
AJ = {"X-Requested-With": "XMLHttpRequest", "Referer": "https://www.nueplex.com/",
      "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"}


def post(qs):
    r = s.post("https://www.nueplex.com/showtime.html", data=qs, headers=AJ, timeout=30)
    return r.status_code, r.text


def text(h):
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", h)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t).strip()


for label, qs in [("ALL movies, default date", "showDateTime=Select Date&showMovie=All&showCinema=All"),
                  ("DOOMSDAY 1117, default date", "showDateTime=Select Date&showMovie=1117&showCinema=All"),
                  ("HUNGER GAMES 1229, default date", "showDateTime=Select Date&showMovie=1229&showCinema=All")]:
    code, h = post(qs)
    print(f"\n######## {label} -> {code} len={len(h)} doomsday={'doomsday' in h.lower()}")
    print("TEXT:", text(h)[:1800])
    print("RAW START:", re.sub(r"\s+", " ", h)[:1500])
    opts = re.findall(r"<option[^>]*value=[\"']?([^\"'>]*)[\"']?[^>]*>([^<]*)</option>", h)
    print("OPTIONS:", opts[:30])
    print("LINKS:", sorted(set(re.findall(r"href=[\"']([^\"']+)", h)))[:25])
    print("ONCLICK:", sorted(set(re.findall(r"onclick=[\"']([^\"']+)", h)))[:15])
    i = h.lower().find("doomsday")
    if i >= 0:
        print("DD RAW CTX:", re.sub(r"\s+", " ", h[max(0, i-800):i+1500]))
