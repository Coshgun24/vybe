#!/usr/bin/env python3
"""VYBE: saytı data/*.csv fayllarından qurur. Əlavə kitabxana lazım deyil.

    python build.py            dist/ qovluğunu yaradır
    python build.py --serve    qurur və http://localhost:8000 ünvanında açır
"""
import csv, hashlib, json, os, re, shutil, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, SRC, DIST = ROOT / "data", ROOT / "src", ROOT / "dist"
SHOPS = ["Araz", "Bravo", "Bazarstore"]
LANGS = ["ru", "en"]          # əsas dil az; yeni dil: tercume.csv-yə sütun, bura və src/dil.js-ə kod əlavə et
KINDS = {"qida", "icki", "sud", "ingredient", "meiset"}
ALLERGENS = {"sud", "qluten", "yumurta", "findiq", "yerfistigi", "soya", "baliq", "kunjut"}


def rows(name):
    with open(DATA / name, encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f, delimiter=";"), 2):
            yield line, {k: (v or "").strip() for k, v in row.items() if k}


def number(value, where):
    if not value:
        return None
    try:
        n = float(value.replace(",", "."))
    except ValueError:
        raise SystemExit(f"XƏTA {where}: '{value}' rəqəm deyil")
    if n < 0:
        raise SystemExit(f"XƏTA {where}: mənfi rəqəm ola bilməz")
    return n


def split(value):
    return [x.strip() for x in value.split("|") if x.strip()]


def check_digit_ok(code):
    """EAN-8, UPC-A və EAN-13 yoxlama rəqəmi."""
    if not re.fullmatch(r"\d{8}|\d{12,13}", code):
        return False
    digits = [int(d) for d in code]
    total = sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(digits[:-1])))
    return (10 - total % 10) % 10 == digits[-1]


def load_products():
    out, ids, codes = [], set(), set()
    for line, r in rows("mehsullar.csv"):
        at = f"mehsullar.csv, sətir {line}"
        if not any(r.values()):
            continue
        if not r["id"] or not r["ad"]:
            raise SystemExit(f"XƏTA {at}: id və ad mütləqdir")
        if r["id"] in ids:
            raise SystemExit(f"XƏTA {at}: '{r['id']}' id-si təkrarlanır")
        if r["nov"] not in KINDS:
            raise SystemExit(f"XƏTA {at}: nov bunlardan biri olmalıdır: {', '.join(sorted(KINDS))}")
        code = r["barkod"]
        if code and (not check_digit_ok(code) or code in codes):
            raise SystemExit(f"XƏTA {at}: '{code}' barkodu səhvdir və ya təkrarlanır")
        bad = set(split(r["allergenler"])) - ALLERGENS
        if bad:
            raise SystemExit(f"XƏTA {at}: naməlum allergen: {', '.join(bad)}")
        ids.add(r["id"])
        codes.add(code)
        num = lambda key: number(r[key], f"{at}, {key}")
        out.append({
            "id": r["id"], "k": r["kateqoriya"], "n": r["ad"], "c": code,
            "t": r["nov"], "d": int(r["nov"] in ("icki", "sud")), "milk": int(r["nov"] == "sud"),
            "kc": num("kkal"), "sug": num("seker"), "sat": num("doymus_yag"), "salt": num("duz"), "prot": num("zulal"),
            "palm": {"var": True, "yox": False}.get(r["palma"].lower()),
            "nova": int(num("nova") or 0) or None, "add": split(r["qatqilar"]), "al": split(r["allergenler"]),
            "caf": int(bool(r["kofein"])), "est": int(bool(r["teqribi"])), "fr": int(bool(r["meyve"])),
            "risk": int(num("risk") or 0), "ing": r["terkib"], "src": r["menbe"], "warn": split(r["xeberdarliq"]),
            "pr": {s: p for s in SHOPS if (p := num(s)) is not None}, "dt": r["qiymet_tarixi"],
        })
    return out


def load_stores():
    out = []
    for i, r in rows("magazalar.csv"):
        at = f"magazalar.csv, sətir {i}"
        if not any(r.values()):
            continue
        if r["sebeke"] not in SHOPS:
            raise SystemExit(f"XƏTA {at}: '{r['sebeke']}' şəbəkəsi yoxdur ({', '.join(SHOPS)})")
        la, lo = number(r["lat"], at), number(r["lon"], at)
        if la is None or lo is None or not (38.3 < la < 42 and 44.7 < lo < 50.7):
            raise SystemExit(f"XƏTA {at}: koordinat Azərbaycandan kənardır")
        if r["saat"] and not re.fullmatch(r"24/7|\d\d:\d\d-\d\d:\d\d", r["saat"]):
            raise SystemExit(f"XƏTA {at}: saat 24/7 və ya 08:00-23:00 kimi yazılmalıdır")
        s = {"c": r["sebeke"], "n": r["filial"], "a": r["unvan"], "la": la, "lo": lo, "h": r["saat"]}
        if r["deqiqlik"] != "deqiq":
            s["x"] = 1                                  # yer ünvana görə təxminidir
        out.append(s)
    return out


def load_lang():
    """data/tercume.csv: az;ru;en. {n} kimi yerlər hər dildə eyni olmalıdır."""
    out = {l: {} for l in LANGS}
    for i, r in rows("tercume.csv"):
        if not r["az"]:
            continue
        for l in LANGS:
            if not r[l]:
                print(f"DİQQƏT tercume.csv, sətir {i}: {l} tərcüməsi yoxdur, Azərbaycanca qalacaq")
                continue
            if sorted(re.findall(r"\{\w\}", r["az"])) != sorted(re.findall(r"\{\w\}", r[l])):
                raise SystemExit(f"XƏTA tercume.csv, sətir {i} ({l}): {{n}} yerləri uyğun gəlmir")
            out[l][r["az"]] = r[l]
    return out


def risk_of(name, cat):
    """Skanla tapılan məişət məhsulu üçün ehtiyatlı risk dərəcəsi."""
    if re.search(r"ağardıcı|xlor|domestos|boru|tualet təmiz|persol|duz ruhu", name.replace("I", "ı").replace("İ", "i").lower()):
        return 3
    return 2 if cat == "Ev təmizliyi" else 1


def add_scanned(products):
    """data/qiymetler.json: skanerin tapdığı qiymətlər və yeni məhsullar."""
    f = DATA / "qiymetler.json"
    if not f.exists():
        return max((p["dt"] for p in products), default="")
    d = json.loads(f.read_text(encoding="utf-8"))
    old = (date.fromisoformat(d["vaxt"][:10]) - timedelta(days=30)).isoformat()
    for p in products:                                  # əl ilə yazılan qiymət 30 gündən sonra köhnəlir
        if p["dt"] and p["dt"] < old:
            p["pr"] = {}
    for pid, v in d["yeni"].items():
        p = {"id": pid, "k": v["k"], "n": v["n"], "c": v.get("c", "") if check_digit_ok(v.get("c", "")) else "", "t": v["t"],
             "d": int(v["t"] == "icki"), "palm": None, "pr": {}, "src": "yalnız mağaza siyahısı"}
        if v["t"] == "meiset":
            p["risk"] = risk_of(v["n"], v["k"])
        products.append(p)
    by = {p["id"]: p for p in products}
    for pid, shops in d["qiymet"].items():
        if p := by.get(pid):
            for s, x in shops.items():
                p["pr"][s] = x["p"]
                if x.get("o") and x["d"] >= (date.fromisoformat(d["vaxt"][:10]) - timedelta(days=14)).isoformat():
                    p.setdefault("ch", {})[s] = x["o"]
    return d["vaxt"]


def add_suggestions(products):
    """data/teklifler.csv: istifadəçilərin göndərdiyi və təsdiqlənmiş barkod və məhsullar. Səhv sətir keçilir, sayt dayanmır."""
    codes = {}
    if not (DATA / "teklifler.csv").exists():
        return codes
    ids = {p["id"] for p in products}
    known = {p["c"].lstrip("0") for p in products if p.get("c")}
    for line, r in rows("teklifler.csv"):
        code, skip = r["barkod"], lambda why: print(f"DİQQƏT teklifler.csv, sətir {line}: {why}, keçildi")
        if not any(r.values()):
            continue
        if not check_digit_ok(code):
            skip(f"'{code}' barkodu səhvdir")
        elif code.lstrip("0") in known:
            skip(f"{code} artıq bazadadır")
        elif r["nov"] == "barkod" and r["mehsul_id"] in ids:
            codes[code] = r["mehsul_id"]
            known.add(code.lstrip("0"))
        elif r["nov"] == "mehsul" and r["ad"] and r["terkib"]:
            try:
                num = lambda k: number(r[k], f"teklifler.csv, sətir {line}, {k}")
                p = {"id": "u" + code, "k": "Digər", "n": r["ad"], "c": code, "t": "icki" if r["tip"] == "icki" else "qida",
                     "d": int(r["tip"] == "icki"), "sug": num("seker"), "sat": num("doymus_yag"), "salt": num("duz"),
                     "ing": r["terkib"], "src": "VYBE istifadəçisi, etiketdən yazılıb", "palm": None, "pr": {}, "an": 1}
            except SystemExit as e:
                skip(str(e))
                continue
            if p["sug"] is None:
                p["unk"] = 1
            products.append(p)
            known.add(code.lstrip("0"))
        else:
            skip("məlumat çatmır")
    return codes


def data_url():
    """GitHub-a bağlı Netlify yayımında təzə qiymətlərin ünvanı (açıq repo üçün)."""
    m = re.search(r"github\.com[/:]([\w.-]+)/([\w.-]+?)(?:\.git)?$", os.environ.get("REPOSITORY_URL", ""))
    return f"https://raw.githubusercontent.com/{m[1]}/{m[2]}/{os.environ.get('BRANCH') or 'main'}/data/data.json" if m else ""


def build():
    products, stores = load_products(), load_stores()
    stamp = add_scanned(products)
    codes = add_suggestions(products)
    for p in products:                                  # boş sahələri at; 0 və "palma yoxdur" qalır
        for k in [k for k, v in p.items() if v in (None, "", []) or (v == 0 and k in ("d", "milk", "caf", "est", "fr", "risk"))]:
            if not (k == "palm" and p[k] is False):
                del p[k]
        p.pop("dt", None)
    videos = sorted(f.stem for f in (SRC / "video").glob("*.mp4"))
    payload = {"time": stamp, "products": products, "stores": stores, "shops": SHOPS, "videos": videos, "codes": codes}
    pack = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    (DATA / "data.json").write_text(pack(payload), encoding="utf-8")
    data = pack({**payload, "url": data_url()}).replace("<", "\\u003c")
    html = (SRC / "index.html").read_text(encoding="utf-8")
    html = re.sub(r"/\*INCLUDE ([\w.]+)\*/", lambda m: (SRC / m[1]).read_text(encoding="utf-8"), html)
    html = html.replace("/*LANG*/{}", pack(load_lang()).replace("<", "\\u003c"))
    if html.count("/*DATA*/null") != 1:
        raise SystemExit("XƏTA src/index.html: /*DATA*/null yeri tapılmadı")
    html = html.replace("/*DATA*/null", data)
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    (DIST / "index.html").write_text(html, encoding="utf-8")
    for name in ("zxing.min.js", "manifest.webmanifest", "_headers", "logo.webp", "icon-180.png", "icon-192.png", "icon-512.png"):
        shutil.copy(SRC / name, DIST / name)
    if videos:
        shutil.copytree(SRC / "video", DIST / "video", ignore=lambda d, n: [x for x in n if not x.endswith(".mp4")])
    version = hashlib.sha256(html.encode() + (DIST / "zxing.min.js").read_bytes()).hexdigest()[:10]
    (DIST / "sw.js").write_text((SRC / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", version), encoding="utf-8")
    priced = sum(len(p["pr"]) for p in products)
    print(f"Hazırdır: {len(products)} məhsul, {priced} qiymət, {len(stores)} filial -> {DIST}")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        print("Brauzerdə aç: http://localhost:8000  (dayandırmaq üçün Ctrl+C)")
        try:
            ThreadingHTTPServer(("127.0.0.1", 8000), partial(SimpleHTTPRequestHandler, directory=str(DIST))).serve_forever()
        except KeyboardInterrupt:
            pass
