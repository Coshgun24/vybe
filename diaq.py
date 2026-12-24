import re, time, collections
from playwright.sync_api import sync_playwright
import skaner
with sync_playwright() as p:
    b=p.chromium.launch(); ua=b.new_page().evaluate("navigator.userAgent")+" VybeBot/1.0"
    c=b.new_context(locale="az-AZ",user_agent=ua); g=c.new_page(); R=[]
    g.on("response",lambda r:R.append((r.status,r.headers.get("content-type","")[:30],r.url[:160])))
    print("ROBOTS",c.request.get("https://www.arazmarket.az/robots.txt").text()[:600])
    r=g.goto("https://www.arazmarket.az/az/stores",wait_until="domcontentloaded"); raw=r.text(); print("RAW",r.status,len(raw))
    g.wait_for_timeout(7000)
    for rx in ("lat","lng","longitude","coord","40\\.[34]\\d{3}","type"):
        m=[x.start() for x in re.finditer(rx,raw)]; print("##",rx,len(m))
        for i in m[:3]: print("   ",repr(raw[max(0,i-300):i+300]))
    for x in R:
        if "arazmarket" in x[2] and not re.search("image|font|css",x[1]): print(x)
    for n in ("Superstore","Supermarket","Minimarket","Express"):
        try:
            g.get_by_role("button",name=n,exact=True).click(); g.wait_for_timeout(1500)
            t=g.locator("p").evaluate_all("e=>e.map(x=>x.textContent).filter(t=>/rayon|şəhər|küçə|qəsəbə/i.test(t))"); print(n,len(t),t[:3])
        except Exception as e: print(n,"ERR",str(e)[:200])
    B="https://order.site/bravo-online/az/aze/baku/restaurant/bravo-online-hypermarket-20-yanvar-1003/items/"
    for s in ("usaqlar-ucun-baxm-mhsullar-153","xxl-sular-162","kolbasalar-20","meyvlr-13","t-v-toyuq-mhsullar-16","meyv-v-trvz-mhsullar-12"):
        time.sleep(2.5); g.goto(B+s,wait_until="domcontentloaded"); g.wait_for_timeout(4000)
        it=g.evaluate(skaner.EXTRACT)["items"]; k=[i for i in it if re.search(r"/\s*(kq|kg|l|lt|litr)\b",i["text"],re.I)]
        print("==",s,len(it),len(k)); [print("  ",i["name"],"|",i["text"]) for i in k[:14]]
