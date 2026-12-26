#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Karar derlemelerinde Türkçe harfe duyarsız, tekrarları birleştiren arama.

Kullanım:
  python3 araclar/ara.py [-d KOD] [-m MAHKEME] [-y YIL-YIL] [-b] [-e] [-n 20] [-c] TERİM...

  TERİM      Aranan sözcük. Tırnak içindeki bağımsız değişken öbektir ("icra inkar tazminati").
             Bir kararın eşleşmesi için BÜTÜN terimlerin o kararın alıntısında geçmesi gerekir.
             Büyük/küçük harf ve Türkçe harfler (ç ğ ı İ ö ş ü â î û) ayırt edilmez.
  -d KOD     Yalnız kodu bu parçayı içeren derlemeler (ör. kira, arabuluculuk, itiraz). Virgülle birden çok
             kod yazılabilir; =KOD tam eşleşme ister (-d "=cisg-c1,=faiz-c14").
  -m MAHKEME Mahkeme/daire süzgeci (ör. "3. HD", "3. Hukuk Dairesi", hgk, ibk, "istanbul bam", danistay, aym).
  -y YIL     Yıl süzgeci: 2020-2026, 2020- , ya da tek yıl 2021. Yılı bilinmeyen künyeler elenir.
  -b         Yalnız başlıklarda ara: künye + konu yolu (alıntı metninde değil). Karar numarası tam eşleşir;
             "3.HD 2018/6854", "Yargıtay 3. Hukuk Dairesi K. 2018/6854" gibi yazılışlar da bulunur; E. ve K.
             işareti yazıldıysa ona uyulur. Künyede yazmayan esas no ve tarih yok sayılır. Numaralı terim alıntılarda yoksa bu arama kendiliğinden yapılır.
  -e         Eski sürümleri de göster (varsayılan: gösterilmez, yalnız kaç eşleşme olduğu bildirilir).
  -n N       En çok N sonuç göster (varsayılan 20).
  -c         Yalnız sayılar: derleme ve konu dizini başına eşleşme sayısı.

Çıktı (yıla göre yeniden eskiye, sonra dosya yoluna göre):
  <dosya>:<satır>  <künye>
    konu: <konu yolu>
    …<önceki 120 karakter>«eşleşme»<sonraki 120 karakter>…      (-b ile yazılmaz)
    (+3 aynı alıntı, 2 farklı künye: <künye> <dosya:satır>, …)   başka künye/konu altında da varsa
Son satır her zaman: N eşleşme, M gösterildi (K farklı alıntı)
Çıkış kodu: 0 eşleşme varsa, 1 yoksa, 2 kullanım hatasında.

Metinler derleyenin (Av. Hakan Dimdik) seçtiği alıntılardır; kararın tamamı değildir.
Yalnız Python 3 standart kitaplığı; kendi dizin dosyası yoktur. `rg` (ripgrep) kuruluysa
dosyalar onunla ön elemeden geçirilir, yoksa md/ baştan sona taranır.
"""

import copy
import difflib
import functools
import hashlib
import multiprocessing
import os
import re
import shutil
import subprocess
import sys
import unicodedata

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = "md"
KARAR_TSV = os.path.join("dizin", "kararlar")
BAGLAM = 120          # eşleşmenin iki yanında gösterilen karakter
ES_LISTE = 5          # "aynı alıntı" satırında en çok kaç konum yazılır
COK_DOSYA = 400       # bundan çok aday dosya varsa arama işlemcilere bölünür
KONU_NOTU = "(konu notu, karar değildir)"

# yapi.py ile aynı katlama (F)
_KATLA = str.maketrans({
    "ç": "c", "ğ": "g", "ı": "i", "İ": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u",
    "Ç": "c", "Ğ": "g", "I": "i", "Ö": "o", "Ş": "s", "Ü": "u", "Â": "a", "Î": "i", "Û": "u",
    "’": "'", "‘": "'", "ʼ": "'"})

# rg ön elemesi için: katlanmış harf -> o harfe katlanan bütün yazılışlar
_SINIF = {
    "i": "[iİıIîÎ]", "a": "[aAâÂ]", "u": "[uUüÜûÛ]", "c": "[cCçÇ]", "g": "[gGğĞ]",
    "o": "[oOöÖ]", "s": "[sSşŞ]", "'": "['’‘ʼ]",
}
_RG_OZEL = set("\\.+*?()|[]{}^$#&-~")


def F(s):
    """Katlama: Türkçe harfleri sadeleştir, küçült, boşlukları teke indir."""
    return " ".join(s.translate(_KATLA).lower().split())


_DEGISIM = (("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u"), ("â", "a"), ("î", "i"),
            ("û", "u"), ("’", "'"), ("‘", "'"), ("ʼ", "'"))


def katla_esit(s):
    """F'nin harf eşlemesi, uzunluğu ve satır yapısını koruyarak (konumlar özgün metinle aynı kalır).
    str.translate'ten birkaç kat hızlıdır; sonuç aynıdır."""
    f = s.replace("I", "ı").replace("İ", "i").lower()
    for a, b in _DEGISIM:
        if a in f:
            f = f.replace(a, b)
    if len(f) != len(s):          # küçültünce uzunluğu değişen ender harfler
        f = "".join((c.translate(_KATLA).lower() or c)[0] for c in s)
    return f


_MD_KACIS = re.compile(r"\\([!-/:-@\[-`{-~])")


def duz(s):
    """Yalnız eşleme ve kesit için: Markdown kaçışları (`2\\.` -> `2.`) ve kalın işaretleri (`**`) atılır."""
    if "**" in s:
        s = s.replace("**", "")
    return _MD_KACIS.sub(r"\1", s) if "\\" in s else s


def norm(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def sha16(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


def binlik(n):
    return f"{n:,}".replace(",", ".")


# ----------------------------------------------------------------------------- bağımsız değişkenler

class Secenek:
    d = None
    m = None
    y = None
    b = False
    e = False
    n = 20
    c = False
    terimler = ()
    ham = ()              # KunyeTerimi'ne çevrilmemiş terimler
    mahkemesiz = False    # ipucu için: künyede merci aranmaz


def kullanim_hatasi(ileti):
    sys.stderr.write("hata: " + ileti + "\n"
                     "kullanım: python3 araclar/ara.py [-d KOD] [-m MAHKEME] [-y 2020-2026] [-b] [-e] [-n 20] [-c] "
                     "TERİM...\n"
                     "ayrıntı: python3 araclar/ara.py -h\n")
    sys.exit(2)


def terim_coz(x):
    """Katlanmış terim; terimi saran tırnaklar ve sondaki * (joker sanılan) atılır."""
    x = F(duz(x)).rstrip("*").strip()
    for a, b in (('"', '"'), ("'", "'"), ("“", "”"), ("«", "»"), ("„", "”")):
        if len(x) > 2 and x[0] == a and x[-1] == b:
            x = x[1:-1].strip()
    return x


def sik(s):
    return re.sub(r"[^a-z0-9|]", "", s)


# uzun mahkeme adı -> künyelerdeki kısaltma (katlanmış metinde)
_KISALTMA = [(re.compile(a), b) for a, b in (
    (r"\bictiha[dt]\w* birlestirme( (buyuk|hukuk|ceza))?( genel)?( kurulu\w*)?\b", "ibk"), (r"\byibk\b", "yargitay ibk"),
    (r"\bhukuk genel kurulu\w*", "hgk"), (r"\bceza genel kurulu\w*", "cgk"), (r"\by(hgk|cgk)\b", r"yargitay \1"),
    (r"\bhukuk daireleri baskanlar kurulu\w*", "hdbk"),
    (r"\bidar[ei] dava daireleri( kurulu\w*)?", "iddk"), (r"\bvergi dava daireleri( kurulu\w*)?", "vddk"),
    (r"\b(\d+)\s*\.?\s*hukuk dairesi\w*", r"\1. hd"), (r"\b(\d+)\s*\.?\s*ceza dairesi\w*", r"\1. cd"),
    (r"\b(\d+)\s*\.?\s*daire(si\w*)?\b", r"\1. d"),
    (r"\bbolge adliye mahkemesi\w*|\bistinaf( mahkemesi\w*)?\b", "bam"), (r"\banayasa mahkemesi\w*", "aym"),
    (r"^(?!yargitay\b|danistay\b|y\b|d\b)([a-z]+) (\d+)\s*\.?\s*([hc]d)\b", r"\1 bam \2. \3"))]
# yalnız ayrıştırılmış mahkeme/dairede aranır; künyenin tamamında ("Raymond" içinde "aym") değil
_KISA_ADLAR = {"aym", "hgk", "cgk", "ibk", "bam", "iddk", "vddk", "hdbk", "yargitay", "danistay"}


def mahkeme_kisalt(s):
    for desen, kisa in _KISALTMA:
        s = desen.sub(kisa, s)
    return s


_NO = r"\d{4}/\d+"
_TARIH = r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b"
_DAIRELI_ESAS = re.compile(r"\b(\d{4}/)(?:\(\d+\)|\d+)+-(\d+)")            # 2017/3-111, 2017/(7)22-111 -> 2017/111
_DOLGU = re.compile(r"^\s*t\s*\.?\s*c\s*\.?(?=\s)|'[a-z]+|\bbasvuru\w*|\bb\s*\.(?=\s*no\b)|\bilam\w*|\bkarar[a-z]+|\btarih\b")
_KUNYE_PARCA = re.compile(rf"(?P<no>{_NO})|(?P<tarih>{_TARIH})|\b(?P<im>esas|karar|e|k|t)\b\.?"
                          r"|\b(?P<at>sayili|tarihli|no|nolu|numarali|ve)\b\.?")


def tarihler(s):
    return [f"{int(g):02d}.{int(a):02d}.{y}" for g, a, y in re.findall(_TARIH, s)]


class KunyeTerimi:
    """-b için numaralı terim: karar numaraları zorunlu, künyede yazmıyorsa esas no ve tarih yok sayılır."""

    def __init__(self, terim, mahkemesiz=False):
        self.terim = terim
        self.tarih = tarihler(terim)
        im, onde, bekleyen = "", None, None      # im önde mi ("K. 2018/1") arkada mı ("2018/1 K.")
        kalan, son = [], 0
        nolar = []
        sade = _DOLGU.sub(" ", _DAIRELI_ESAS.sub(r"\1\2", terim))
        for m in _KUNYE_PARCA.finditer(sade):
            kalan.append(sade[son:m.start()])
            son = m.end()
            if m["im"]:
                if m["im"] == "t":               # tarih işareti; E./K. sırasını belirlemez
                    continue
                if onde is None:
                    onde = bekleyen is None
                im = m["im"][0]
                if not onde and bekleyen is not None:
                    nolar[bekleyen][1] = im
                    bekleyen = None
            elif m["no"]:
                nolar.append([m["no"], im if onde else ""])
                bekleyen, im = len(nolar) - 1, ""
        kalan.append(sade[son:])
        self.esas = [n for n, i in nolar if i == "e"]
        self.zorunlu = [(n, i) for n, i in nolar if i != "e"]
        self.yalniz_esas = not self.zorunlu
        if self.yalniz_esas:
            self.zorunlu, self.esas = [(n, "e") for n in self.esas], []
        kalan = " ".join(" ".join(kalan).split())
        self.mahkeme = [] if mahkemesiz else \
            [x for x in dict.fromkeys((sik(kalan), sik(mahkeme_kisalt(kalan)))) if x]
        self.sozcukler = [n for n, _ in self.zorunlu]
        self.duz = re.compile((r"(?<!\d)" if terim[0].isdigit() else "") + re.escape(terim)
                              + (r"(?!\d)" if terim[-1].isdigit() else ""))

    def uyar(self, kunye, baslik):
        """kunye ve baslik (künye › konu) katlanmıştır. -> (uyuyor mu, künyede olmadığı için atlanan bilgi)"""
        if self.duz.search(baslik):
            return True, []
        nolar = re.findall(rf"({_NO})(?!\d)\s*(?:([ek])\b)?", kunye)
        for n, im in self.zorunlu:                # künyede öteki işaretle yazılmış aynı numara başka bir karardır
            if not any(n == x and (not im or not i or im == i) for x, i in nolar):
                return False, []
        if self.mahkeme:
            alan = {sik(kunye), sik(mahkeme_kisalt(kunye))}
            if not any(basta_rakam(m).search(a) for m in self.mahkeme for a in alan):
                return False, []
        atlanan = []
        for istenen, var in ((self.esas, [n for n, i in nolar if i == "e"]), (self.tarih, tarihler(kunye))):
            if istenen and var and not set(istenen) & set(var):
                return False, []
            if istenen and not var:
                atlanan += istenen
        return True, atlanan


@functools.lru_cache(maxsize=None)
def basta_rakam(m):
    return re.compile((r"(?<!\d)" if m[0].isdigit() else "") + re.escape(m) + (r"(?!\d)" if m[-1].isdigit() else ""))


def secenekleri_oku(argv):
    s = Secenek()
    terimler = []
    i, yalniz_terim = 0, False
    while i < len(argv):
        a = argv[i]
        i += 1
        if yalniz_terim or not a.startswith("-") or a == "-":
            terimler.append(a)
            continue
        if a == "--":
            yalniz_terim = True
            continue
        if a in ("-h", "--help", "--yardim"):
            sys.stdout.write(__doc__.lstrip("\n"))
            sys.exit(0)
        if a.startswith("--"):
            kullanim_hatasi(f"bilinmeyen seçenek: {a}")
        harfler = a[1:]
        j = 0
        while j < len(harfler):
            h = harfler[j]
            j += 1
            if h in "bce":
                setattr(s, h, True)
            elif h in "dmyn":
                deger = harfler[j:]
                j = len(harfler)
                if not deger:
                    if i >= len(argv):
                        kullanim_hatasi(f"-{h} bir değer ister")
                    deger = argv[i]
                    i += 1
                setattr(s, h, deger)
            else:
                kullanim_hatasi(f"bilinmeyen seçenek: -{h}")
    try:
        s.n = int(s.n)
        if s.n < 0:
            raise ValueError
    except ValueError:
        kullanim_hatasi("-n negatif olmayan bir tam sayı ister")
    if s.y is not None:
        m = re.fullmatch(r"\s*(\d{4})?\s*(?:(-)\s*(\d{4})?)?\s*", s.y)
        if not m or not (m.group(1) or m.group(3)):
            kullanim_hatasi("-y biçimi: 2020-2026, 2020- ya da 2021")
        alt = int(m.group(1)) if m.group(1) else 0
        ust = int(m.group(3)) if m.group(3) else (9999 if m.group(2) else alt)
        if alt > ust:
            alt, ust = ust, alt
        s.y = (alt, ust)
    if s.m is not None:
        s.m_yazilan = s.m
        s.m = list(dict.fromkeys((sik(F(s.m)), sik(mahkeme_kisalt(F(s.m))))))
        if not s.m[0].replace("|", ""):
            kullanim_hatasi("-m boş olamaz")
    if s.d is not None:
        s.d = [x for x in (re.sub(r"[ _]+", "-", F(x)) for x in s.d.split(",")) if x.strip("=")]
        if not s.d:
            kullanim_hatasi("-d boş olamaz")
    s.terimler = [t for t in (terim_coz(x) for x in terimler) if t]
    s.ham = s.terimler
    if not s.terimler:
        kullanim_hatasi("en az bir arama terimi gerekir")
    return s


# ----------------------------------------------------------------------------- aday dosyalar

DEFTER = set()        # derlemeler.tsv'deki bütün kodlar (indirilmemiş olanlar dahil); eski_surumler() doldurur


def indirilmemis(p, hepsi):
    """-d parçasına uyan ama md/ altında bulunmayan kodlar (kısmi klon)."""
    return sorted(k for k in DEFTER - set(hepsi) if (k == p[1:] if p.startswith("=") else p in k))


def indir_notu(eksik):
    ad = " ".join("md/" + k for k in eksik[:4]) + (" …" if len(eksik) > 4 else "")
    return f"indirilmemiş (kısmi klon). İndirmek için: git sparse-checkout add {ad}"


def eski_surumler():
    """derlemeler.tsv: eski sürüm kodu -> güncelinin (ilk cildinin) kodu. Dosya yoksa boş."""
    try:
        with open(os.path.join(KOK, "derlemeler.tsv"), encoding="utf-8") as f:
            sat = [x.rstrip("\r\n").split("\t") for x in f if x.strip()]
        i, j, k = (sat[0].index(a) for a in ("kod", "durum", "yerine"))
    except (OSError, ValueError, IndexError):
        return {}
    DEFTER.update(x[i] for x in sat[1:])
    return {x[i]: x[k] for x in sat[1:] if len(x) > max(i, j, k) and x[j] == "eski-surum"}


def kodlar(d):
    kok = os.path.join(KOK, MD)
    if not os.path.isdir(kok):
        sys.stderr.write(f"hata: {MD}/ dizini yok ({KOK}); depo eksik indirilmiş olabilir. Kısmi klonda: "
                         "git sparse-checkout add md/<kod>\n")
        sys.exit(2)
    hepsi = sorted(x for x in os.listdir(kok) if os.path.isdir(os.path.join(kok, x)))
    if d is None:
        if DEFTER - set(hepsi):
            sys.stderr.write(f"not: kısmi klon; {len(DEFTER)} derlemeden yalnız indirilmiş {len(hepsi)} tanesinde "
                             "arandı. Eklemek için: git sparse-checkout add md/<kod>\n")
        return hepsi
    secili = set()
    for p in d:
        bulunan = [k for k in hepsi if (k == p[1:] if p.startswith("=") else p in k)]
        eksik = indirilmemis(p, hepsi)
        if eksik:
            sys.stderr.write(f"{'not' if bulunan else 'hata'}: -d {p}: {', '.join(eksik[:4])}"
                             f"{' …' if len(eksik) > 4 else ''} ({len(eksik)} derleme) {indir_notu(eksik)}\n")
            if not bulunan:
                sys.exit(2)
        if not bulunan:
            p = p.lstrip("=")
            yakin = [k for k in hepsi if p in k or any(len(x) > 3 and x in k for x in p.split("-"))]
            yakin = (difflib.get_close_matches(p, hepsi, 5, 0.6) + yakin)
            yakin = list(dict.fromkeys(yakin))[:5]
            sys.stderr.write(f"hata: -d {p}: böyle bir derleme kodu yok."
                             + (f" Yakın kodlar: {', '.join(yakin)}." if yakin else "")
                             + " Kodların listesi: dizin/derlemeler.md\n")
            sys.exit(2)
        secili.update(bulunan)
    return sorted(secili)


def rg_deseni(sozcuk):
    # Markdown'da noktalama kaçışlı olabilir (`2\\.`): önünde isteğe bağlı ters eğik çizgi
    # kalın işareti sözcüğün içine düşebilir (`şirket**in`)
    return r"(?:\*\*)?".join(_SINIF[c] if c in _SINIF and c.isalnum() else c if c.isalnum() or ord(c) > 127
                   else "\\\\?" + (_SINIF.get(c) or ("\\" + c if c in _RG_OZEL else c)) for c in sozcuk)


def rg_ile(kod_listesi, sozcuk):
    """rg varsa sözcüğü içeren dosyalar; rg yoksa ya da hata verirse None."""
    rg = shutil.which("rg")
    if not rg:
        return None
    # Öbekte satır sonu (yumuşak kırma) araya girebilir; bu yüzden öbek değil, en uzun sözcük aranır.
    komut = [rg, "--no-config", "--no-ignore", "--no-messages", "-l", "-i", "-g", "*.md",
             "-g", "!00-icindekiler*", "-e", rg_deseni(sozcuk), "--"]
    komut += [MD + "/" + k for k in kod_listesi]
    try:
        p = subprocess.run(komut, cwd=KOK, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    if p.returncode not in (0, 1):
        return None
    return [x.replace(os.sep, "/") for x in p.stdout.decode("utf-8", "replace").splitlines() if x]


def yuru(kod_listesi):
    cikti = []
    for k in kod_listesi:
        for kok, dizinler, dosyalar in os.walk(os.path.join(KOK, MD, k)):
            dizinler.sort()
            for ad in dosyalar:
                if ad.endswith(".md") and not ad.startswith("00-icindekiler"):
                    cikti.append(os.path.relpath(os.path.join(kok, ad), KOK).replace(os.sep, "/"))
    return cikti


# ----------------------------------------------------------------------------- parça dosyası

_YAML_KACIS = re.compile(r"\\(.)")
# künyenin altındaki UYAP tam metin bağlantısı (ve varsa ⚠ uyarısı) alıntı değildir: aranmaz, özete girmez
_BAGLANTI_ONEK = "[UYAP – Kararın tam metni](https://mevzuat.adalet.gov.tr/ictihat/"


def dosya_coz(satirlar):
    """(konu listesi, `onceki` alanı, [(satır no, gövdenin ilk satır dizini, son satır dizini)]) döndürür.
    İlk künyeden önce metin varsa (konu notu ya da önceki parçadaki kararın devamı) ilk öğe odur."""
    konu, onceki, i, n = [], "", 0, len(satirlar)
    if satirlar and satirlar[0] == "---":
        i = 1
        konuda = False
        while i < n and satirlar[i] != "---":
            s = satirlar[i]
            if s == "konu:":
                konuda = True
            elif konuda and s.startswith("  - "):
                v = s[4:]
                if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
                    v = _YAML_KACIS.sub(r"\1", v[1:-1])
                konu.append(v)
            else:
                konuda = False
                if s.startswith("onceki: "):
                    onceki = s[8:].strip().strip('"')
            i += 1
        i += 1
    baslar = [j for j in range(i, n) if satirlar[j].startswith("## ")]
    kararlar = [(j + 1, j + 1, (baslar[k + 1] if k + 1 < len(baslar) else n))
                for k, j in enumerate(baslar)]
    # başlık (#) ve bildirim (>) satırlarından sonra, ilk künyeden önceki metin
    son = baslar[0] if baslar else n
    while i < son and (not satirlar[i].strip() or satirlar[i].startswith(("# ", "> "))):
        i += 1
    if i < son:
        kararlar.insert(0, (i + 1, i, son))
    return konu, onceki, kararlar


def onceki_kunye(yol):
    """Parçanın son künyesi: (dosya, satır, künye). Künye yoksa None."""
    try:
        with open(os.path.join(KOK, yol), encoding="utf-8", newline="") as f:
            L = f.read().split("\n")
    except OSError:
        return None
    for j in range(len(L) - 1, -1, -1):
        if L[j].startswith("## "):
            return yol, j + 1, L[j][3:]
    return None


class Vurus:
    __slots__ = ("dosya", "satir", "kunye", "konu", "kesit", "es", "yil", "kod", "dizin", "yer", "atlanan")

    def konum(self):
        return f"{self.dosya}:{self.satir}"


def kesit(ozgun, katli, terim):
    p = katli.find(terim)
    if p < 0:
        return ""
    q = p + len(terim)
    a, b = max(0, p - BAGLAM), min(len(ozgun), q + BAGLAM)
    return (("…" if a > 0 else "") + ozgun[a:p] + "«" + ozgun[p:q] + "»" + ozgun[q:b]
            + ("…" if b < len(ozgun) else ""))


def dosyada_ara(yol, s, sozcukler):
    try:
        with open(os.path.join(KOK, yol), encoding="utf-8", newline="") as f:
            metin = f.read()
    except (OSError, UnicodeDecodeError):
        return []
    # ucuz ön eleme: her terimin her sözcüğü dosyada bir yerde geçmeli
    katli_dosya = katla_esit(metin)
    ham = katli_dosya.replace("\\", "").replace("**", "")
    for w in sozcukler:
        if w.replace("\\", "") not in ham:
            return []
    satirlar = metin.split("\n")
    katli_satirlar = katli_dosya.split("\n")
    if len(satirlar) != len(katli_satirlar):
        katli_satirlar = [katla_esit(x) for x in satirlar]
    konu, onceki, kararlar = dosya_coz(satirlar)
    konu_yolu = " › ".join(konu)
    katli_konu = katla_esit(konu_yolu)
    kod = yol.split("/")[1]
    dizin = yol.rsplit("/", 1)[0] + "/"
    cikti = []
    for satir, bas, son in kararlar:
        kunyeli = satirlar[satir - 1].startswith("## ")
        if s.b and not kunyeli and onceki:
            continue                      # devam metninin künyesi önceki parçada zaten aranır
        aralik = [j for j in range(bas, son) if not satirlar[j].startswith(_BAGLANTI_ONEK)]
        atlanan = []
        if s.b:
            katli_kunye = " ".join(duz(katli_satirlar[satir - 1][3:]).split()) if kunyeli else ""
            katli = " ".join((katli_kunye + " › " + duz(katli_konu)).split())
            uygun = True
            for t in s.terimler:
                if isinstance(t, KunyeTerimi):
                    uygun, a = t.uyar(katli_kunye, katli)
                    atlanan += a
                else:
                    uygun = t in katli
                if not uygun:
                    break
            if not uygun:
                continue
        else:
            katli = " ".join(duz(" ".join(katli_satirlar[j] for j in aralik)).split())
            if any(t not in katli for t in s.terimler):
                continue
        govde = " ".join(" ".join(satirlar[j] for j in aralik).split())
        v = Vurus()
        v.dosya, v.satir, v.konu, v.kod, v.dizin = yol, satir, konu_yolu, kod, dizin
        v.yer, v.atlanan = (yol, satir), atlanan
        if kunyeli:
            v.kunye = satirlar[satir - 1][3:]
        else:
            ust = onceki_kunye(dizin + os.path.basename(onceki)) if onceki else None
            v.kunye = f"{ust[2]} (devamı; künye önceki parçada: {ust[0]}:{ust[1]})" if ust else KONU_NOTU
            if ust:
                v.yer = ust[:2]
        # -b: aranan yer künye + konu yoludur, ikisi de 1. ve 2. satırda zaten yazılır; üçüncü satır yinelenmez
        v.kesit = ""
        if not s.b:
            ozgun = " ".join(duz(" ".join(satirlar[j] for j in aralik)).split())
            v.kesit = kesit(ozgun, katli if len(ozgun) == len(katli) else katla_esit(ozgun), s.terimler[0])
        govde_norm = norm(govde)          # es, kaçışları açılmamış özgün metinden hesaplanır
        v.es = sha16(govde_norm) if govde_norm else ""
        v.yil = ""
        cikti.append(v)
    return cikti


def dosyalarda_ara(adaylar, s, sozcukler):
    is_ = functools.partial(dosyada_ara, s=s, sozcukler=sozcukler)
    cekirdek = min(4, os.cpu_count() or 1)
    if len(adaylar) > COK_DOSYA and cekirdek > 1:
        try:
            with multiprocessing.Pool(cekirdek) as p:
                return [v for x in p.imap(is_, adaylar, chunksize=32) for v in x]
        except (OSError, ImportError):    # süreç açılamayan ortam: tek süreçle sürer
            pass
    return [v for yol in adaylar for v in is_(yol)]


# ----------------------------------------------------------------------------- künye dizini (yıl, mahkeme)

def tsv_yukle(kod, mahkeme):
    """dizin/kararlar/<kod>.tsv -> {(dosya, satır): (yıl, [mahkeme anahtarları])}; dosya yoksa None.
    `mahkeme` yanlışsa anahtarlar hesaplanmaz (yalnız yıl gerekir)."""
    yol = os.path.join(KOK, KARAR_TSV, kod + ".tsv")
    try:
        f = open(yol, encoding="utf-8", newline="")
    except OSError:
        return None
    with f:
        baslik = f.readline().rstrip("\n").split("\t")
        try:
            si = {a: baslik.index(a) for a in ("kunye", "anahtar", "mahkeme", "daire", "yil", "dosya", "satir")}
        except ValueError:
            return None
        tablo = {}
        for satir in f:
            h = satir.rstrip("\n").split("\t")
            if len(h) < len(baslik):
                continue
            try:
                anahtar = (h[si["dosya"]], int(h[si["satir"]]))
            except ValueError:
                continue
            if not mahkeme:
                kayit = tablo.setdefault(anahtar, [h[si["yil"]], []])
                kayit[0] = kayit[0] or h[si["yil"]]
                continue
            p = h[si["anahtar"]].split("|")
            birim = "|".join(p[:2]).replace("-", "")
            ad = re.sub(r"[^a-z0-9]", "", F(h[si["mahkeme"]] + " " + h[si["daire"]]))
            kayit = tablo.get(anahtar)
            if kayit is None:
                # künyenin kendisi de aranır ("anayasa mahkemesi", "asliye ticaret" gibi yazılışlar için)
                tablo[anahtar] = [h[si["yil"]], [birim, ad, re.sub(r"[^a-z0-9]", "", F(h[si["kunye"]]))]]
            else:
                if not kayit[0]:
                    kayit[0] = h[si["yil"]]
                kayit[1] += [birim, ad]
        return tablo


def mahkeme_uyar(istenen, birimler):
    """istenen: yazılan ve kısaltılmış biçim. birimler: [tur|birim, mahkeme+daire, künyenin tamamı, ...]"""
    for m in istenen:
        kisa = m in _KISA_ADLAR
        if kisa and birimler[0].startswith("yabanci|"):
            continue
        # kısaltma ve rakamlı süzgeç ("3. HD") yalnız ayrıştırılmış mahkeme/daireye bakar; künyenin tamamına değil
        dar = kisa or any(c.isdigit() for c in m)
        for i, b in enumerate(birimler):
            if not (dar and i == 2) and (basta_rakam(m).search(b) or basta_rakam(m.replace("|", "") or m).search(b)):
                return True
    return False


# ----------------------------------------------------------------------------- ana akış

def ara(kod_listesi, s):
    """Terimleri, sonra yıl ve mahkeme süzgecini uygular. -> Vurus listesi"""
    ham = s.ham
    s.terimler = [KunyeTerimi(t, s.mahkemesiz) if s.b and re.search(_NO, t) else t for t in ham]
    sozcukler = sorted({w for t in s.terimler for w in (t.sozcukler if isinstance(t, KunyeTerimi) else t.split(" "))},
                       key=lambda w: (-len(w), w))
    adaylar = rg_ile(kod_listesi, sozcukler[0])
    if adaylar is None:
        adaylar = yuru(kod_listesi)
    adaylar.sort()
    vuruslar = dosyalarda_ara(adaylar, s, sozcukler)

    # yıl ve mahkeme: yalnız eşleşme çıkan derlemelerin künye dizini okunur
    tablolar, eksik = {}, []
    for kod in sorted({v.kod for v in vuruslar}):
        tablolar[kod] = tsv_yukle(kod, s.m is not None)
        if tablolar[kod] is None:
            eksik.append(kod)
    if eksik and (s.m is not None or s.y is not None):
        sys.stderr.write(f"hata: -m / -y için {KARAR_TSV}/<kod>.tsv gerekir; eksik: {' '.join(eksik)}\n")
        sys.exit(2)
    kalan, mahkemeli = [], 0
    for v in vuruslar:
        kayit = (tablolar.get(v.kod) or {}).get(v.yer)
        if kayit is not None:
            v.yil = kayit[0]
        if s.m is not None:
            if kayit is None or not mahkeme_uyar(s.m, kayit[1]):
                continue
            mahkemeli += 1
        if s.y is not None and not (v.yil.isdigit() and s.y[0] <= int(v.yil) <= s.y[1]):
            continue
        kalan.append(v)
    if s.m is not None and vuruslar and not mahkemeli:
        sys.stderr.write(f"not: -m {s.m_yazilan!r}: terimlerin geçtiği {binlik(len(vuruslar))} kayıttan hiçbirinin "
                         "mahkemesiyle eşleşmedi (yazılış örnekleri: \"3. HD\", hgk, \"istanbul bam 12. hd\", "
                         "\"danıştay 6. d\", aym)\n")
    return kalan


def main(argv):
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    s = secenekleri_oku(argv)
    eski = eski_surumler()
    kod_listesi = kodlar(s.d)
    # eski sürüm yalnız -e ile, =kod ile ya da seçimde başka derleme yoksa gösterilir
    acik = {p[1:] for p in s.d or () if p.startswith("=")}
    gizli = {} if s.e or all(k in eski for k in kod_listesi) else {k for k in kod_listesi if k in eski} - acik

    vuruslar = ara(kod_listesi, s)
    numarali = any(re.search(_NO, t) for t in s.ham)
    if numarali and not s.b and all(v.kod in gizli for v in vuruslar):
        ks = copy.copy(s)
        ks.b = True
        kunyede = ara(kod_listesi, ks)
        if any(v.kod not in gizli for v in kunyede) or not vuruslar:
            s, vuruslar = ks, kunyede
            if vuruslar:
                sys.stderr.write("not: alıntı metninde yok; künye ve konu başlıklarında arandı (-b)\n")
    if numarali and s.b and not vuruslar:
        kt = [t for t in s.terimler if isinstance(t, KunyeTerimi)]
        if any(t.mahkeme for t in kt):            # numara var, merci tutmuyor olabilir
            ks = copy.copy(s)
            ks.mahkemesiz = True
            baska = list(dict.fromkeys(v.kunye for v in ara(kod_listesi, ks)))
            if baska:
                sys.stderr.write("not: yazılan merciyle eşleşen künye yok; aynı numarayı taşıyanlar: "
                                 + "; ".join(baska[:5]) + (" …" if len(baska) > 5 else "") + "\n")
        if any(t.yalniz_esas for t in kt):
            sys.stderr.write("not: künyelerin çoğunda esas numarası yazmaz; karar numarasıyla deneyin\n")
    atlanan = sorted({x for v in vuruslar for x in v.atlanan})
    if atlanan:
        sys.stderr.write(f"not: künyede yazmadığı için denetlenemeyen esas no/tarih: {', '.join(atlanan)}\n")
    eskiler = [v for v in vuruslar if v.kod in gizli]
    vuruslar = [v for v in vuruslar if v.kod not in gizli]

    vuruslar.sort(key=lambda v: (-(int(v.yil) if v.yil.isdigit() else 0), v.dosya, v.satir))
    gruplar, es_yeri = [], {}
    for v in vuruslar:
        if v.es and v.es in es_yeri:
            gruplar[es_yeri[v.es]].append(v)
        else:
            if v.es:
                es_yeri[v.es] = len(gruplar)
            gruplar.append([v])

    cikti = []
    gosterilen = 0
    if s.c:
        derleme, yaprak = {}, {}
        for v in vuruslar:
            derleme[v.kod] = derleme.get(v.kod, 0) + 1
            yaprak[v.dizin] = yaprak.get(v.dizin, 0) + 1
        farkli = {}
        for g in gruplar:
            farkli[g[0].kod] = farkli.get(g[0].kod, 0) + 1
        for kod in sorted(derleme):
            im = " [ESKİ SÜRÜM]" if kod in eski else ""
            cikti.append(f"{kod}{im}  {binlik(derleme[kod])} eşleşme ({binlik(farkli.get(kod, 0))} farklı alıntı)")
            for d in sorted(x for x in yaprak if x.split("/")[1] == kod):
                cikti.append(f"  {d}  {binlik(yaprak[d])}")
    else:
        for g in gruplar[:s.n]:
            v = g[0]
            cikti.append(f"{v.konum()}  {v.kunye}"
                         + (f" [ESKİ SÜRÜM; güncel: {eski[v.kod]}]" if v.kod in eski else ""))
            cikti.append(f"  konu: {v.konu}")
            if v.kesit:
                cikti.append("  " + v.kesit)
            if len(g) > 1:
                # farklı künyeler önce ve künyesiyle; aynı künyenin yinelenmesi yalnız konumla
                farkli, ayni = {}, []
                for x in g[1:]:
                    if x.kunye == v.kunye or x.kunye in farkli:
                        ayni.append(x.konum())
                    else:
                        farkli[x.kunye] = f"{x.kunye} {x.konum()}"
                diger = list(farkli.values()) + ayni
                liste = "; ".join(diger[:ES_LISTE]) + ("; …" if len(diger) > ES_LISTE else "")
                cikti.append(f"  (+{len(diger)} aynı alıntı"
                             + (f", {len(farkli)} farklı künye" if farkli else "") + f": {liste})")
            gosterilen += 1
    cikti.append(f"{binlik(len(vuruslar))} eşleşme, {binlik(gosterilen)} gösterildi "
                 f"({binlik(len(gruplar))} farklı alıntı)")
    if eskiler:
        sys.stderr.write(f"not: eski sürümde {binlik(len(eskiler))} eşleşme daha var "
                         f"({', '.join(sorted({v.kod for v in eskiler}))}); -e ile gösterin\n")
    try:
        sys.stdout.write("\n".join(cikti) + "\n")
        sys.stdout.flush()
    except BrokenPipeError:
        try:
            sys.stdout = open(os.devnull, "w")
        except OSError:
            pass
    return 0 if vuruslar else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
