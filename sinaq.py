#!/usr/bin/env python3
"""Uyğunlaşdırma və qiymət oxuma sınaqları: python sinaq.py"""
from birlesdir import parse, similar
from filiallar import araz, hours, merge, point
from skaner import price_of

SAME = [("Zolotoe Solnışko günəbaxan yağı 500 ml", "Zolotoe Solnışko Günəbaxan Yağı 0.5lt"),
        ("Azərsüd süd 3,2% 1 l", "AZƏRSÜD SÜD 1 L 3.2% TETRA PAK"), ("Milla süd 1,5% 1 l", "MİLLA SÜD AZ YAĞLI 1,5% 1 LT"),
        ("Coca-Cola 0,5 l PET", "Coca-Cola® 500 ml"), ("Tess Pleasure 200 q", "Tess Pleasure Qara Çay 200qr Qutuda"),
        ("Twix 50 q", "Twix Şokolad Baton 50qr"), ("Zateya günəbaxan yağı 1 l", "Zateya Gunəbaxan Yağı 1 l"),
        ("Kırlangıç günəbaxan yağı 1 l", "Kırlanğıc Günəbaxan Yağı 1l"), ("Coca-Cola Zero 1 l", "Coca-cola Şəkərsiz 1l")]
DIFF = [("Final günəbaxan yağı 1 l", "Final Qarğıdalı Yağı 1l"), ("Azərsüd süd 1,5% 1 l", "AZƏRSÜD LAKTOZASIZ SÜD 1.5 % 1 LT"),
        ("Coca-Cola Zero 500 ml", "Coca-Cola® 500 ml"), ("Ankara makaron Burğu 500 q", "Ankara Makaron Vitamin 500qr Burgu"),
        ("Kinder Bueno 43 q", "Kinder Bueno White (43 qr.)"), ("ABC toz rəngli 1,5 kq", "Abc Yuyucu Toz Lavanda Avt. 1.5kq"),
        ("Final günəbaxan yağı 1 l", "Final günəbaxan yağı 2 l"), ("Beta Earl Grey 100 q", "Beta Yaşıl Çay 100 qr"),
        ("Milla süd 1,5% 1 l", "Milla süd 3,2% 1 l"), ("Sirab qazsız su 1,5 l", "Sirab Qazlı Su 1.5l")]
PRICE = [("A", "2,29 ₼ / ədəd", 2.29), ("A", "7.99", 7.99), ("A", "36% 7.99", 7.99), ("A kq", "~AZN 2.25 ~500g AZN 4.49 / kq", 4.49),
         ("Badamlı su 19 l", "8,30 ₼ 19 q 436,84 ₼ /  kq", 8.3), ("Su 10 ml", "5,15 ₼ 10 kq 0,52 ₼ /  kq", 5.15), ("Avokado kq", "~5,70 ₼ ~300 g 18,99 ₼ /  kq", 18.99), ("Alma kq", "3,19 ₼ /  kq", 3.19),
         ("A kq", "1,50 ₼ ~500 q 2,99 ₼/kq", 2.99), ("A", "1 əd. 3,69 ₼ / ədəd", 3.69), ("A", "Bitib", None)]
HOURS = [("9:00 - 23:00 (yayda 24/7)", "09:00-23:00"), ("07:30-23:00", "07:30-23:00"), ("00:00–24:00", "24/7"), ("7/24", "24/7"), ("07:00 - 02:00", "07:00-02:00"), ("", "")]
HTML = r'''push([1,"5:{\"data\":{\"stores\":[{\"title\":\"Araz Neftçilər\",\"address\":\"Nizami\",\"work_time\":\"24/7\",\"lat\":\"40.41\",\"lon\":\"49.94\",\"category_title\":\"Superstore\"},{\"title\":\"Araz Q\",\"lat\":\"40.4\",\"lon\":\"49.9\",\"category_title\":\"Express\"}],\"x\":1}}"])'''
bad = [f"eyni sayılmalı: {a} | {b}" for a, b in SAME if not similar(parse(a), parse(b))]
bad += [f"fərqli sayılmalı: {a} | {b}" for a, b in DIFF if similar(parse(a), parse(b))]
bad += [f"qiymət: {t!r} -> {price_of(n, t)}, gözlənilən {p}" for n, t, p in PRICE if price_of(n, t) != p]
bad += [f"saat: {t!r} -> {hours(t)}" for t, h in HOURS if hours(t) != h]
if point("40,4", "49.8") != (40.4, 49.8) or point("0", "0") or [r["filial"] for r in araz(HTML)] != ["Neftçilər"] or merge([{"sebeke": "Araz"}], "Araz", []) != [{"sebeke": "Araz"}]:
    bad.append("filial oxuma sınağı alınmadı")
print("\n".join(bad) or f"{len(SAME) + len(DIFF) + len(PRICE) + len(HOURS) + 1} sınaq keçdi")
raise SystemExit(bool(bad))
