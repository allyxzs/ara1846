"""ARA 1846 Tram and Light Rail Guide — domain core (stdlib only)."""
import html

CHART_TITLE = "Tram line guide score"


def _time(s, who):
    try:
        h, m = s.split(":")
        h, m = int(h), int(m)
    except Exception:
        raise ValueError(f"{who}: time {s!r} must be HH:MM")
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"{who}: time {s!r} must be HH:MM")
    return h + m / 60


def analyze(data):
    lines = data.get("lines") if isinstance(data, dict) else None
    if not lines:
        raise ValueError("at least one line is required in {lines:[...]}")
    items = []
    for ln in lines:
        name = str(ln.get("name") or "").strip()
        if not name:
            raise ValueError("line name is required")
        try:
            stops = int(ln["stops"]); headway = float(ln["headwayMin"])
            ride = float(ln["rideMin"]); fare = float(ln["fare"])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"{name}: stops/headwayMin/rideMin/fare must be numbers")
        if stops < 1 or headway <= 0 or ride <= 0 or fare < 0:
            raise ValueError(f"{name}: stops>=1, headwayMin/rideMin>0, fare>=0")
        heritage = bool(ln.get("heritage"))
        first = _time(str(ln.get("first", "05:30")), name)
        last = _time(str(ln.get("last", "23:45")), name)
        span = last - first
        if span <= 0:
            span += 24
        wait = headway / 2  # average wait for a random arrival
        total = wait + ride
        per_hour = 60 / headway
        score = 104 - total * 0.75 - headway * 1.1 + (8 if heritage else 0) + min(span, 20) * 0.35 - min(fare * 2, 8)
        notes = []
        if heritage:
            notes.append("heritage line: ride it for the street, not only the destination")
        if headway > 15:
            notes.append("headway over 15 min — check the timetable instead of just showing up")
        if last < 23:
            notes.append("last departure before 23:00 — plan the way back")
        if stops >= 25:
            notes.append("long stopping line: a parallel metro may halve the time")
        items.append({
            "name": name,
            "tag": "heritage" if heritage else "light rail",
            "score": round(max(0.0, min(100.0, score)), 1),
            "main": f"{total:.0f} min door-to-door · wait {wait:.0f} min · €{fare:.2f}",
            "detail": (f"{ln.get('from','')} → {ln.get('to','')} · {stops} stops · every {headway:.0f} min "
                       f"({per_hour:.1f}/h) · ride {ride:.0f} min · {ln.get('first','05:30')}–{ln.get('last','23:45')} ({span:.1f} h span)"),
            "notes": notes,
        })
    items.sort(key=lambda i: -i["score"])
    return {"agent": "ara1846", "items": items, "best": items[0]["name"],
            "summary": f"{len(items)} tram lines guided · ride first: {items[0]['name']}"}


DEMO = {"lines": [
    {"name": "Line 28 Hill Climb", "from": "Baixa Velha", "to": "Mirante Alto", "stops": 24, "headwayMin": 12, "rideMin": 38, "fare": 3.00, "heritage": True, "first": "06:00", "last": "22:30"},
    {"name": "Riverside Light Rail", "from": "Porto Alto", "to": "Parque Sul", "stops": 14, "headwayMin": 6, "rideMin": 24, "fare": 1.80, "heritage": False, "first": "05:30", "last": "00:15"},
    {"name": "University Tram", "from": "Centro", "to": "Campus Norte", "stops": 11, "headwayMin": 8, "rideMin": 19, "fare": 1.50, "heritage": False, "first": "05:45", "last": "23:45"},
    {"name": "Old Town Heritage Loop", "from": "Praça Sé", "to": "Castelo", "stops": 18, "headwayMin": 18, "rideMin": 31, "fare": 3.50, "heritage": True, "first": "07:00", "last": "21:00"},
    {"name": "Airport Connector", "from": "Centro", "to": "Aeroporto", "stops": 9, "headwayMin": 10, "rideMin": 27, "fare": 2.20, "heritage": False, "first": "05:00", "last": "23:55"},
]}


def demo_report():
    return analyze(DEMO)


def chart_svg(report=None):
    r = report or demo_report()
    h = 90 + len(r["items"]) * 44
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h}" width="760" height="{h}">',
           f'<rect width="760" height="{h}" fill="#0b1220"/>',
           f'<text x="36" y="44" font-family="sans-serif" font-size="24" font-weight="bold" fill="#e8eef8">{CHART_TITLE}</text>']
    for i, it in enumerate(r["items"]):
        y = 70 + i * 44
        out.append(f'<text x="36" y="{y+17}" font-family="sans-serif" font-size="15" fill="#c7d3e6">{html.escape(it["name"])}</text>')
        out.append(f'<rect x="270" y="{y}" width="420" height="20" rx="10" fill="#1e293b"/>')
        out.append(f'<rect x="270" y="{y}" width="{int(it["score"]*4.2)}" height="20" rx="10" fill="#fb923c"/>')
        out.append(f'<text x="700" y="{y+17}" font-family="sans-serif" font-size="15" fill="#fb923c">{it["score"]:.1f}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
