# VYBE

Python cədvəllərdən hazır sayt qurur, skaner isə hər 12 saatdan bir Araz, Bravo və Bazarstore saytlarından qiymətləri yeniləyir.

## Bir dəfəlik quraşdırma
1. github.com-da **Public** repo yarat (məsələn, `vybe`) və bu qovluğun **içindəkiləri** ora yüklə. `.github` qovluğunun da yükləndiyini yoxla.
2. Repo → Settings → Actions → General → Workflow permissions → **Read and write permissions** → Save.
3. Repo → Actions → "Qiymətləri yenilə" → **Run workflow**. Sonra hər gün 09:17 və 21:17-də (Bakı) özü işləyir; GitHub bəzən bir qədər gecikdirir.
4. Netlify → Add new project → Import an existing project → GitHub → `vybe`. Parametrlər `netlify.toml`-dan götürülür.

Repo Public olmalıdır: sayt təzə qiymətləri `data/data.json` faylından birbaşa oxuyur, ona görə Netlify-da hər dəfə yeni yayım (kredit) lazım olmur. Public repoda kod və qiymət cədvəli hamıya görünür.

## Fayllar
- `skaner.py`: bir mağazanı gəzir. Sınaq: `python skaner.py Araz --deqiqe 2 --goster`
- `birlesdir.py`: eyni məhsulu mağazalar arasında tapır
- `build.py`: saytı `dist/` qovluğuna qurur. `python build.py --serve` → http://localhost:8000
- `filiallar.py`: üç şəbəkənin filiallarının yerini rəsmi saytlardan yeniləyir (GitHub-da həftədə bir özü işləyir). İlk dəfə öz kompüterində `python filiallar.py` işlət: "təxmini" yerlər dəqiqləşir
- `sinaq.py`: sınaqlar
- `src/mesq.js`: məşq pleyeri və hərəkətlər, `src/dil.js`: dil mexanizmi
- `data/mehsullar.csv`: əl ilə yoxlanan məhsullar, tərkib, barkod (Excel, ayırıcı `;`)
- `data/magazalar.csv`: filiallar; `deqiqlik` sütunu `deqiq` və ya `texmini`
- `data/tercume.csv`: bütün mətnlər `az;ru;en` sütunlarında

## İstifadəçilərin göndərdiyi barkodlar
"VYBE-yə göndər" düyməsi məlumatı Netlify → Forms → `vybe-elave` bölməsinə yazır. Bir dəfə: Forms → **Enable form detection**, sonra yeni yayım.
Yoxlanmış sətirlər `data/teklifler.csv`-yə salınır (`nov` = `barkod` və ya `mehsul`), növbəti yayımda hamıda işləyir.
Netlify-dan yüklənən CSV-ni olduğu kimi repoya qoyma: repo açıqdır, faylda göndərənin IP ünvanı kimi məlumat ola bilər.

## Dillər
Kodda mətn Azərbaycanca yazılır, tərcüməsi `data/tercume.csv`-dən gəlir. Sətri orada düzəlt və `build.py`-ni işə sal. `{n}` kimi işarələr hər sütunda qalmalıdır. Tərcüməsi olmayan mətn Azərbaycanca görünür. Məhsul adları və ünvanlar tərcümə olunmur.

## Real məşq videoları
Öz çəkdiyin və ya istifadə hüququn olan videonu `src/video/` qovluğuna at. Adlar: `jack high climb squat push lunge plank bridge crunch press row curl` + `.mp4` (məsələn, `squat.mp4`). Üfüqi 8:5 kadr, səssiz, 5 MB-dan kiçik olsa yaxşıdır. Həmin hərəkətdə animasiyanın yerinə video çıxır.

Öz kompüterində skaner üçün: `pip install -r requirements.txt` və `playwright install chromium`

## Skanerin qaydaları
- robots.txt-ə əməl edir, səhifələr arasında 2,5 saniyə gözləyir, özünü `VybeBot` kimi tanıdır.
- Sayt 401, 403 və ya 429 qaytarsa, dayanır və köhnə qiymətlər qalır.
- Hər mağazaya 25 dəqiqə ayrılır. Çatmayan kateqoriyalar növbəti dəfə birinci oxunur. Dəyişmək üçün: Settings → Variables → Actions → `DEQIQE` (ən çox 45).
- Tütün və spirtli içki bölmələri keçilir.
- Qiymət birdən 4 dəfə dəyişərsə, yalnız ikinci skan təsdiqləyəndən sonra qəbul olunur. 10 gün görünməyən qiymət silinir.
