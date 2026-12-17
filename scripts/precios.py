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


def extended(res):
    """Último precio fuera de horario (pre o post mercado) y horario de la sesión normal."""
    try:
        reg = res["meta"]["currentTradingPeriod"]["regular"]
        rg = [reg["start"], reg["end"]]
    except Exception:
        return None, None
    try:
        ts = res.get("timestamp") or []
        cl = res["indicators"]["quote"][0]["close"]
        for t, c in reversed(list(zip(ts, cl))):
            if c:
                if t >= rg[1]:
                    return {"p": round(c, 4), "t": t, "s": "post"}, rg
                if t < rg[0]:
                    return {"p": round(c, 4), "t": t, "s": "pre"}, rg
                return None, rg
    except Exception:
        pass
    return None, rg


def price(sym):
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           + urllib.parse.quote(sym) + "?range=1d&interval=5m&includePrePost=true")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
        res = json.load(r)["chart"]["result"][0]
    meta = res["meta"]
    x, rg = extended(res)
    return meta.get("regularMarketPrice"), meta.get("regularMarketTime"), meta.get("chartPreviousClose"), x, rg


def main():
    syms = [l.strip() for l in open(os.path.join(ROOT, "simbolos.txt"), encoding="utf-8")
            if l.strip() and not l.startswith("#")]
    path = os.path.join(ROOT, "precios.json")
    try:
        old = json.load(open(path, encoding="utf-8"))
    except Exception:
        old = {"p": {}, "tm": {}, "pc": {}}
    keys = ("p", "tm", "pc", "x", "rg")
    out = {k: dict(old.get(k, {})) for k in keys}
    for s in syms:
        for intento in range(3):
            try:
                p, tm, pc, x, rg = price(s)
                if x:
                    out["x"][s] = x
                else:
                    out["x"].pop(s, None)
                if rg:
                    out["rg"][s] = rg
                if pc:
                    out["pc"][s] = pc
                if p:
                    out["p"][s] = p
                    out["tm"][s] = tm
                break
            except Exception as e:
                print(f"aviso {s}: {e}")
                time.sleep(3)
    if all(out[k] == old.get(k, {}) for k in keys):
        print("sin cambios")
        return
    out["t"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1)
    print("actualizado", out["p"])


if __name__ == "__main__":
    main()
