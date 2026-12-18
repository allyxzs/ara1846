"""CLI: demo | guide <file.json> | grafico [out.svg] | serve | --version [--lang en|pt|es] [--json]"""
import json
import sys
from .core import analyze, chart_svg, demo_report
from .web import serve

TITLES = {"en": "ARA 1846 — Tram and Light Rail Guide (demo, 2026-12-18)",
          "pt": "ARA 1846 — Guia de Bondes e VLT (demo, 2026-12-18)",
          "es": "ARA 1846 — Guía de Tranvías y Tren Ligero (demo, 2026-12-18)"}


def show(report, lang="en", as_json=False):
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    print(TITLES.get(lang, TITLES["en"]))
    for it in report["items"]:
        print(f"- {it['name']:<24} {it['score']:5.1f}  {it['main']:<34} {it['detail']}")
        for n in it["notes"]:
            print(f"    ! {n}")
    print(report["summary"])


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    lang = "en"
    if "--lang" in argv:
        i = argv.index("--lang")
        if i + 1 < len(argv) and argv[i + 1] in ("pt", "es"):
            lang = argv[i + 1]
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--") and a not in ("pt", "es", "en")]
    cmd = args[0] if args else "demo"
    try:
        if cmd in ("--version", "version"):
            print("ara1846 1.0.0"); return 0
        if cmd in ("help", "--help", "-h"):
            print("commands: demo [--json] | guide <file.json> [--json] | grafico [out.svg] | serve | --version  [--lang en|pt|es]"); return 0
        if cmd == "demo":
            show(demo_report(), lang, as_json); return 0
        if cmd in ("guide", "analyze"):
            if len(args) < 2:
                print("usage: ara1846 guide exemplo/lines.json", file=sys.stderr); return 2
            with open(args[1], encoding="utf-8") as f:
                show(analyze(json.load(f)), lang, as_json)
            return 0
        if cmd == "grafico":
            out = args[1] if len(args) > 1 else "assets/grafico.svg"
            with open(out, "w", encoding="utf-8") as f:
                f.write(chart_svg())
            print("wrote", out); return 0
        if cmd == "serve":
            serve(); return 0
        print("unknown command:", cmd, file=sys.stderr); return 2
    except Exception as exc:
        print("error:", exc, file=sys.stderr); return 1
