"""Descarga de Yahoo Finance los precios de simbolos.txt y los guarda en precios.json.
Lo ejecuta GitHub Actions (.github/workflows/precios.yml). Solo biblioteca estándar."""
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (precios-cartera)"}


def price(sym):
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           + urllib.parse.quote(sym) + "?range=1d&interval=5m")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
        meta = json.load(r)["chart"]["result"][0]["meta"]
    return meta.get("regularMarketPrice"), meta.get("regularMarketTime"), meta.get("chartPreviousClose")


def main():
    syms = [l.strip() for l in open(os.path.join(ROOT, "simbolos.txt"), encoding="utf-8")
            if l.strip() and not l.startswith("#")]
    path = os.path.join(ROOT, "precios.json")
    try:
        old = json.load(open(path, encoding="utf-8"))
    except Exception:
        old = {"p": {}, "tm": {}, "pc": {}}
    out = {"p": dict(old.get("p", {})), "tm": dict(old.get("tm", {})), "pc": dict(old.get("pc", {}))}
    for s in syms:
        for intento in range(3):
            try:
                p, tm, pc = price(s)
                if pc:
                    out["pc"][s] = pc
                if p:
                    out["p"][s] = p
                    out["tm"][s] = tm
                break
            except Exception as e:
                print(f"aviso {s}: {e}")
                time.sleep(3)
    if out["p"] == old.get("p") and out["tm"] == old.get("tm") and out["pc"] == old.get("pc"):
        print("sin cambios")
        return
    out["t"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1)
    print("actualizado", out["p"])


if __name__ == "__main__":
    main()
