#!/usr/bin/env python3
"""Bedesten bağlantılarında künye tarihi / hüküm tarihi denetimi (çift künye taraması).

Bedesten bazen aynı karar metnini iki ayrı künyeyle yayımlar: "yanlış" künyede başka bir dosyanın kararı
durur ve o dosyanın kendi kararı sistemde yoktur. İz, metnin sonundaki hüküm cümlesindeki tarihtir
("... 26.02.2025 tarihinde oy birliğiyle karar verildi."): yalnız doğru künyenin karar tarihiyle uyuşur.
Bu araç bağlantı verilmiş her belge için Bedesten künyesindeki karar tarihini (veri setinin `karar_tarihi`)
metindeki hüküm tarihiyle karşılaştırır ve gövdesi aynı başka bir belge (ikiz) arar.

Sınıflar (veri/bedesten/tarih_denetimi.jsonl, bağlantılı kayıt başına bir satır):
  ikiz_dogrulandi  tarih uyuşmuyor ve gövdesi aynı, aynı daireden, başka karar numaralı, künye tarihi hüküm
                   tarihine eşit bir belge var. `canli` alt komutu iki belgeyi Bedesten'de teyit eder ve
                   bağlantıyı kaldirilan.jsonl'ye (neden bedesten_cift_kunye) ekler.
  supheli          tarih uyuşmuyor, uygun ikiz yok, fark yazım hatası görünümünde değil. Bağlantı kalır,
                   md'de bağlantı satırına uyarı eklenir (bedesten_bagla.py).
  yazim_farki      yalnız yıl, yalnız ay farklı ya da gün ile ay yer değiştirmiş (ör. 28.05.2008 / 28.05.2009):
                   büyük olasılıkla yazım hatası. Kayda geçer, işaretlenmez.
Hüküm tarihi bulunamayan ya da künye tarihi olmayan belgeler denetlenmez (sayısı raporlanır).

Künye ve alıntı değişmez; yalnız bağlantı metadata'sı değişir. Veri setinin metni depoya yazılmaz.

Kullanım:
  python3 araclar/bedesten_tarih_denetle.py tara  --veri <veri seti kökü> --db <depo dışı>/tarih.duckdb
  python3 araclar/bedesten_tarih_denetle.py canli --durum <depo dışı durum dizini>
  python3 araclar/bedesten_tarih_denetle.py denetle
"""
import argparse
import csv
import datetime
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "araclar"))
import bedesten_bagla as BB  # noqa: E402

DENETIM = "veri/bedesten/tarih_denetimi.jsonl"
CIFT_LISTESI = "veri/bedesten/cift_kunye_listesi.tsv"
SINIFLAR = ("ikiz_dogrulandi", "supheli", "yazim_farki")
KAYNAKLAR = ("yargitay", "emsal", "danistay")

# ----------------------------------------------------------------------------- hüküm tarihi

_T = r"([0-3]?[0-9])\s*[./-]\s*([01]?[0-9])\s*[./-]\s*((?:19|20)[0-9]{2})"
_TARIHTE = re.compile(r"(?<![0-9./])" + _T + r"(?![0-9]|\.[0-9])\.?\s*(?:\([^)]{0,12}\)\s*)?(?:tarih(?:i)?nde|g[üu]n[üu]nde)\b", re.I)
# (1) "... 25.12.2012 tarihinde|gününde ... karar verildi" (aynı cümle içinde, en çok 160 karakter)
_K1 = re.compile(_TARIHTE.pattern + r"(?:(?!\.\s|\n\n).){0,160}?karar\s+verildi\b", re.I | re.S)
# (2) "... karar verildi. 09/10/2025" (aynı satırda ya da bir alt satırda)  (3) ilk derece: "usulen anlatıldı. 04/11/2025"
_K2 = re.compile(r"(?:karar\s+verildi|usulen\s+anlat[ıi]ld[ıi])\b[ \t]*[.,]?[ \t]*\n?[ \t]*\**[ \t]*" + _T + r"(?![0-9])", re.I)
# karşı oy / muhalefet şerhi başlığı: sonrası hüküm değildir
_SERH = re.compile(r"(?m)^[ \t*#]*(?:KARŞI ?OY|KARŞIOY|Karşı Oy|Karşıoy|MUHALEFET ŞERHİ|Muhalefet Şerhi|AZLIK OYU|"
                   r"\(?MUHALİF\)?|\(Muhalif\)|AYRIŞIK OY)(?![^\W\d_])")
UZAK_GUN = 366   # Bedesten çift künyelerinde tarihler yakındır (topluluk listesinde en çok 82 gün)


def _tarih(g):
    try:
        return datetime.date(int(g[2]), int(g[1]), int(g[0])).isoformat()
    except ValueError:
        return None


def hukum_tarihi(metin):
    """Kararın kendi hüküm cümlesinin tarihi (ISO) ya da None.

    Karşı oy / muhalefet şerhi başlığından sonrası kesilir; kalan metindeki SON hüküm cümlesi alınır
    (başlıksız şerh ya da alıntı yakalanabilir: bkz. sinifla, UZAK_GUN). "… TARİH tarihinde … karar verildi"
    biçiminde "karar verildi"ye en yakın tarih alınır; aynı "karar verildi"den sonra gelen tarih (kâtip
    damgası, yazım tarihi) yok sayılır. Hüküm cümlesinde tarih yoksa "karar verildi. TARİH" biçimi
    kullanılır. "karar verildiği", "karar verilmiştir" gibi olay anlatımları sayılmaz."""
    t = metin or ""
    m = _SERH.search(t)
    if m:
        t = t[:m.start()]
    k1 = None
    for m in _K1.finditer(t):
        icte = list(_TARIHTE.finditer(m.group(0)))
        k1 = (m.end(), _tarih(icte[-1].groups()[:3]))
    k2 = None
    for m in _K2.finditer(t):
        k2 = (m.start(), _tarih(m.groups()[-3:]))
    if k1 and (not k2 or k2[0] < k1[0]):
        return k1[1]
    return k2[1] if k2 else None


# metnin kendisinin "karar tarihi" diye verdiği tarihler (BAM/ilk derece başlığı); yazım tarihi değil
_ETIKET = re.compile(r"(?<!GEREKÇELİ )(?<!Gerekçeli )(?:İSTİNAF\s+)?KARAR(?:IN|ININ)?\s+(?:VERİLDİĞİ\s+)?TARİH(?:İ)?"
                     r"\s*:\s*" + _T, re.I)
# BAM başlığında alt mahkemenin bloğu: "İNCELENEN KARARIN MAHKEMESİ : … TARİHİ : … NUMARASI : …"
_INCELENEN = re.compile(r"İNCELENEN\s+KARARIN.{0,400}?NUMARASI", re.S)


def etiketli_tarihler(metin):
    """Metnin kendisinin "KARAR TARİHİ :" / "İSTİNAF KARAR TARİHİ :" etiketiyle verdiği tarihler. İki nokta
    şarttır (düzyazıdaki "karar tarihi 12.12.2017" sayılmaz); gerekçeli karar (yazım) tarihi ve alt mahkemenin
    "İNCELENEN KARARIN … NUMARASI" bloğu sayılmaz."""
    t = _INCELENEN.sub(" ", metin or "")
    return {x for x in (_tarih(m.groups()[-3:]) for m in _ETIKET.finditer(t)) if x}


def sinifla(kunye, hukum, etiket=()):
    """Künye tarihi ile hüküm tarihini karşılaştırır: uyusuyor, etiketli (metin künye tarihini "karar tarihi"
    diye veriyor; BAM'de sondaki tarih yazım/imza tarihi), yazim_farki, uzak_tarih (bir yıldan uzak: çift
    künye değil, büyük olasılıkla başlıksız şerh ya da alıntıdan çıkarılmış tarih) ya da farkli."""
    if hukum == kunye:
        return "uyusuyor"
    if kunye in etiket:
        return "etiketli"
    if yazim_farki_mi(kunye, hukum):
        return "yazim_farki"
    if abs((datetime.date.fromisoformat(hukum) - datetime.date.fromisoformat(kunye)).days) > UZAK_GUN:
        return "uzak_tarih"
    return "farkli"


def yazim_farki_mi(kunye, hukum):
    """Büyük olasılıkla yazım hatası: yalnız yıl (±1), yalnız ay farklı ya da gün ile ay yer değiştirmiş."""
    a, b = datetime.date.fromisoformat(kunye), datetime.date.fromisoformat(hukum)
    return (((a.month, a.day) == (b.month, b.day) and abs(a.year - b.year) == 1)
            or (a.year, a.day) == (b.year, b.day) or (a.year, a.day, a.month) == (b.year, b.month, b.day))


def duz_metin(t):
    return " ".join(satirli_metin(t).split())


def satirli_metin(t):
    """HTML'den satır yapısı korunarak düz metin (şerh başlığı satır başında aranır)."""
    t = re.sub(r"(?i)<\s*(?:br|/p|/div|/tr|/h[1-6]|/li)\s*/?>", "\n", t or "")
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return "\n".join(" ".join(x.split()) for x in t.split("\n"))


_IC_BASLIK = re.compile(r"Esas\s*No\s*:?\s*(\d{4}/\d+)\s*Karar\s*No\s*:?\s*(\d{4}/\d+)", re.I)


def ic_baslik_kunye(t):
    """'İçtihat Metni'nden sonraki iç başlıktaki E./K. (Danıştay: "Esas No : … Karar No : …") ya da None."""
    i = t.find("İçtihat Metni")
    m = _IC_BASLIK.search(t[i:i + 800]) if i >= 0 else None
    return f"{m[1]} E., {m[2]} K." if m else None


def govde(t):
    """Künye başlığı dışındaki metin: ilk 700 karakterdeki sayılar maskelenir, boşluklar sadeleşir.
    DuckDB tarafındaki GOVDE_SQL ile aynı tanım (ham metin üzerinde)."""
    t = t or ""
    return " ".join((re.sub(r"[0-9]+", "#", t[:700]) + t[700:]).split())


GOVDE_SQL = ("md5(regexp_replace(regexp_replace(left(text, 700), '[0-9]+', '#', 'g') || substr(text, 701), "
             "'\\s+', ' ', 'g'))")


def tarih_tr(iso):
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y}"


# ----------------------------------------------------------------------------- tara

def _parquet(veri, src):
    files = sorted(str(p).replace("\\", "/") for p in (Path(veri) / "data" / src).glob("*.parquet"))
    if not files:
        raise SystemExit(f"{src}: parquet yok ({veri})")
    return "[" + ",".join(f"'{x}'" for x in files) + "]"


def tara(a):
    import duckdb
    from bedesten_eslestir import KAYNAK
    baglantilar = BB.baglantilari_oku(str(ROOT))
    belge_kayit = defaultdict(list)
    for i, u in baglantilar.items():
        belge_kayit[u.rsplit("/", 1)[1]].append(i)
    con = duckdb.connect(a.db)
    con.execute(f"SET threads={a.threads}; SET memory_limit='{a.bellek}'; SET preserve_insertion_order=false")
    if a.yeniden or not con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name='belge'").fetchone()[0]:
        con.execute("DROP TABLE IF EXISTS belge")
        con.execute("CREATE TABLE belge AS " + " UNION ALL ".join(
            f"SELECT source, document_id, court, esas_no, karar_no, karar_tarihi, {GOVDE_SQL} AS govde "
            f"FROM read_parquet({_parquet(a.veri, s)})" for s in KAYNAKLAR))
        print("belge:", con.execute("SELECT count(*) FROM belge").fetchone()[0], flush=True)
    con.execute("CREATE OR REPLACE TEMP TABLE bagli(document_id VARCHAR)")
    con.executemany("INSERT INTO bagli VALUES (?)", [(d,) for d in sorted(belge_kayit)])
    hukum = {}
    for s in KAYNAKLAR:
        cur = con.cursor()
        cur.execute(f"SELECT p.document_id, p.text FROM read_parquet({_parquet(a.veri, s)}) p SEMI JOIN bagli USING(document_id)")
        while rows := cur.fetchmany(20000):
            for d, t in rows:
                hukum[d] = (hukum_tarihi(t), etiketli_tarihler(t))
        print("hüküm tarihi:", s, len(hukum), flush=True)
    bilgi = {r[1]: r for r in con.execute(
        "SELECT b.source, b.document_id, b.court, b.esas_no, b.karar_no, b.karar_tarihi, b.govde "
        "FROM belge b SEMI JOIN bagli USING(document_id)").fetchall()}
    say = Counter(veri_setinde_yok=len(set(belge_kayit) - set(bilgi)))
    farkli = []
    for d, r in bilgi.items():
        h, etiket = hukum.get(d) or (None, set())
        if not h:
            say["hukum_tarihi_yok"] += 1
        elif not r[5]:
            say["kunye_tarihi_yok"] += 1
        else:
            sn = sinifla(r[5], h, etiket)
            if sn == "farkli" or sn == "yazim_farki":
                farkli.append((r, h))
            else:
                say[sn] += 1
    con.execute("CREATE OR REPLACE TEMP TABLE f(document_id VARCHAR, govde VARCHAR)")
    con.executemany("INSERT INTO f VALUES (?,?)", [(r[1], r[6]) for r, _ in farkli])
    ikizler = defaultdict(list)
    for d, *x in con.execute("SELECT f.document_id, b.document_id, b.court, b.esas_no, b.karar_no, b.karar_tarihi "
                             "FROM f JOIN belge b ON b.govde = f.govde AND b.document_id <> f.document_id").fetchall():
        ikizler[d].append(x)
    bugun = a.tarih or datetime.date.today().isoformat()
    satirlar = []
    for r, h in sorted(farkli, key=lambda x: x[0][1]):
        sahip = sorted(x for x in ikizler.get(r[1], []) if x[1] == r[2] and x[3] != r[4] and x[4] == h)
        sinif = "ikiz_dogrulandi" if len(sahip) == 1 else ("yazim_farki" if yazim_farki_mi(r[5], h) else "supheli")
        say[sinif] += 1
        for i in sorted(belge_kayit[r[1]]):
            o = {"id": i, "bedesten_document_id": r[1], "sinif": sinif, "mahkeme": r[2],
                 "bedesten_kunye": f"{r[3]} E., {r[4]} K.", "kunye_tarihi": r[5], "hukum_tarihi": h}
            if sinif == "ikiz_dogrulandi":
                x = sahip[0]
                o.update(ikiz_document_id=x[0], ikiz_kunye=f"{x[2]} E., {x[3]} K.", ikiz_tarihi=x[4])
            elif len(sahip) > 1:
                o["ikiz_adaylari"] = [x[0] for x in sahip]
            o.update(kaynak=KAYNAK, kontrol=f"{bugun} veri seti")
            satirlar.append(o)
    yol = ROOT / DENETIM
    yol.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in satirlar), encoding="utf-8")
    print(json.dumps(dict(say), ensure_ascii=False), f"-> {DENETIM} ({len(satirlar)} kayıt)")


# ----------------------------------------------------------------------------- canlı teyit

def denetimi_oku(kok=ROOT):
    p = Path(kok) / DENETIM
    if not p.exists():
        return []
    out, gorulen = [], set()
    for no, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        o = json.loads(line)
        if o.get("id") in gorulen:
            raise ValueError(f"{p}:{no}: {o.get('id')} iki kez")
        gorulen.add(o.get("id"))
        if o.get("sinif") not in SINIFLAR or not o.get("id") or not re.fullmatch(r"\d{5,12}", o.get("bedesten_document_id", "")):
            raise ValueError(f"{p}:{no}: geçersiz satır")
        for k in ("kunye_tarihi", "hukum_tarihi"):
            datetime.date.fromisoformat(o[k])
        out.append(o)
    return out


def _baslik_kunye(t):
    """Canlı metnin başlığındaki E./K. ("3. Hukuk Dairesi 2024/2036 E. , 2025/1035 K.", BAM'de
    "Esas-Karar No: 2025/197 - 2025/547" ya da "ESAS NO : … KARAR NO : …") ya da None."""
    m = re.search(r"(\d{4}/\d+)\s*E\.?\s*,\s*(\d{4}/\d+)\s*K\.", t[:400])
    if m:
        return f"{m[1]} E., {m[2]} K."
    m = re.search(r"Esas\s*-\s*Karar\s*No\s*:?\s*(\d{4}/\d+)\s*-\s*(\d{4}/\d+)", t[:600], re.I)
    if m:
        return f"{m[1]} E., {m[2]} K."
    bas = t[:t.find("İNCELENEN")] if "İNCELENEN" in t[:1500] else t[:600]   # alt mahkemenin numaraları sayılmaz
    e = re.search(r"(?:ESAS|DOSYA)\s*NO\s*:?\s*(\d{4}/\d+)", bas, re.I)
    k = re.search(r"(?<![-\w])KARAR\s*NO\s*:?\s*(\d{4}/\d+)", bas, re.I)
    return f"{e[1]} E., {k[1]} K." if e and k else None


def canli(a):
    from bedesten_eslestir import Canli, GunlukTavanDoldu
    istemci = Canli(a.durum, aralik=a.aralik, gunluk_tavan=a.gunluk_tavan)
    kaldirilan = {o["id"]: o for o in BB.kaldirilanlari_oku(str(ROOT))}
    bekleyen = defaultdict(list)
    for o in denetimi_oku():
        if o["sinif"] == "ikiz_dogrulandi" and o["id"] not in kaldirilan:
            bekleyen[(o["bedesten_document_id"], o["ikiz_document_id"])].append(o)
    print(f"canlı teyit: {len(bekleyen)} belge çifti, {sum(map(len, bekleyen.values()))} kayıt", flush=True)
    metin = {}

    def al(doc):
        if doc not in metin:
            t = istemci.yerel_metin(doc)
            if t is None:
                t, hata = istemci.getir(doc)
                if t is None:
                    raise RuntimeError(f"{doc}: {hata}")
                istemci.metin_db.execute("INSERT OR REPLACE INTO metin VALUES (?,?)", (doc, t))
                istemci.metin_db.commit()
            metin[doc] = satirli_metin(t)
        return metin[doc]

    eklenen, ret = [], []
    bugun = datetime.date.today().isoformat()
    for (doc, ikiz), kayitlar in sorted(bekleyen.items()):
        o = kayitlar[0]
        try:
            st, sti = al(doc), al(ikiz)
            t, ti = " ".join(st.split()), " ".join(sti.split())
        except GunlukTavanDoldu:
            print("günlük tavan doldu; kalanlar sonraki çalıştırmaya", flush=True)
            break
        except RuntimeError as e:
            ret.append((doc, str(e)))
            continue
        sorun = []
        bt, bti = _baslik_kunye(t), _baslik_kunye(ti)
        # belgenin canlı başlığı kendi künyesini ya da doğrudan ikizin künyesini gösterebilir (BAM'de belge
        # başlığıyla birlikte kopyalanmış olabilir); ikizin başlığı ikizin künyesi olmalı
        tam_kopya = bt is not None and bt == o["ikiz_kunye"]
        if not tam_kopya and govde(t) != govde(ti):
            sorun.append("govde_farkli")
        if tam_kopya and t != ti:
            sorun.append("baslik_ikizde_metin_farkli")
        if bt not in (None, o["bedesten_kunye"], o["ikiz_kunye"]):
            sorun.append(f"baslik {bt}")
        if bti not in (None, o["ikiz_kunye"]):
            sorun.append(f"ikiz_baslik {bti}")
        # metnin iç başlığı (Bedesten öneki değil) belgenin KENDİ numarasını taşıyorsa ayrı bir karar belgesidir
        # (ör. Danıştay'da aynı gerekçeyle ayrı dosyalar): tarih farkı tek başına kaldırmaya yetmez
        ic = ic_baslik_kunye(t)
        if ic is not None and ic == o["bedesten_kunye"] and ic != o["ikiz_kunye"]:
            sorun.append(f"ic_baslik_kendi_numarasi {ic}")
        if hukum_tarihi(st) != o["hukum_tarihi"] or hukum_tarihi(sti) != o["ikiz_tarihi"]:
            sorun.append(f"hukum {hukum_tarihi(st)}/{hukum_tarihi(sti)}")
        if sorun:
            ret.append((doc, ", ".join(sorun)))
            continue
        for k in kayitlar:
            eklenen.append({
                "id": k["id"], "bedesten_document_id": doc, "neden": "bedesten_cift_kunye", "ikiz_document_id": ikiz,
                "aciklama": (f"Bedesten aynı metni {k['bedesten_kunye']} ({doc}; künye tarihi {tarih_tr(k['kunye_tarihi'])}) ve "
                             f"{k['ikiz_kunye']} ({ikiz}; künye tarihi {tarih_tr(k['ikiz_tarihi'])}) künyeleriyle yayımlıyor; "
                             f"hüküm cümlesindeki tarih ({tarih_tr(k['hukum_tarihi'])}) yalnız {k['ikiz_kunye']} ile uyuşuyor"
                             + (f"; {doc} belgesinin canlı başlığı da {k['ikiz_kunye']} gösteriyor" if tam_kopya else "")
                             + ". Künye derleyenindir, değiştirilmedi."),
                "kaynak": DENETIM, "kontrol": f"{bugun} Bedesten getDocumentContent, iki belge"})
    if eklenen and not a.kuru:
        kyol = ROOT / BB.KALDIRILAN
        if kyol.exists() and kyol.stat().st_size and not kyol.read_bytes().endswith(b"\n"):
            raise SystemExit(f"{BB.KALDIRILAN} satır sonuyla bitmiyor")
        with open(kyol, "a", encoding="utf-8") as f:
            for e in eklenen:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
    for doc, s in ret:
        print(f"  teyit edilmedi: {doc}: {s}")
    print(f"kaldirilan.jsonl'ye {'eklenecek' if a.kuru else 'eklenen'}: {len(eklenen)} kayıt; teyit edilmeyen: {len(ret)} belge")


# ----------------------------------------------------------------------------- denetle

def cift_listesi(kok=ROOT):
    p = Path(kok) / CIFT_LISTESI
    if not p.exists():
        return []
    with open(p, encoding="utf-8") as f:
        return [r for r in csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t")]


def denetle(kok=ROOT):
    """(1) tarih_denetimi.jsonl geçerli ve yalnız bağlantılı kayıtları anıyor; (2) teyit edilip kaldırılan
    kayıtlar bağlantı taşımıyor; (3) topluluk çift künye listesindeki yanlış künyelerin hiçbiri bağlantı taşımıyor."""
    kok = Path(kok)
    hatalar = []
    baglantilar = BB.baglantilari_oku(str(kok))
    kaldirilan = {o["id"] for o in BB.kaldirilanlari_oku(str(kok))}
    for o in denetimi_oku(kok):
        url = baglantilar.get(o["id"])
        if url is None and o["id"] not in kaldirilan:
            hatalar.append(f"{DENETIM}: {o['id']} bağlantılı değil")
        elif url and not url.endswith("/" + o["bedesten_document_id"]):
            hatalar.append(f"{DENETIM}: {o['id']} başka belgeye bağlı")
    # topluluk listesi: anahtar (tür|birim|k<karar>) + künyede esas yazıyorsa esas
    yanlis = {}
    for r in cift_listesi(kok):
        yanlis[(r["anahtar_birim"], r["yanlis_karar"])] = r
    for tsv in sorted((kok / "dizin" / "kararlar").glob("*.tsv")):
        with open(tsv, encoding="utf-8") as f:
            for c in csv.DictReader(f, delimiter="\t"):
                p = c["anahtar"].split("|")
                if len(p) != 3:
                    continue
                r = yanlis.get(("|".join(p[:2]), p[2][1:]))
                if r and (not c["esas"] or c["esas"] == r["yanlis_esas"]) and c["id"] in baglantilar:
                    hatalar.append(f"{c['id']}: {c['kunye']} topluluk listesinde yanlış künye (çift {r['no']}); bağlantı taşıyor")
    return hatalar


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    alt = ap.add_subparsers(dest="komut", required=True)
    t = alt.add_parser("tara")
    t.add_argument("--veri", required=True)
    t.add_argument("--db", required=True)
    t.add_argument("--threads", type=int, default=4)
    t.add_argument("--bellek", default="6GB")
    t.add_argument("--yeniden", action="store_true", help="belge tablosunu yeniden kur")
    t.add_argument("--tarih", help="kontrol tarihi (varsayılan bugün)")
    c = alt.add_parser("canli")
    c.add_argument("--durum", required=True)
    c.add_argument("--aralik", type=float, default=16)
    c.add_argument("--gunluk-tavan", type=int, default=1000)
    c.add_argument("--kuru", action="store_true", help="kaldirilan.jsonl'ye yazma")
    alt.add_parser("denetle")
    a = ap.parse_args()
    if a.komut == "tara":
        tara(a)
    elif a.komut == "canli":
        canli(a)
    else:
        h = denetle()
        print("\n".join(h[:50]) or "TAMAM")
        sys.exit(1 if h else 0)


if __name__ == "__main__":
    main()
