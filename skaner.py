#!/usr/bin/env python3
"""VYBE skaneri: bir mağazanın saytını kateqoriya-kateqoriya gəzir, ad və qiymətləri data/xam/ qovluğuna yazır.

    python skaner.py Bravo --deqiqe 25
    python skaner.py Araz --deqiqe 2 --goster      (brauzer pəncərəsi ilə sınaq)

Qaydalar: robots.txt-ə əməl edir, səhifələr arasında gözləyir, sayt 401/403/429 qaytarsa dayanır.
"""
import argparse, json, random, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlencode, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "xam"
SITES = {
    "Bravo": {
        "start": ["https://order.site/bravo-online/az/aze/baku/restaurant/bravo-online-hypermarket-20-yanvar-1003"],
        "delay": 5,                         # sayt tez-tez sorğuda 429 qaytarır
        "category": r"/bravo-online-hypermarket-20-yanvar-1003/items/[^/?#]+$",
    },
    # Araz: menyu yalnız klikdən sonra açılır, ona görə bölmələr burada yazılıb. Səhifələmə: ?page=2, hər səhifədə 28 məhsul
    "Araz": {
        "start": ["https://www.arazmarket.az/az/categories/" + s for s in (
            "sud-ve-emal-olunmus-et-mehsullari-884", "quru-qida-1446", "spirtsiz-ickiler-1027", "sirniyyat-605", "temizlik-322",
            "yumurta-4151", "corek-ve-mayali-memulatlar-2489", "ag-et-mehsullari-65", "et-mehsullari-4139", "baliq-mehsullari-170",
            "meyve-terevez-bitkiler-1325", "konservlesdirilmis-mehsullar-1869", "donmus-2386", "quru-meyve-ve-cerezler-1", "saglam-yasam-1140",
            "usaq-qidasi-ve-qulluq-vasiteleri-207", "kosmetika-ve-qulluq-vasiteleri-1838", "araz-un-memulatlari-2533", "ev-esyalari-1943",
            "heyvan-yemekleri-ve-qulluq-mehsullari-1913")],
        "category": None,
        "item": r"/az/products/",           # blog və kampaniya kartları məhsul deyil
        "per": 28,
    },
}
SKIP = re.compile(r"tutun|siqaret|spirtli|alkoqollu|pive|serab|araq|viski|yeni-il|terea|ploom|cart|login|wishlist|contactus|kateqoriyalar", re.I)
# Endirim karuselində bu mallar başqa bölmələrdə də çıxır
ADULT = re.compile(r"\b(pivə|viski|araq|vodka|konyak|brendi|likör|tekila|şərab(?!\s*sirkə)|vermut|siqaret|tütün|nikotin|heets|terea|vape|rakı|raki|captain morgan)|^rom\b", re.I)
KEEP = re.compile(r"spirtsiz|alkoqolsuz", re.I)
STOP = {401, 403, 429}

# Kart = başlıq (h2–h4) + ən yaxın ortaq blokda qiymət. Üstü xətli köhnə qiymət sayılmır.
EXTRACT = r"""() => {
  const heads = [...document.querySelectorAll('h2,h3,h4')], out = [], seen = new Set();
  const struck = e => { for (let x = e; x && x !== document.body; x = x.parentElement) {
      if (/^(DEL|S|STRIKE)$/.test(x.tagName) || getComputedStyle(x).textDecorationLine.includes('line-through')) return true; } return false; };
  const h1 = document.querySelector('h1');
  let promo = false;
  for (const h of heads) {
    const name = h.textContent.replace(/\s+/g, ' ').trim();
    if (/^(endirimli|oxşar|tövsiyə|son baxılan)/i.test(name)) { promo = true; continue; }
    if (name.length < 4) continue;
    let box = h.parentElement, texts = [];
    for (let i = 0; i < 8 && box && box !== document.body; i++, box = box.parentElement) {
      if ([...box.querySelectorAll('h2,h3,h4')].some(x => x !== h)) break;
      const w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); texts = [];
      while (w.nextNode()) { const n = w.currentNode; if (!h.contains(n) && n.textContent.trim() && !struck(n.parentElement)) texts.push(n.textContent.trim()); }
      if (texts.some(t => /\d+[.,]\d{2}(?!\d)/.test(t))) break; texts = [];
    }
    if (!texts.length) continue;
    // başlıqdan əvvəlki rəqəmsiz yazı alt kateqoriyadır ("Plitka şokolad"); o, bir üst blokda da ola bilər
    let sub = '';
    { const w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const n = w.currentNode, t = n.textContent.trim();
        if (h.contains(n)) break;
        if (t.length > 2 && !/\d|₼|brend|loading|əlavə et/i.test(t)) sub = t; } }
    const a = h.closest('a') || h.querySelector('a') || box.querySelector('a[href]');
    const url = a ? a.href.split('?')[0] : '';
    const key = url + '|' + name; if (seen.has(key)) continue; seen.add(key);
    out.push({ name, text: texts.join(' '), url, promo, sub });
  }
  const m = (h1?.parentElement?.textContent || '').match(/(\d+)\s*məhsul/i);
  return { items: out, total: m ? +m[1] : null, title: h1 ? h1.textContent.trim() : document.title };
}"""


def price_of(name, text):
    """Kart mətnindən cari qiymət: ilk qiymət malın öz qiymətidir, sonrakı "0,52 ₼ / kq" yalnız vahid qiymətidir.
    Mal çəki ilə satılırsa ("~5,70 ₼ ~300 g 18,99 ₼ / kq"), 1 kq qiyməti götürülür."""
    text = re.sub(r"-?\d+\s*%", " ", text.replace("\xa0", " "))
    num = r"(\d{1,4}[.,]\d{2})(?!\d)"
    f = lambda m: float(m.group(1).replace(",", "."))
    if "~" in text and (m := re.search(num + r"\s*(?:₼|AZN)?\s*/\s*k[gq]\b", text, re.I)):
        return f(m)
    m = re.search(num + r"\s*(?:₼|AZN)", text, re.I) or re.search(r"(?:₼|AZN)\s*" + num, text, re.I) or re.search(num, text)
    return f(m) if m else None


def clean(url):
    s = urlsplit(url)
    q = [(k, v) for k, v in parse_qsl(s.query) if k in ("pagenumber", "pagesize", "page")]
    return urlunsplit((s.scheme, s.netloc, s.path, urlencode(q), ""))


class Blocked(Exception):
    pass


class Scanner:
    def __init__(self, shop, cfg, minutes, delay):
        self.shop, self.cfg, self.delay = shop, cfg, max(delay, cfg.get("delay", 0))
        self.end = time.monotonic() + minutes * 60
        self.state_file, self.items_file = RAW / f"{shop}-veziyyet.json", RAW / f"{shop}.json"
        self.state = self.read(self.state_file, {})     # kateqoriya -> son baxış vaxtı
        self.items = self.read(self.items_file, {})     # məhsul ünvanı/adı -> {n, p, k, t, u}
        self.items = {k: v for k, v in self.items.items() if not ADULT.search(v["n"] + " | " + v["k"])}
        if cfg.get("item"):
            self.items = {k: v for k, v in self.items.items() if re.search(cfg["item"], v["u"])}
            self.state = {k: v for k, v in self.state.items() if k.lstrip("~") in cfg["start"]}
        self.now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.robots, self.seen_now, self.pages = {}, 0, 0

    @staticmethod
    def read(path, default):
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

    def allowed(self, url):
        s = urlsplit(url)
        host = f"{s.scheme}://{s.netloc}"
        if host not in self.robots:
            r = self.ctx.request.get(host + "/robots.txt")
            rp = RobotFileParser()
            if r.status in (401, 403):
                raise Blocked(f"robots.txt {r.status} qaytardı, sayt bu serverdən girişə icazə vermir")
            elif r.ok:
                rp.parse(r.text().splitlines())
            elif 400 <= r.status < 500:
                rp.allow_all = True
            else:
                raise Blocked(f"robots.txt oxunmadı ({r.status})")
            if r.ok:
                rp.modified()
            self.robots[host] = rp
        return self.robots[host].can_fetch("VybeBot", url)

    def go(self, url):
        if not self.allowed(url):
            print("  robots.txt icazə vermir:", url)
            return False
        time.sleep(self.delay * random.uniform(.8, 1.4))
        r = self.page.goto(url, wait_until="domcontentloaded", timeout=45000)
        self.pages += 1
        if r and r.status in STOP:
            raise Blocked(f"sayt {r.status} qaytardı")
        if r and r.status >= 400:
            print("  açılmadı", r.status, url)
            return False
        try:
            self.page.wait_for_function("/\\d+[.,]\\d{2}/.test(document.body.innerText)", timeout=9000)
        except Exception:
            pass
        return True

    def load_all(self):
        """Aşağı sürüşdürür və 'daha çox' düyməsini basır, kart sayı artmayana qədər."""
        if self.cfg.get("per"):                        # nömrəli səhifələr: sürüşdürmək lazım deyil
            self.page.wait_for_timeout(500)
            return self.page.evaluate(EXTRACT)
        best, still = self.page.evaluate(EXTRACT), 0
        got = {i["url"] + i["name"]: i for i in best["items"]}     # virtual siyahıda köhnə kartlar silinə bilər
        while still < 2 and time.monotonic() < self.end:
            main = sum(not i["promo"] for i in got.values())
            if best["total"] and main >= best["total"]:
                break
            self.page.evaluate("window.scrollBy(0, Math.max(innerHeight * 2, 1600))")
            more = self.page.get_by_role("button", name=re.compile(r"^(daha çox|daha çox göstər|more results)", re.I))
            try:
                if more.count() and more.first.is_visible():
                    more.first.click(timeout=2000)
            except Exception:
                pass
            self.page.wait_for_timeout(900)
            before = len(got)
            for i in self.page.evaluate(EXTRACT)["items"]:
                got[i["url"] + i["name"]] = i
            at_end = self.page.evaluate("scrollY + innerHeight >= document.documentElement.scrollHeight - 5")
            still = 0 if len(got) > before else still + (1 if at_end else 0)
        best["items"] = list(got.values())
        return best

    def links(self):
        if not self.cfg["category"]:
            return []
        sel = self.cfg.get("menu", "a[href]")
        hrefs = self.page.eval_on_selector_all(sel, "els => els.map(e => e.href)")
        out = []
        for h in dict.fromkeys(map(clean, hrefs)):
            path = unquote(urlsplit(h).path)
            if re.search(self.cfg["category"], h) and not urlsplit(h).query and (KEEP.search(path) or not SKIP.search(path)):
                out.append(h)
        return out

    def store(self, data, category):
        n = 0
        for i in data["items"]:
            if (self.cfg.get("item") and not re.search(self.cfg["item"], i["url"])) or ADULT.search(i["name"] + " | " + i["sub"]):
                continue
            p = price_of(i["name"], i["text"])
            if not p or not .01 < p < 5000:
                continue
            key = i["url"] or i["name"]
            old = self.items.get(key, {})
            self.items[key] = {"n": i["name"], "p": p, "k": i["sub"] or (old.get("k", "") if i["promo"] or not category else category), "t": self.now, "u": i["url"], "v": 2}
            n += 1
        return n

    def category(self, url):
        resume = self.state.pop("~" + url, "")          # əvvəlki dəfə yarımçıq qalıbsa, həmin səhifədən davam
        base, page_no = url, int(m[1]) if (m := re.search(r"[?&]page(?:number)?=(\d+)", resume)) else 1
        if not self.go(resume or url):
            return
        # ən böyük səhifə ölçüsü ("Göstər" menyusu)
        sizes = [h for h in self.page.eval_on_selector_all("a[href*='pagesize=']", "e=>e.map(x=>x.href)")
                 if "pagenumber" not in h and re.search(r"pagesize=(\d+)", h)]
        if sizes and not resume:
            big = max(sizes, key=lambda h: int(re.search(r"pagesize=(\d+)", h)[1]))
            if self.go(clean(big)):
                base = clean(big)
        title, total, count = "", None, 0
        while True:
            data = self.load_all()
            title, total = title or data["title"], total or data["total"]
            for l in self.links():
                self.state.setdefault(l, "")
            # Bravo-da başlıq hər yerdə eynidir, bölmənin adı ünvandadır
            n = self.store(data, title if self.shop != "Bravo" else "" if url in self.cfg["start"] else url.rsplit("/", 1)[-1])
            count += sum(not i["promo"] for i in data["items"])
            self.seen_now += n
            nxt = [h for h in self.page.eval_on_selector_all("a[href*='pagenumber='],a[href*='page=']", "e=>e.map(x=>x.href)")
                   if re.search(rf"[?&]page(?:number)?={page_no + 1}(?:&|$)", h)]
            if self.cfg.get("per") and total and page_no * self.cfg["per"] < total:
                nxt = [f"{url}?page={page_no + 1}"]
            if not n or not nxt:
                break
            if time.monotonic() > self.end:
                self.state["~" + url] = clean(nxt[0])
                break
            page_no += 1
            if not self.go(clean(nxt[0])):
                break
        print(f"  {title}: {count}" + (f"/{total}" if total else "") + " məhsul")

    def save(self):
        RAW.mkdir(parents=True, exist_ok=True)
        for path, obj in ((self.items_file, self.items), (self.state_file, self.state)):
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
            tmp.replace(path)

    def run(self, show=False, channel=None):
        from playwright.sync_api import sync_playwright
        ok = True
        with sync_playwright() as p:
            b = p.chromium.launch(headless=not show, **({"executable_path": channel} if channel else {}))
            ua = b.new_page().evaluate("navigator.userAgent") + " VybeBot/1.0"
            self.ctx = b.new_context(user_agent=ua, locale="az-AZ", viewport={"width": 1280, "height": 1600})
            self.ctx.route(re.compile(r"\.(png|jpe?g|webp|avif|gif|woff2?|mp4)(\?|$)", re.I), lambda r: r.abort())
            self.page = self.ctx.new_page()
            for u in self.cfg["start"]:
                self.state.setdefault(u, "")
            done = set()
            try:
                while time.monotonic() < self.end:
                    todo = [u for u in self.state if u not in done and u[0] != "~"]
                    if not todo:
                        break
                    url = min(todo, key=lambda u: ("~" + u not in self.state, self.state[u], u))      # ən çoxdan baxılmayan birinci
                    done.add(url)
                    try:
                        self.category(url)
                        self.state[url] = self.now
                    except Blocked:
                        raise
                    except Exception as e:
                        print("  xəta, keçildi:", url, type(e).__name__, str(e).splitlines()[0][:160])
                        self.state[url] = self.now
                    self.save()
            except Blocked as e:
                ok = False
                print(f"DAYANDI: {self.shop}: {e}. Köhnə qiymətlər saxlanılır, məhdudiyyətin yan keçilməsinə cəhd edilmir.")
            finally:
                self.save()
                b.close()
        print(f"{self.shop}: {self.pages} səhifə, {self.seen_now} qiymət oxundu, bazada {len(self.items)} məhsul, {len(self.state)} kateqoriya")
        return ok and self.seen_now > 0


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("magaza", choices=SITES)
    a.add_argument("--deqiqe", type=float, default=25)
    a.add_argument("--fasile", type=float, default=2.5, help="səhifələr arası saniyə")
    a.add_argument("--goster", action="store_true")
    o = a.parse_args()
    # Log həm ekrana, həm data/xam/<mağaza>-log.txt faylına yazılır
    RAW.mkdir(parents=True, exist_ok=True)
    log, show = open(RAW / f"{o.magaza}-log.txt", "w", encoding="utf-8"), print

    def print(*x):  # noqa: A001
        show(*x, flush=True)
        show(*x, file=log, flush=True)
    sys.exit(0 if Scanner(o.magaza, SITES[o.magaza], o.deqiqe, max(o.fasile, 1)).run(o.goster) else 1)
