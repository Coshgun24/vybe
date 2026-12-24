#!/usr/bin/env python3
"""Skanerin topladığı xam qiymətləri vahid bazaya birləşdirir: eyni məhsulu mağazalar arasında tapır.

Əl ilə yoxlanmış məhsullar data/mehsullar.csv faylında qalır. Nəticə: data/qiymetler.json
"""
import csv, hashlib, json, re, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW, OUT = ROOT / "data" / "xam", ROOT / "data" / "qiymetler.json"
SHOPS = ("Araz", "Bravo", "Bazarstore")
KEEP_DAYS = 10          # bu qədər gün görünməyən qiymət silinir
JUMP = 4                # qiymət birdən 4 dəfə dəyişərsə, bir dəfəyə inanmır

ALIAS = {"spaqetti": "spagetti", "spaghetti": "spagetti", "makarna": "makaron", "eriste": "makaron", "burgu": "burgu", "burgulu": "burgu",
         "qelem kesme": "qelem", "coca-cola": "cocacola", "coca cola": "cocacola", "pepsi-cola": "pepsi", "pepsi cola": "pepsi",
         "zolotoye": "zolotoe", "head&shoulders": "headshoulders", "head & shoulders": "headshoulders", "h&s": "headshoulders",
         "aycicek": "gunebaxan", "misir yagi": "qargidali yagi", "sekersiz": "zero", "sifir seker": "zero", "yuyucu toz": "toz",
         "dis mecunu": "dispasta", "dis mec": "dispasta", "dis pastasi": "dispasta", "kit kat": "kitkat", "dogus": "dogus",
         "portagalli": "portagal", "portagal ile": "portagal", "ciyelekli": "ciyelek", "almali": "alma", "limonlu": "limon", "su qazsiz": "qazsiz su", "sac ucun": "", "sampun balzam": "sampunbalzam"}
NOISE = set("ve ile ucun eded ed pet pl plastik qutu qutuda paket paketde kq kg qr gr q l lt ml sb suse cekisi ceki sade klassik original x yeni pc qablasdirilmis tetra pak terkibli".split())
UNIT = {"l": ("ml", 1000), "lt": ("ml", 1000), "litr": ("ml", 1000), "ml": ("ml", 1), "kq": ("q", 1000), "kg": ("q", 1000),
        "qr": ("q", 1), "gr": ("q", 1), "g": ("q", 1), "q": ("q", 1), "ed": ("ed", 1), "eded": ("ed", 1), "pcs": ("ed", 1), "li": ("ed", 1), "lu": ("ed", 1)}


def fold(s):
    s = s.replace("İ", "i").replace("I", "i").lower().replace("ə", "e").replace("ı", "i")
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def parse(name):
    """ad -> (sözlər, ölçülər, faiz, barkod)"""
    s = fold(name)
    code = ""
    if m := re.search(r"(?<!\d)(\d{8}|\d{11,13})(?!\d)", s):
        code, s = m[1], s.replace(m[1], " ")
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    pct = tuple(sorted(float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", s)))
    s = re.sub(r"\d+(?:\.\d+)?\s*%", " ", s)
    # 25x2 q, 6x800 qr, 4 1 l: ədəd və ölçü birlikdə
    multi = tuple(sorted(int(x) for x in re.findall(r"(\d+)\s*[x*]\s*\d", s)))
    sizes = set()
    for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(litr|lt|ml|l|kq|kg|qr|gr|eded|ed|pcs|q|g|l[iu])\b", s):
        unit, k = UNIT[u]
        sizes.add((unit, round(float(n) * k)))
    if not sizes and re.search(r"\bk[gq]\b", s):
        sizes.add(("q", 1000))
    s = re.sub(r"\d+(?:\.\d+)?\s*(litr|lt|ml|l|kq|kg|qr|gr|eded|ed|pcs|q|g|l[iu])\b", " ", s)
    for a, b in ALIAS.items():
        s = re.sub(rf"(?<![a-z0-9]){re.escape(a)}(?![a-z0-9])", b, s)
    words = frozenset(w for w in re.findall(r"[a-z]+\d*|\d+(?:\.\d+)?", s) if w not in NOISE and (len(w) > 1 or w.isdigit()) and not re.fullmatch(r"\d{4,}", w))
    return words, frozenset(sizes), pct, code, multi


def stem(w):
    for e in ("lari", "leri", "larin", "lar", "ler", "sinin", "nin", "si", "li", "lu", "i", "u"):
        if len(w) - len(e) >= 4 and w.endswith(e):
            return w[:-len(e)]
    return w


SOFT = {stem(w) for w in ("sampun sud pendir yag toz makaron vermisel cay qara kere su sabun dispasta kofe qehve sokolad baton batoncik kreker "
                          "pecenye keks vafli gel vasite temizleyici maye qabyuyan avtomat salfet kagiz yogurt yoqurt az yagli tam icki").split()}


def similar(a, b):
    """0..1. Ölçü, faiz və say tam eyni olmalıdır; sözlər demək olar ki, eyni."""
    if a[1] != b[1] or not a[1] or a[4] != b[4]:
        return 0
    if a[2] != b[2]:
        return 0
    x, y = {stem(w) for w in a[0]}, {stem(w) for w in b[0]}
    if not x or not y:
        return 0
    if {w for w in x if w[0].isdigit()} != {w for w in y if w[0].isdigit()}:
        return 0
    only_x, only_y = x - y, y - x
    # Fərq yalnız bir tərəfdəki ümumi növ sözü ola bilər ("Twix" / "Twix şokolad baton").
    # Dad, rəng, "vitaminli", "laktozasız" kimi hər başqa fərq ayrı məhsul deməkdir.
    if (only_x and only_y) or not (x & y) or not (only_x | only_y) <= SOFT:
        return 0
    return 1 - .04 * len(only_x | only_y)


CATS = [  # (açar sözlər, kateqoriya, növ) – ilk uyğun gələn
    (r"sampun|dis ?(pasta|mec|fir)|sabun|dus geli|kosmet|kisi ucun|qadin ucun|saqqal|deodorant|krem uz|gigiyen|baxim", "Gigiyena", "meiset"),
    (r"salfet|kagiz|desmal|usaq bezi|bezler|pampers", "Kağız, salfet", "meiset"),
    (r"yuyucu|temizl|agardici|qabyuyan|deterjan|tualet|yumsaldici|cins|paltar yuyan", "Ev təmizliyi", "meiset"),
    (r"xirdavat|qabqacaq|elektron|zoo|heyvan|tekstil|oyuncaq|defterxana|avto", "Ev əşyaları", "meiset"),
    (r"dondurma|sokolad|sirniyyat|konfet|vafli|pecenye|keks|kruassan|jelibon|karamel|marmelad|biskvit|cips|cerez|qelyanalti|kreker|saqqiz|tort|draje|atisdirmaliq|paxlava|halva", "Şirniyyat", "qida"),
    (r"kere yag|marqarin|spred", "Kərə yağı, spred", "ingredient"),
    (r"gunebaxan|qargidali yag|zeytun yag|duru yag|eridilmis|seker|qend|duz\b|sirke|edviyyat|sous", "Yağ, şəkər, duz", "ingredient"),
    (r"\bcay|qehve|kofe|kakao|kapuc", "Çay, qəhvə", "icki"),
    (r"\bsu(lar)?\b|icki|cola|limonad|sire|kompot|nektar|enerji|mineral", "Su, içki", "icki"),
    (r"\bsud|yoqurt|qatiq|pendir|kesmik|xama|kefir|ayran|yumurta|qaymaq", "Süd məhsulları", "qida"),
    (r"makaron|spagetti|duyu|corek|lavas|\bun\b|merci|noxud|lobya|qarabasaq|yarma|bulgur|vermis|baqqal|bakliyyat|taxil|seher yem", "Taxıl, makaron, çörək", "qida"),
    (r"meyve|terevez|\bet\b|toyuq|baliq|kolbasa|sosis|deniz|ag et|qirmizi et", "Meyvə, tərəvəz, ət", "qida"),
]


def classify(name, cat):
    for text in (fold(cat), fold(name)):
        for rx, c, t in CATS:
            if re.search(rx, text):
                return c, t
    return "Digər", "qida"


def merge(today=None):
    now = today or datetime.now(timezone.utc)
    with open(ROOT / "data" / "mehsullar.csv", encoding="utf-8-sig", newline="") as f:
        base = [r for r in csv.DictReader(f, delimiter=";") if r["id"]]
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"qiymet": {}, "yeni": {}}
    pool, index = {}, {}

    def add(pid, name, code=""):
        k = parse(name)
        pool[pid] = k
        for w in {stem(x) for x in k[0]}:
            index.setdefault((w, k[1]), set()).add(pid)
        for c in {code.lstrip("0"), k[3].lstrip("0")} - {""}:
            index.setdefault(("#", c), set()).add(pid)

    for r in base:
        add(r["id"], r["ad"], r["barkod"])
    for pid, v in prev["yeni"].items():
        add(pid, v["n"])
    prices, fresh = {k: dict(v) for k, v in prev["qiymet"].items()}, dict(prev["yeni"])
    stats = {}
    for shop in SHOPS:
        f = RAW / f"{shop}.json"
        if not f.exists():
            continue
        links = {}
        for pid, v in prices.items():
            if shop in v and v[shop].get("u"):
                links[v[shop]["u"]] = pid
        taken, n_match, n_new, n_odd = {}, 0, 0, 0
        for key, it in sorted(json.loads(f.read_text(encoding="utf-8")).items()):
            if now - datetime.fromisoformat(it["t"]) > timedelta(days=KEEP_DAYS):
                continue
            k = parse(it["n"])
            pid = links.get(it["u"]) if it["u"] else None
            sure = 1.0
            if pid not in pool:
                pid = None
                hits = index.get(("#", k[3].lstrip("0")), set()) if k[3] else set()
                if hits:
                    pid = min(hits)
                else:
                    cand = set().union(*(index.get((stem(w), k[1]), set()) for w in k[0])) if k[0] else set()
                    scored = sorted(((similar(k, pool[c]), c) for c in cand), key=lambda x: (-x[0], x[1]))
                    if scored and scored[0][0] >= .7 and (len(scored) == 1 or scored[0][0] > scored[1][0]):
                        sure, pid = scored[0]
            if pid and pid in taken and taken[pid] >= sure:
                pid = None                       # eyni mağazada iki fərqli məhsul eyni sətrə düşə bilməz
            if not pid:
                pid = "a" + hashlib.sha1(f"{shop}|{it['u'] or it['n']}".encode()).hexdigest()[:9]
                if pid not in fresh:
                    c, t = classify(it["n"], it["k"] or "")
                    fresh[pid] = {"n": re.sub(r"\s*(?<!\d)(\d{8}|\d{11,13})(?!\d)", "", it["n"]).strip(), "k": c, "t": t, **({"c": k[3]} if k[3] else {})}
                    add(pid, it["n"], k[3])
                    n_new += 1
            else:
                n_match += 1
            taken[pid] = sure
            old = prices.setdefault(pid, {}).get(shop)
            new = {"p": it["p"], "t": it["t"][:10], "u": it["u"]}
            if old:
                if not 1 / JUMP < it["p"] / old["p"] < JUMP and old.get("s") != it["p"]:
                    old["s"] = it["p"]           # şübhəli: növbəti skan təsdiqləsə, qəbul olunur
                    n_odd += 1
                    continue
                if old["p"] != it["p"]:
                    new["o"], new["d"] = old["p"], it["t"][:10]
                elif "o" in old:
                    new["o"], new["d"] = old["o"], old["d"]
            prices[pid][shop] = new
        stats[shop] = f"{n_match} uyğunlaşdı, {n_new} yeni, {n_odd} şübhəli"
    limit = (now - timedelta(days=KEEP_DAYS)).date().isoformat()
    prices = {i: w for i, v in prices.items() if (w := {s: x for s, x in v.items() if x["t"] >= limit})}
    fresh = {i: v for i, v in fresh.items() if i in prices}
    OUT.write_text(json.dumps({"vaxt": now.isoformat(timespec="minutes"), "qiymet": prices, "yeni": fresh}, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    for s, t in stats.items():
        print(f"{s}: {t}")
    print("2+ mağazada:", sum(len(v) > 1 for v in prices.values()), "| skanla tapılan yeni məhsul:", len(fresh))


if __name__ == "__main__":
    merge()
