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


CATS = [  # (açar sözlər, kateqoriya, növ) – ilk uyğun gələn. Mağazanın bölmə adında, sonra məhsulun adında axtarılır
    (r"heyvan|\bit(ler)? (yem|ucun)|\bit yemi|pisik|zoo|\bqum pisik", "Heyvan üçün", "meiset"),
    (r"usaq bez|bezler\b|pampers|uşaq bezi|nem(lendirilmis)? salfet|salfet|kagiz|desmal", "Kağız, salfet", "meiset"),
    (r"sampun|\bsac\b|sac boya|dis ?(pasta|mec|fir)|dispasta|sabun|dus gel|kosmet|kisi ucun|qadin ucun|saqqal|deodorant|dezodorant|\bkrem (uz|el)|gigiyen|tampon|bezi|baxim|qulluq vasite|losyon|etir\b|tiras", "Gigiyena", "meiset"),
    (r"yuyucu|yuma|temizl|agardici|qabyuyan|deterjan|tualet|yumsaldici|paltar yuyan|leke|hava teravet|hesarat", "Ev təmizliyi", "meiset"),
    (r"xirdavat|qabqacaq|\bqab(lar)?\b|elektron|tekstil|oyuncaq\b|defterxana|avto\b|ev esya|folqa|torba|lampa|batareya|boyama|saxlama q", "Ev əşyaları", "meiset"),
    (r"usaq qida|usaq pure|usaq sud|usaq yem", "Uşaq qidası", "qida"),
    (r"dondurma|plombir|dondurulmus|donmus|naqqets|naggets|pelmen|dusbere", "Dondurulmuş", "qida"),
    (r"sokolad|sirniyyat|konfet|vafli|pecenye|keks|kruassan|jelibon|karamel|marmelad|marsmello|zefir|biskvit|rulet|cips|cerez|qelyanalti|kreker|saqqiz|tort|draje|paxlava|halva|batoncik|tum\b|tumlar|findiq|araxis|yerfindigi|quru meyve|bulka|pirojna", "Şirniyyat", "qida"),
    (r"kere yag|marqarin|spred", "Kərə yağı, spred", "ingredient"),
    (r"(gunebaxan|qargidali|zeytun|bitki|kunjut) yag|duru yag|eridilmis|\bseker\b|\bqend\b|duz\b|duzu\b|sirke|edviyyat|istiot|zerdecal|vanil toz", "Yağ, şəkər, duz", "ingredient"),
    (r"konserv|tursu|murebbe|\bcem\b|\bbal\b|ketcup|mayonez|sous|\bsos\b|sosu|xardal|narserab|pasta tomat|tomat|sup\b|suplar|bulyon|zeytun\b", "Konserv, sous", "qida"),
    (r"\bcay|qehve|kofe|kakao|kapuc|cappuc|latte|espresso", "Çay, qəhvə", "icki"),
    (r"\bsu(lar)?\b|suyu|icki|cola|limonad|sire(si|ler)?\b|kompot|nektar|enerji|energetik|mineral|qazli|qazsiz|smuzi|kvas", "Su, içki", "icki"),
    (r"\bsud|yoqurt|yogurt|qatiq|pendir|kesmik|xama|smetan|kefir|ayran|dovga|yumurta|qaymaq|\bsor\b|labne|sirok|desert", "Süd məhsulları", "qida"),
    (r"makaron|spagetti|eriste|duyu|corek|corey|lavas|\bun\b|merci|noxud|lobya|qarabasaq|yarma|bulgur|vermis|baqqal|bakliyyat|taxil|seher yem|muesli|musli|yulaf|manna|xemir", "Taxıl, makaron, çörək", "qida"),
    (r"meyve|terevez|goyerti|\bet\b|\beti\b|toyuq|hinduska|baliq|qizilbaliq|kolbasa|sosis|servelat|vetcina|deniz|ag et|qirmizi et|alma\b|banan|portagal|pomidor|xiyar|kartof|sogan", "Meyvə, tərəvəz, ət", "qida"),
]
SLUG = [  # Bravo-nun bölmə ünvanları (orada ə, ı kimi hərflər düşüb)
    (r"heyvan|itlr|pisik|qulluq-mhsullar", "Heyvan üçün", "meiset"),
    (r"salfet|kagz|uskaq-bez", "Kağız, salfet", "meiset"),
    (r"^sac|sampun|uz-v-bdn|duslar|dezodor|dis-|agiz|sabun|gigiyen", "Gigiyena", "meiset"),
    (r"temizl|tmizl|yuyucu|qabyuyan|agardici|travtlndiricilri|hsrat|sus-v|mebel", "Ev təmizliyi", "meiset"),
    (r"qablar|cngl|folqa|strec|torba|xrdavat|syalar|aksesuar|bisirm-(kagz|mhsullar)|birdf", "Ev əşyaları", "meiset"),
    (r"^dondur|donmus", "Dondurulmuş", "qida"),
    (r"makaron|duyul|bakliyyat|un-mhsullar|corkl|corklr|lavas|taxl|shr-yemk", "Taxıl, makaron, çörək", "qida"),
    (r"kr-yag", "Kərə yağı, spred", "ingredient"),
    (r"yaglar-(\d|v)|sirkl|duz-|dviyyat|skr-mhs|sirlri-38|bisirm-lav", "Yağ, şəkər, duz", "ingredient"),
    (r"cay|qhv|kakao|kapsul", "Çay, qəhvə", "icki"),
    (r"\bsular|cola|sir-v|kompot|limonad|energetik|spirtsiz|soyuq", "Su, içki", "icki"),
    (r"konserv|sous|ketcup|mayonez|bulyon|suplar|tursu|bal-cem|pomidor|kurulri|salatlar", "Konserv, sous", "qida"),
    (r"sokolad|sirniyyat|sirin|vafli|pecenye|cips|crz|qlyanalt|halva|kozinak|marsmello|piroq|rulet|saqqz|konfet|tortlar|tumlar|desert|mmulat|krem-pasta", "Şirniyyat", "qida"),
    (r"sud|pendir|qatq|qaymaq|xama|yoqurt|yumurta|ayran|ksmik|srok", "Süd məhsulları", "qida"),
    (r"meyv|trvz|^t-|^tz-t|toyuq|balq|dniz|kolbasa|sosis|his-ver|delikates", "Meyvə, tərəvəz, ət", "qida"),
]


def classify(name, cat):
    if re.fullmatch(r"[a-z0-9-]+-\d+", cat):
        for rx, c, t in SLUG:
            if re.search(rx, cat):
                return c, t
        cat = ""
    for text in (fold(cat), fold(name)):
        for rx, c, t in CATS:
            if text and re.search(rx, text):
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
    # köhnə skanda səhvən düşmüş blog və xəbər kartları
    for v in prev["qiymet"].values():
        for sh in [sh for sh, x in v.items() if re.search(r"/(blog|news|campaigns)/", x.get("u") or "")]:
            del v[sh]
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
            if re.search(r"/(blog|news|campaigns)/", it["u"] or ""):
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
            if pid in fresh and it["k"]:              # bölməsi dəqiqləşibsə, yenilə
                c, t = classify(it["n"], it["k"])
                if c != "Digər":
                    fresh[pid]["k"], fresh[pid]["t"] = c, t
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
    for v in fresh.values():
        if v["k"] in ("Digər", "Ev əşyaları"):
            v["k"], v["t"] = classify(v["n"], "")
    limit = (now - timedelta(days=KEEP_DAYS)).date().isoformat()
    prices = {i: w for i, v in prices.items() if (w := {s: x for s, x in v.items() if x["t"] >= limit})}
    fresh = {i: v for i, v in fresh.items() if i in prices}
    OUT.write_text(json.dumps({"vaxt": now.isoformat(timespec="minutes"), "qiymet": prices, "yeni": fresh}, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    for s, t in stats.items():
        print(f"{s}: {t}")
    print("2+ mağazada:", sum(len(v) > 1 for v in prices.values()), "| skanla tapılan yeni məhsul:", len(fresh))


if __name__ == "__main__":
    merge()
