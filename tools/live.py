#!/usr/bin/env python3
"""Refresh the live strip in the weather section.

Pulls two real sources and writes the numbers straight into index.html
(and the assets/ mirror):

  * Meteo-France forecast for La Tania, through api.open-meteo.com
  * how many lifts and slopes are open right now, from the official
    Les 3 Vallees live page

Run it, then publish. Nothing here is estimated; if a source does not
answer, the strip says so instead of showing an old number.
"""
import io, json, os, re, sys, urllib.request
from datetime import datetime

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LAT, LON = 45.428, 6.598           # La Tania
UA = {"User-Agent": "courchevel-2027/1.0"}

# WMO weather code -> one of the icons the site already has
WMO = [
    ({0}, "sun"), ({1, 2}, "part"), ({3, 45, 48}, "cloud"),
    ({71, 73, 85}, "snow"), ({75, 86}, "heavy"),
    ({51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82}, "rain"),
    ({95, 96, 99}, "heavy"),
]


def get(url, timeout=30):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def weather():
    u = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
         "&daily=weather_code,temperature_2m_max,temperature_2m_min,snowfall_sum"
         "&timezone=Europe%%2FParis&forecast_days=3&models=meteofrance_seamless") % (LAT, LON)
    j = json.loads(get(u))
    d = j["daily"]
    code = d["weather_code"][0]
    icon = "cloud"
    for codes, name in WMO:
        if code in codes:
            icon = name
            break
    return {"icon": icon, "code": code,
            "hi": d["temperature_2m_max"][0], "lo": d["temperature_2m_min"][0],
            "snow": d["snowfall_sum"][0], "elev": j.get("elevation")}


def mountain():
    h = get("https://www.les3vallees.com/en/live/lifts-and-trails-opening", 60).decode("utf-8", "replace")
    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))
    out = {}
    m = re.search(r"Lifts\s+(\d{1,3})\s*/\s*(\d{1,3})", flat)
    s = re.search(r"(?:Alpine ski slopes|Slopes)\s+(\d{1,3})\s*/\s*(\d{1,3})", flat)
    # the page also carries two big counters with no word beside them
    pairs = re.findall(r"(\d{1,3})\s*/\s*(\d{2,3})", flat)
    big = sorted(((int(a), int(b)) for a, b in pairs), key=lambda p: -p[1])[:2]
    if m:
        out["lifts"] = [int(m.group(1)), int(m.group(2))]
    if s:
        out["slopes"] = [int(s.group(1)), int(s.group(2))]
    if len(big) == 2 and "slopes" not in out:
        out["slopes"] = list(big[0])
        out["lifts"] = list(big[1])
    return out


def write(live):
    txt = json.dumps(live, ensure_ascii=False)
    for rel in ("index.html", "assets/index.html"):
        p = os.path.join(ROOT, rel)
        s = io.open(p, encoding="utf-8").read()
        new = "  var LIVE = " + txt + ";"
        s2, n = re.subn(r"  var LIVE = \{.*?\};", new.replace("\\", "\\\\"), s, count=1, flags=re.S)
        assert n == 1, "LIVE block not found in " + rel
        io.open(p, "w", encoding="utf-8").write(s2)
        print("wrote", rel)


def main():
    live = {"at": datetime.now().strftime("%d.%m"), "src": "Météo-France · Les 3 Vallées"}
    try:
        live["wx"] = weather()
    except Exception as e:
        print("weather failed:", e, file=sys.stderr)
    try:
        live.update(mountain())
    except Exception as e:
        print("mountain failed:", e, file=sys.stderr)
    print(json.dumps(live, ensure_ascii=False, indent=1))
    if len(sys.argv) > 1 and sys.argv[1] == "--write":
        write(live)


main()
