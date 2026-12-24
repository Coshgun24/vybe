#!/usr/bin/env python3
"""VYBE: Araz, Bravo və Bazarstore filiallarının dəqiq yerini rəsmi saytlardan yeniləyir.

    python filiallar.py                 üç mağaza
    python filiallar.py Araz --goster   bir mağaza, brauzer pəncərəsi ilə

Nəticə data/magazalar.csv-yə yazılır. Mağazanın saytından ən azı 20 filial koordinatı alınmasa,
həmin mağazanın köhnə siyahısı olduğu kimi qalır.
"""
import argparse, csv, re, sys
from pathlib import Path
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit

F = Path(__file__).resolve().parent / "data" / "magazalar.csv"
COLS = ["sebeke", "filial", "unvan", "lat", "lon", "saat", "deqiqlik"]
URL = {"Bravo": "https://bravosupermarket.az/en/branches/",
       "Bazarstore": "https://bazarstore.az/stores",
       "Araz": "https://www.arazmarket.az/az/stores"}
MIN = 20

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


def bazarstore(page):
    out, items = [], page.locator("li:has(button):has-text('(012)')")
    page.wait_for_selector("text=/mağaza göstərilir/")
    for i in range(items.count()):
        li = items.nth(i)
        li.locator("button").first.click()
        try:
            href = li.locator("a[href*='destination=']").first.get_attribute("href", timeout=4000)
        except Exception:
            continue
        lines = [t.strip() for t in li.inner_text().split("\n") if t.strip()]
        m = re.search(r"destination=(-?[\d.]+)(?:,|%2C)(-?[\d.]+)", href or "")
        if m and len(lines) > 1:
            out.append(row("Bazarstore", lines[0], lines[1], m[1], m[2], " ".join(lines[2:])))
        page.wait_for_timeout(400)
    return out


def walk(o):
    """Saytın öz JSON cavabında koordinatı olan obyektləri tap"""
    if isinstance(o, dict):
        low = {str(k).lower(): v for k, v in o.items()}
        get = lambda *ks: next((low[k] for k in ks if low.get(k) not in (None, "") and not isinstance(low[k], (list, dict))), None)
        la, lo = get("lat", "latitude", "map_lat", "maplat"), get("lng", "lon", "long", "longitude", "map_lng", "maplng")
        name = get("name", "title", "store_name", "storename", "name_az", "title_az")
        if la and lo and name:
            yield name, get("address", "adress", "location", "address_az") or "", la, lo, " ".join(str(v) for k, v in low.items() if re.search(r"hour|time|saat|open|close", k) and isinstance(v, str))
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def araz(page, bag):
    page.wait_for_timeout(6000)
    out = {}
    for data in bag:
        for n, a, la, lo, h in walk(data):
            if r := row("Araz", n, a, la, lo, h):
                out[r["filial"], r["lat"], r["lon"]] = r
    return list(out.values())


def collect(shop, ctx):
    url, bag = URL[shop], []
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

    def keep(r):
        try:
            if "json" in r.headers.get("content-type", ""):
                bag.append(r.json())
        except Exception:
            pass
    page.on("response", keep)
    r = page.goto(url, wait_until="domcontentloaded", timeout=60000)
    if r and r.status in (401, 403, 429):
        print(f"{shop}: sayt {r.status} qaytardı, dayandı")
        return []
    page.wait_for_timeout(2500)
    got = araz(page, bag) if shop == "Araz" else {"Bravo": bravo, "Bazarstore": bazarstore}[shop](page)
    page.close()
    return [x for x in got if x]


def merge(old, shop, new):
    return [r for r in old if r["sebeke"] != shop] + new if len(new) >= MIN else old


def main():
    a = argparse.ArgumentParser()
    a.add_argument("magaza", nargs="*", metavar="Araz|Bravo|Bazarstore")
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
