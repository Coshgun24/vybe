#!/usr/bin/env python3
"""VYBE: Araz və Bravo filiallarının dəqiq yerini rəsmi saytlardan yeniləyir.

    python filiallar.py                 iki mağaza
    python filiallar.py Araz --goster   bir mağaza, brauzer pəncərəsi ilə

Nəticə data/magazalar.csv-yə yazılır. Mağazanın saytından ən azı 20 filial koordinatı alınmasa,
həmin mağazanın köhnə siyahısı olduğu kimi qalır.
"""
import argparse, csv, json, re, sys
from pathlib import Path
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit

F = Path(__file__).resolve().parent / "data" / "magazalar.csv"
COLS = ["sebeke", "filial", "unvan", "lat", "lon", "saat", "deqiqlik"]
URL = {"Bravo": "https://bravosupermarket.az/en/branches/",
       "Araz": "https://www.arazmarket.az/az/stores"}
MIN = 20
ARAZ_KINDS = {"Superstore", "Supermarket"}          # Minimarket və Express siyahıya salınmır

BRAVO = r"""() => [...document.querySelectorAll('article')].map(a => {
  const g = [...a.querySelectorAll('a')].map(x => x.href).find(h => /destination=/.test(h));
  return {n: a.querySelector('h2,h3,h4')?.textContent, g, t: [...a.querySelectorAll('li')].map(x => x.textContent.trim()).filter(Boolean)}; })"""


def hours(text):
    """'9:00 - 23:00 (yayda…)' -> '09:00-23:00'; bütün gün -> '24/7'"""
    text = re.sub(r"\(.*?\)", "", text or "")            # "(only in summer 24/7)" sayılmır
    if re.search(r"24\s*/\s*7|7\s*/\s*24", text):
        return "24/7"
    m = re.search(r"(\d{1,2}):(\d{2})\s*[-–—]\s*(\d{1,2}):(\d{2})", text or "")
    if not m:
        return ""
    a, b = f"{int(m[1]):02}:{m[2]}", f"{int(m[3]) % 24:02}:{m[4]}"
    return "24/7" if a == b == "00:00" else f"{a}-{b}"


def point(la, lo):
    """Azərbaycandan kənar və ya boş koordinatı at"""
    try:
        la, lo = float(str(la).replace(",", ".")), float(str(lo).replace(",", "."))
    except ValueError:
        return None
    return (round(la, 6), round(lo, 6)) if 38.3 < la < 42 and 44.7 < lo < 50.7 else None


def row(shop, name, addr, la, lo, h):
    p = point(la, lo)
    name = re.sub(rf"^{shop}\s*[-–]?\s*|\s*24 saat$", "", " ".join((name or "").split()), flags=re.I).strip(' "')
    return p and dict(zip(COLS, [shop, name or shop, " ".join((addr or "").split()), *p, hours(h), "deqiq"]))


def bravo(page):
    out = []
    for x in page.evaluate(BRAVO):
        m = re.search(r"destination=(-?[\d.]+)(?:,|%2C)(-?[\d.]+)", x["g"] or "")
        if not m:
            continue
        h = next((t for t in x["t"] if hours(t)), "")
        rest = [t for t in x["t"] if t != h and not re.fullmatch(r"Hiper|Super|Market|Express|Ekspress|\+?[\d ()-]{7,}", t)]
        out.append(row("Bravo", x["n"], rest[0] if rest else "", m[1], m[2], h))
    return out


def araz(html):
    """Filiallar səhifənin öz içindədir: {"title","address","work_time","lat","lon","category_title"}. Yalnız böyük mağazalar götürülür."""
    text, out, kinds = html.replace('\\"', '"'), {}, {}
    i = text.find('"stores":[')
    if i < 0:
        return []
    items, _ = json.JSONDecoder(strict=False).raw_decode(text[i + 9:].replace("\\\\", "\\"))
    for x in items:
        kind = x.get("category_title") or "?"
        kinds[kind] = kinds.get(kind, 0) + 1
        if kind in ARAZ_KINDS and (r := row("Araz", x.get("title"), x.get("address"), x.get("lat"), x.get("lon"), x.get("work_time"))):
            out[r["filial"], r["lat"], r["lon"]] = r
    print("  Araz saytında:", ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())))
    return list(out.values())


def collect(shop, ctx):
    url = URL[shop]
    s = urlsplit(url)
    r = ctx.request.get(f"{s.scheme}://{s.netloc}/robots.txt")
    rp = RobotFileParser()
    if r.status in (401, 403, 429) or r.status >= 500:
        print(f"{shop}: robots.txt {r.status} qaytardı, keçildi")
        return []
    rp.modified()
    rp.parse(r.text().splitlines() if r.ok else [])
    if not rp.can_fetch("VybeBot", url):
        print(f"{shop}: robots.txt bu səhifəyə icazə vermir, keçildi")
        return []
    page = ctx.new_page()

    r = page.goto(url, wait_until="domcontentloaded", timeout=60000)
    if r and r.status in (401, 403, 429):
        print(f"{shop}: sayt {r.status} qaytardı, dayandı")
        return []
    page.wait_for_timeout(2500)
    got = araz(r.text()) if shop == "Araz" else bravo(page)
    page.close()
    return [x for x in got if x]


def merge(old, shop, new):
    return [r for r in old if r["sebeke"] != shop] + new if len(new) >= MIN else old


def main():
    a = argparse.ArgumentParser()
    a.add_argument("magaza", nargs="*", metavar="Araz|Bravo")
    a.add_argument("--goster", action="store_true")
    a = a.parse_args()
    from playwright.sync_api import sync_playwright
    with open(F, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    with sync_playwright() as p:
        b = p.chromium.launch(headless=not a.goster)
        ua = b.new_page().evaluate("navigator.userAgent") + " VybeBot/1.0"
        ctx = b.new_context(locale="az-AZ", user_agent=ua)
        for shop in a.magaza or list(URL):
            try:
                new = collect(shop, ctx)
            except Exception as e:
                print(f"{shop}: alınmadı ({str(e).splitlines()[0][:120]})")
                continue
            rows = merge(rows, shop, new)
            print(f"{shop}: {len(new)} filial" + ("" if len(new) >= MIN else ", azdır: köhnə siyahı qaldı"))
    with open(F, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter=";")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    LOG = F.parent / "xam" / "Filiallar-log.txt"
    LOG.parent.mkdir(parents=True, exist_ok=True)
    log, show = open(LOG, "w", encoding="utf-8"), print

    def print(*x):  # noqa: A001
        show(*x, flush=True)
        show(*x, file=log, flush=True)
    sys.exit(main())
