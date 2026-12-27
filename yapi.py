#!/usr/bin/env python3
"""yapi.py: derlemeler.tsv + ara/<ad>/<ad>.md -> md/, dizin/, veri/ ve kılavuz dosyaları.

Kullanım:
  python3 yapi.py            her şeyi baştan üretir (md/, dizin/, veri/ silinip yeniden yazılır)
  python3 yapi.py --dogrula  üretilmiş ağacı denetler, log/yapi.log yazar; hata varsa sıfırdan farklı çıkar
  python3 yapi.py --belgeler yalnız kılavuzları (README, AGENTS, TALIMAT, llms, veri/README, dizin/derlemeler) yazar;
                             sayıları depodaki veriden okur, karar metnine dokunmaz, ara/ ve ek/maske.tsv istemez
  python3 yapi.py --help     kullanımı yazar, hiçbir şey üretmez

Artımlı üretim (KARAR_ARTIMLI=1): ara/<ad>/<ad>.md girdisi olmayan derleme, depodaki üretilmiş verisinden
  (veri/kararlar/<kod>.jsonl.gz, dizin/konular.tsv, veri/manifest.json, log/<ad>.log) okunur. Böylece
  yalnız yeni derlemelerin PDF'i indirilip dönüştürülür. Bu derlemelerin metni zaten maskelidir; id ve es
  depodakidir (maskesiz metnin özeti), künye ayrıştırması yeniden yapılıp kayıttakiyle karşılaştırılır.
  Eski metin ve künye korunur. JSONL içinde tekrar
  alanları (tekrar_sira/sayisi/konular) yeni derlemelerle paylaşılan metinler yüzünden değişebilir.
  log/<ad>.log bu derlemeler için yeniden yazılmaz.
  KARAR_KUNYE_YENILE=1: künye ayrıştırıcısı bilerek değiştirildiyse kayıttaki alanlar yeni sonuçla yenilenir ve
  sayıları yazılır (künye, metin, id, es değişmez; tür değişirse yine durur). Bir kez kullanılır.

Elle düzeltme dosyaları (isteğe bağlı, ikisi de günlüğe yazılır):
  ek/<ad>.basliklar.tsv  "<başlık metni><SEKME><konu|kunye|yabanci|alt|govde>": bir başlığın sınıfını değiştirir
                         (yabanci: künye, yabancı mahkeme ya da hakem kararı olarak çözülür;
                         konu:N başlığın düzeyini de N yapar, ör. "konu:5")
  ek/<ad>.satirlar.tsv   "<kaynak satırı, olduğu gibi><SEKME><yerine yazılacak satır>": dönüştürücü çıktısındaki
                         bir satırı sınıflandırmadan önce değiştirir; her satır kaynakta tam bir kez geçmelidir
  ek/maske.tsv           KVKK maskesi (DEPODA TUTULMAZ: maskelenen değerleri açık içerir; dosya yoksa yapi.py
                         durur, KARAR_MASKESIZ=1 yalnız yerel denemeler içindir). Bütün derlemeler için tek dosya. Başlık satırı "es<SEKME>bul<SEKME>yerine
                         <SEKME>neden"; her satır: es değeri (maskelenmemiş metnin 16 haneli özeti) bu olan her
                         kaydın gövde paragraflarında (konu notları dahil) "bul" dizgisinin her geçişini "yerine"
                         ile (çoğunlukla "...") değiştirir. Bir kayıtta uzun "bul" önce uygulanır. id ve es
                         maskelemeden ÖNCE hesaplanır (kimlikler ve Bedesten bağlantıları değişmez); künye, konu
                         başlığı, "### " ara başlığı ve ön bilgi maskelenmez. Hiçbir kayıtta bulunmayan "bul",
                         yinelenen (es, bul), sekme/satır sonu içeren "bul", boş "yerine" üretim hatasıdır.
                         --dogrula maskelenen dizgilerin md/ ve JSONL metninde kalmadığını denetler.

Yalnız standart kitaplık kullanır. Saat ve rastgelelik kullanılmaz: aynı girdi aynı baytları verir.
"""
import argparse
import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "araclar"))
import bedesten_bagla  # noqa: E402  (yalnız standart kitaplık; Bedesten bağlantıları metadata'dan okunur)
SURUM_TARIHI = "2026-12-27"          # sabit; saatten okunmaz
SURUM = "2026.12.27"
SEMA = 1
DEPO = "hasanimer/karar-derlemeleri"
DERLEYEN = "Av. Hakan Dimdik"
DERLEYEN_FM = "Av. Hakan Dimdik (x.com/hakandimdik)"
HAKLAR = "Derlemeler üzerindeki haklar derleyene aittir; atıf zorunludur."
UYARI = ("Derleyenin seçtiği alıntılardır; kararın tamamı değildir. Künyelerin çoğunda esas numarası "
         "ve tarih yoktur. Kullanmadan önce kararın tam metnini resmî kaynaktan doğrulayın.")
KISA_UYARI = "Seçme alıntılardır, kararın tamamı değildir; resmî kaynaktan doğrulayın."

HEDEF = 40000        # parça gövdesi hedefi (bayt)
TAVAN = 48000        # kuyruk birleştirme tavanı
KUYRUK = 8000
SAR_SINIR = 1200     # yumuşak satır kırma (karakter)
DIZIN_TAVAN = 48000  # 00-icindekiler*.md
DERLEMELER_DIZIN_TAVAN = 40000
YIL_ALT = 1900       # bundan küçük ya da sürüm yılından büyük yıl "yil_supheli" sayılır
BOS_BASLIK = "(boş başlık; kararlar sonraki başlıkta)"

SEMA_ANAHTARLARI = ["id", "kod", "derleme", "surum", "alan", "bolum", "konu", "konu_yolu", "sira", "tur",
                    "kunye", "mahkeme", "daire", "esas", "karar", "kararlar", "basvuru", "tarih", "yil",
                    "not", "anahtar", "bayrak", "metin", "metin_var", "kisaltma_var", "es", "tekrar_sira",
                    "tekrar_sayisi", "tekrar_konular", "dosya", "satir", "atif", "paylasim"]
TSV_KARAR = ["sira", "id", "kunye", "anahtar", "tur", "mahkeme", "daire", "esas", "karar", "tarih", "yil",
             "metin_var", "bayt", "es", "tekrar_sira", "dosya", "satir"]
TSV_KONU = ["kod", "duzey", "bolum", "yol", "baslik", "ara", "karar", "dosya", "bayt", "ust"]
REG_SUTUN = ["kod", "ad", "baslik", "kisa", "alan", "surum", "durum", "yerine", "seri", "sira", "yabanci_kunye"]


class YapiHatasi(Exception):
    pass


# ----------------------------------------------------------------------------- ortak yardımcılar

_KATLA = str.maketrans({
    "ç": "c", "ğ": "g", "ı": "i", "İ": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u",
    "Ç": "c", "Ğ": "g", "I": "i", "Ö": "o", "Ş": "s", "Ü": "u", "Â": "a", "Î": "i", "Û": "u",
    "’": "'", "‘": "'", "ʼ": "'"})


def F(s):
    """Katlama: Türkçe harfleri sadeleştir, küçült, boşlukları teke indir."""
    return " ".join(s.translate(_KATLA).lower().split())


def slug(s):
    t = re.sub(r"[^a-z0-9]+", "-", F(s)).strip("-")
    if len(t) > 40:
        i = t.rfind("-", 0, 41)
        t = t[:i] if i > 0 else t[:40]
    return t or "bolum"


def norm(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def TRUPPER(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def binlik(n):
    return f"{n:,}".replace(",", ".")


def mb(bayt):
    return "<0,1" if bayt < 50000 else f"{bayt / 1e6:.1f}".replace(".", ",")


def yq(s):
    """YAML çift tırnaklı değer."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def sha16(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


# ----------------------------------------------------------------------------- başlık sınıflayıcı

KURUL = re.compile(r"^(Genel Kurul(?= \d{4}/)|TBB Disiplin Kurulu|[^\W\d_]+ Bilirkişilik Bölge Kurulu)\b")
COURT = re.compile(r"^(Yarg[ıi]?tay|YİBK|HGK|İBK|\d+\. ?HD|Danıştay|AYM|Anayasa Mahkemesi|Uyuşmazlık Mahkemesi"
                   r"|Hukuk Bölümü|\S+( \S+)? BAM\b|\S+( \S+){0,2} \d+\.? ?(HD|Asliye|Sulh|İcra|Tüketici|İş|Aile)\b)")
ALT_RE = re.compile(r"^(Orijinal metin|Türkçe çevirisi|İngilizce çevirisi)")
STRUCT = re.compile(r"^(§|KISIM\b|[IVXLC]+\. |[A-ZÇĞİÖŞÜ]\. |\d+\. |\*?[a-zçğıöşü][.)] )")
KUNYE5 = re.compile(r"\d{4}/\d+\s*(E\b|K\b|Başvuru|sayılı)|B\.\s*No")
BASLIK = re.compile(r"^(#{1,6}) (.*)$")
# Dönüştürücü 250 karakterden uzun başlığı kalın paragrafa indirir. Yabancı künyeli derlemelerde bütünü kalın,
# iki noktayla biten böyle bir satır uzun bir hakem/mahkeme künyesidir; gövdeye değil yeni karara yazılır.
UZUN_KUNYE = re.compile(r"\*\*((?:(?!\*\*).){250,}):\*\*")
NUMARALAYICI = re.compile(r"^(§\s*\d+\.?|KISIM\s+[IVXLC]+\s*[–-]?|[IVXLC]+\.|[A-ZÇĞİÖŞÜ]\.|\d+\.|\*?[a-zçğıöşü][.)])\s+")
SINIFLAR = {"konu": "KONU", "kunye": "KUNYE", "yabanci": "YABANCI", "alt": "ALT", "govde": "GOVDE"}


def siniflandir(duzey, t, karar_acik, yabanci_kunye, gecersiz_kil=None):
    """(sınıf, kural) döndürür. sınıf: KONU | KUNYE | ALT | GOVDE. İlk uyan kural kazanır."""
    if gecersiz_kil and t in gecersiz_kil:
        return gecersiz_kil[t], 0
    if duzey <= 2:
        return "KONU", 1
    if COURT.search(t) or KURUL.match(t):
        return "KUNYE", 2
    if karar_acik and ALT_RE.search(t):
        return "ALT", 3
    if STRUCT.search(t):
        return "KONU", 4
    if KUNYE5.search(t):
        return "KUNYE", 5
    if not re.search(r"\d", t) and t == TRUPPER(t):
        return "KONU", 6
    return ("KUNYE" if yabanci_kunye else "GOVDE"), 7


# ----------------------------------------------------------------------------- künye ayrıştırıcı

_KORUNAN_PARANTEZ = ("Birinci Bölüm", "İkinci Bölüm", "Genel Kurul")
_TARIH = re.compile(r"(?<!\d)(\d{1,2})[./](\d{1,2})[./](\d{4})(?!\d)")
_AYLAR = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
_TARIH_EN = re.compile(r"\((" + "|".join(_AYLAR) + r") (\d{1,2}), (\d{4})\)")   # yabancı künye: (September 2, 2021)
_ILK_DERECE = re.compile(r"^(.+?\b(?:Asliye|Sulh|İcra|Tüketici|İş|Aile)\b.*?Mahkemesi)\b")
_ILK_DERECE2 = re.compile(r"^(.+?\b(?:Asliye|Sulh|İcra|Tüketici|İş|Aile)\b[^,\d]*)")


def _sondaki_parantez(s):
    """Sondaki dengeli parantezi ayırır: (baş, iç) ya da None."""
    t = s.rstrip()
    if not t.endswith(")"):
        return None
    d = 0
    for i in range(len(t) - 1, -1, -1):
        c = t[i]
        if c == ")":
            d += 1
        elif c == "(":
            d -= 1
            if d == 0:
                bas, ic = t[:i].rstrip(), t[i + 1:-1]
                return (bas, ic) if bas and ic else None
    return None


def _daire(kalan, kurallar):
    kalan = re.sub(r"^[,.]?\s*", "", kalan)
    for desen, deger in kurallar:
        m = re.match(desen, kalan)
        if m:
            return deger(m) if callable(deger) else deger
    return ""


_D_YARGITAY = [
    (r"(\d+)\. ?(HD|CD)\b", lambda m: f"{m.group(1)}. {m.group(2)}"),
    (r"(\d+)\. ?Hukuk Dairesi\b", lambda m: f"{m.group(1)}. HD"),
    (r"(\d+)\. ?Ceza Dairesi\b", lambda m: f"{m.group(1)}. CD"),
    (r"(HGK|Hukuk Genel Kurulu)\b", "HGK"),
    (r"(CGK|Ceza Genel Kurulu)\b", "CGK"),
    (r"(İBK|İçtihad[ıi] Birleştirme (Büyük )?(Genel )?Kurulu)\b", "İBK"),
    (r"Büyük Genel Kurulu?\b", "Büyük Genel Kurul"),
    (r"(HDBK|Hukuk Daireleri Başkanlar Kurulu)\b", "HDBK"),
]
_D_DANISTAY = [
    (r"(\d+)\. ?(D\.|Daire(si)?\b)", lambda m: f"{m.group(1)}. D."),
    (r"(İDDK|İdar[ei] Dava Daireleri Kurulu)\b", "İDDK"),
    (r"(VDDK|Vergi Dava Daireleri Kurulu)\b", "VDDK"),
    (r"(İBK|İçtihatları Birleştirme Kurulu)\b", "İBK"),
]
_D_AYM = [(r"\(?(Birinci Bölüm|İkinci Bölüm|Genel Kurul)\b\)?", lambda m: m.group(1))]
_D_UYUSMAZLIK = [(r"(Hukuk Bölümü|Ceza Bölümü)", lambda m: m.group(1)), (r"Genel Kurulu?\b", "Genel Kurul")]
_D_BAM = [(r"(\d+)\. ?(HD|CD)\b", lambda m: f"{m.group(1)}. {m.group(2)}")]


def kunye_coz(kunye, yabanci=False, yabanci_olabilir=False):
    """Künyeden alan çıkarır. Başlık metni değiştirilmez; her şey bir kopya üzerinde yapılır.
    Eksik numara, tarih ya da daire tahmin edilmez."""
    s = kunye.strip()
    bayrak = []
    r = {"tur": "", "mahkeme": "", "daire": "", "esas": "", "karar": "", "kararlar": [], "basvuru": "",
         "tarih": "", "yil": None, "not": "", "anahtarlar": [], "bayrak": bayrak}

    if yabanci:
        return _yabanci(s, r)

    # 1. not: sondaki parantez (önce; nottaki "RG gg.aa.yyyy" karar tarihi sanılmasın)
    p = _sondaki_parantez(s)
    if p and p[1] not in _KORUNAN_PARANTEZ:
        s, r["not"] = p
    # 2. dipnot rakamı
    m = re.search(r"(K\.)\d$", s)
    if m:
        s = s[:m.start()] + "K."
        bayrak.append("dipnot")
    # 3. yazım hataları (yalnız ayrıştırılan kopyada)
    s2 = re.sub(r"^Yarg(?:tay|itay)\b", "Yargıtay", s)
    s2 = re.sub(r"^Yargıtay\.", "Yargıtay", s2)
    s2 = re.sub(r"^İstambul\b", "İstanbul", s2)
    if " BAM" not in s2:
        s2 = re.sub(r"^(\S+) (\d+) HD\b", r"\1 BAM \2. HD", s2)
    if s2 != s:
        s = s2
        bayrak.append("yazim")
    # 4. mahkeme adı yazılmamış
    if re.match(r"(\d+\. ?HD|HGK|İBK)\b", s):
        s = "Yargıtay " + s
        bayrak.append("mahkeme_cikarim")
    elif re.match(r"YİBK\b", s):
        s = "Yargıtay İBK" + s[4:]
        bayrak.append("mahkeme_cikarim")
    elif s.startswith("Hukuk Bölümü"):
        s = "Uyuşmazlık Mahkemesi " + s
        bayrak.append("mahkeme_cikarim")
    # 5-7. tür, mahkeme, daire
    m = re.match(r"Yargıtay\b", s)
    if m:
        r["tur"], r["mahkeme"] = "yargitay", "Yargıtay"
        r["daire"] = _daire(s[m.end():], _D_YARGITAY)
    elif KURUL.match(s):
        r["tur"], r["mahkeme"] = "kurul", KURUL.match(s).group(1)
        if r["mahkeme"] == "Genel Kurul":
            bayrak.append("kurum_belirsiz")
    elif s.startswith("Danıştay"):
        r["tur"], r["mahkeme"] = "danistay", "Danıştay"
        r["daire"] = _daire(s[len("Danıştay"):], _D_DANISTAY)
    elif re.match(r"(AYM|Anayasa Mahkemesi)\b", s):
        m = re.match(r"(AYM|Anayasa Mahkemesi)\b", s)
        r["tur"], r["mahkeme"] = "aym", "AYM"
        r["daire"] = _daire(s[m.end():], _D_AYM)
    elif s.startswith("Uyuşmazlık"):
        m = re.match(r"Uyuşmazlık Mahkemesi\b", s)
        r["tur"], r["mahkeme"] = "uyusmazlik", "Uyuşmazlık Mahkemesi"
        r["daire"] = _daire(s[m.end():] if m else "", _D_UYUSMAZLIK)
    else:
        m = re.match(r"(\S+(?: \S+)?) BAM\b", s)
        if m:
            r["tur"], r["mahkeme"] = "bam", m.group(1) + " BAM"
            r["daire"] = _daire(s[m.end():], _D_BAM)
        else:
            m = _ILK_DERECE.match(s) or _ILK_DERECE2.match(s)
            if m:
                r["tur"], r["mahkeme"] = "ilk-derece", m.group(1).strip().rstrip(",")
            elif yabanci_olabilir:
                r["not"] = ""
                del bayrak[:]
                return _yabanci(kunye.strip(), r)
            else:
                raise YapiHatasi(f"künyede tanınmayan mahkeme: {kunye!r}")
    # 8. esas
    m = re.search(r"(\d{4}/\d+(?:-\d+)?)\s*E\b", s)
    if m:
        r["esas"] = m.group(1)
    # 10. başvuru (9'daki "sahipsiz numara" denetiminden önce bilinmeli)
    m = re.search(r"B(?:aşvuru)?\.? ?No:? ?(\d{4}/\d+)", s) or re.search(r"(\d{4}/\d+) Başvuru", s)
    if m:
        r["basvuru"] = m.group(1)
    # 9. karar numaraları
    ks = re.findall(r"(\d{4}/\d+)\s*K\b", s)
    if len(ks) > 1:
        bayrak.append("cok_karar")
    if not ks:
        m = re.search(r"(\d{4}/\d+)\s*$", s)
        if m and m.group(1) != r["basvuru"]:
            ks = [m.group(1)]
            bayrak.append("k_eki_yok")
        else:
            m = re.search(r"(?<![/\d])(\d+)\s*K\b", s)
            if m:
                ks = ["?/" + m.group(1)]
                bayrak.append("yil_yok")
            elif not r["basvuru"]:
                bayrak.append("karar_no_yok")
    r["kararlar"] = ks
    r["karar"] = ks[0] if ks else ""
    # 11. tarih
    r["tarih"] = _tarih(s)
    # 12. yıl (yaklaşık)
    for v in (r["tarih"], r["karar"], r["basvuru"], r["esas"]):
        if v and v[:4].isdigit():
            r["yil"] = int(v[:4])
            break
    _yil_denetle(r)
    _anahtar(r)
    return r


def _yil_denetle(r):
    """Akla yatmayan yıl (yazım hatası) tahmin edilmez: yil boş kalır, bayrak konur; künye ve karar no değişmez."""
    if r["yil"] is not None and not (YIL_ALT <= r["yil"] <= int(SURUM_TARIHI[:4])):
        r["yil"] = None
        r["bayrak"].append("yil_supheli")


def _parantez_disi_virgul(s):
    d = 0
    for i, c in enumerate(s):
        if c == "(":
            d += 1
        elif c == ")":
            d = max(0, d - 1)
        elif c == "," and d == 0:
            return i
    return -1


def _tarih(s):
    for m in _TARIH.finditer(s):
        try:
            return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
        except ValueError:
            continue
    return ""


def _tarih_en(s):
    for m in _TARIH_EN.finditer(s):
        try:
            return datetime.date(int(m.group(3)), _AYLAR.index(m.group(1)) + 1, int(m.group(2))).isoformat()
        except ValueError:
            continue
    return ""


def _yabanci(s, r):
    r["tur"] = "yabanci"
    v = _parantez_disi_virgul(s)
    r["mahkeme"] = (s if v < 0 else s[:v]).strip()
    r["tarih"] = _tarih(s) or _tarih_en(s)
    if r["tarih"]:
        r["yil"] = int(r["tarih"][:4])
    _yil_denetle(r)
    _anahtar(r)
    return r


def _anahtar(r):
    daire = r["daire"].replace(".", "").replace(" ", "")
    if r["tur"] in ("bam", "ilk-derece", "kurul", "yabanci"):
        birim = slug((r["mahkeme"] + " " + daire).strip())
    else:
        birim = slug(daire) if daire else ""
    if r["kararlar"]:
        nolar = ["k" + k for k in r["kararlar"]]
    elif r["basvuru"]:
        nolar = ["b" + r["basvuru"]]
    elif r["esas"]:
        nolar = ["e" + r["esas"]]
    else:
        nolar = [""]
    r["anahtarlar"] = [f"{r['tur']}|{birim}|{no}" for no in nolar]


# ----------------------------------------------------------------------------- kayıt defteri

def tsv_oku(yol, baslikli=True):
    with open(yol, encoding="utf-8", newline="") as f:
        satirlar = [s for s in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE) if s and any(s)]
    return satirlar


def guncel_hal(d, D):
    """Eski sürümün güncel hâli: kod; çok ciltliyse '`kira-v8-c1` … `kira-v8-c16`, 16 cilt'."""
    seri = next((x["seri"] for x in D if x["kod"] == d["yerine"]), "")
    kodlar = [x["kod"] for x in D if seri and x["seri"] == seri]
    return f"`{kodlar[0]}` … `{kodlar[-1]}`, {len(kodlar)} cilt" if len(kodlar) > 1 else f"`{d['yerine']}`"


def sayi_eki(s, bulunma=False):
    """Yazıyla okunuşa göre iyelik eki: 22 -> si, 5,3 -> ü (bulunma: sinde, ünde)."""
    s = str(s)
    if s[-1] != "0" or s == "0" or "," in s:
        ek = {"0": "ı", "1": "i", "2": "si", "3": "ü", "4": "ü", "5": "i", "6": "sı", "7": "si", "8": "i", "9": "u"}[s[-1]]
    elif s[-2:] == "00":
        ek = "ü"
    else:
        ek = {"1": "u", "2": "si", "3": "u", "4": "ı", "5": "si", "6": "ı", "7": "i", "8": "i", "9": "ı"}[s[-2]]
    return s + "'" + ek + (("nda" if ek[-1] in "ıu" else "nde") if bulunma else "")


def defter_oku(veriden=False):
    """veriden: girdi aranmaz, her derleme depodaki verisinden okunur (--belgeler)."""
    artimli = veriden or os.environ.get("KARAR_ARTIMLI") == "1"
    sat = tsv_oku(os.path.join(KOK, "derlemeler.tsv"))
    if sat[0] != REG_SUTUN:
        raise YapiHatasi(f"derlemeler.tsv başlık satırı beklenen gibi değil: {sat[0]}")
    indir = {s[0]: s[1] for s in tsv_oku(os.path.join(KOK, "indir.tsv"))}
    kaynak = {s[0]: (s[1], s[2]) for s in tsv_oku(os.path.join(KOK, "kaynaklar.tsv"))}
    seri_kaynak = {}
    for ad, v in kaynak.items():
        # Faiz_14_Cilt_KLASOR -> faiz, Imar_Ihya_5_Cilt_KLASOR -> imar-ihya (cilt sayısından önceki kısım)
        if not ad.endswith("_KLASOR"):
            continue
        seri_kaynak[re.split(r"_\d", F(ad))[0].replace("_", "-")] = v
    D, kodlar, adlar = [], set(), set()
    for s in sat[1:]:
        s = s + [""] * (len(REG_SUTUN) - len(s))
        d = dict(zip(REG_SUTUN, s))
        if not re.fullmatch(r"[a-z0-9-]{1,24}", d["kod"]):
            raise YapiHatasi(f"geçersiz kod: {d['kod']!r}")
        if d["kod"] in kodlar:
            raise YapiHatasi(f"iki satır aynı kodu taşıyor: {d['kod']}")
        if d["ad"] in adlar:
            raise YapiHatasi(f"iki satır aynı adı taşıyor: {d['ad']}")
        kodlar.add(d["kod"])
        adlar.add(d["ad"])
        d["sira"] = int(d["sira"])
        d["yabanci_kunye"] = d["yabanci_kunye"] == "1"
        if d["durum"] not in ("guncel", "eski-surum"):
            raise YapiHatasi(f"{d['kod']}: durum guncel ya da eski-surum olmalı")
        d["girdi"] = os.path.join(KOK, "ara", d["ad"], d["ad"] + ".md")
        d["kaynak"] = "ara"
        if not os.path.isfile(d["girdi"]):
            if artimli and \
                    os.path.isfile(os.path.join(KOK, "veri", "kararlar", d["kod"] + ".jsonl.gz")):
                d["kaynak"] = "veri"
            elif veriden:
                raise YapiHatasi(f"{d['kod']}: veri/kararlar/{d['kod']}.jsonl.gz yok (kısmi klon?); --belgeler tam "
                                 "klon ister, hiçbir şey yazılmadı")
            else:
                raise YapiHatasi(f"{d['kod']}: girdi yok: ara/{d['ad']}/{d['ad']}.md"
                                 + ("" if artimli else
                                    " (yalnız yeni derlemeleri dönüştürdüyseniz KARAR_ARTIMLI=1 verin)"))
        if d["ad"] not in indir:
            raise YapiHatasi(f"{d['kod']}: indir.tsv içinde Drive kimliği yok")
        d["drive"] = indir[d["ad"]]
        k = kaynak.get(d["ad"]) or (seri_kaynak.get(d["seri"]) if d["seri"] else None)
        if not k:
            raise YapiHatasi(f"{d['kod']}: kaynaklar.tsv içinde gönderi yok")
        d["gonderi"] = k[1]
        d["kaynak_pdf"] = f"https://drive.google.com/file/d/{d['drive']}/view"
        d["paylasim"] = f"https://x.com/hakandimdik/status/{d['gonderi']}"
        d["dogrulama"] = dogrulama_sonucu(d["ad"])
        d["tam_ad"] = d["baslik"] if (not d["surum"] or d["baslik"].partition(":")[0].endswith(d["surum"])) \
            else f"{d['baslik']} ({d['surum']})"
        d["atif"] = f'{DERLEYEN}, "{d["tam_ad"]}", X (@hakandimdik), {SURUM_TARIHI[:4]}'
        D.append(d)
    if sorted(d["sira"] for d in D) != list(range(1, len(D) + 1)):
        raise YapiHatasi("derlemeler.tsv: sira sütunu 1..N olmalı")
    D.sort(key=lambda d: d["sira"])
    for d in D:
        if d["yerine"] and d["yerine"] not in kodlar:
            raise YapiHatasi(f"{d['kod']}: yerine={d['yerine']} diye bir kod yok")
        d["guncel"] = guncel_hal(d, D) if d["yerine"] else ""
    ara = os.path.join(KOK, "ara")
    for ad in (sorted(os.listdir(ara)) if os.path.isdir(ara) else []):
        if os.path.isdir(os.path.join(ara, ad)) and ad not in adlar:
            raise YapiHatasi(f"ara/{ad} için derlemeler.tsv içinde satır yok")
    return D


def dogrulama_sonucu(ad):
    yol = os.path.join(KOK, "log", ad + ".log")
    if not os.path.isfile(yol):
        return "bilinmiyor"
    son = ""
    with open(yol, encoding="utf-8") as f:
        for s in f:
            if s.startswith("=== yapi"):
                break
            if s.startswith("Sonuç:"):
                son = s[len("Sonuç:"):].strip()
    if not son:
        return "bilinmiyor"
    kisa = son.split("—")[0].split("(")[0].strip()
    return kisa.replace("I", "ı").replace("İ", "i").lower()


# ----------------------------------------------------------------------------- girdi modeli

class Dugum:
    __slots__ = ("duzey", "baslik", "ust", "cocuklar", "no", "bolum", "dizin", "yol", "konu", "notlar",
                 "kayitlar", "satir", "dosyalar", "bayt", "top_karar", "top_dosya", "not_kaydi", "derinlik")

    def __init__(self, duzey, baslik, ust, satir):
        self.duzey, self.baslik, self.ust, self.satir = duzey, baslik, ust, satir
        self.cocuklar, self.notlar, self.kayitlar, self.dosyalar = [], [], [], []
        self.bayt = 0
        self.not_kaydi = None


class Kayit:
    __slots__ = ("kunye", "paragraflar", "dugum", "yabanci", "satir_no", "alt_var", "sira", "konum", "metin",
                 "es", "id", "k", "dosya", "satir", "blok", "tur", "tekrar")

    def __init__(self, kunye, dugum, yabanci, satir_no):
        self.kunye, self.dugum, self.yabanci, self.satir_no = kunye, dugum, yabanci, satir_no
        self.paragraflar = []
        self.alt_var = False


class Model:
    pass


def gecersiz_kil_oku(ad):
    """ek/<ad>.basliklar.tsv: ({başlık: sınıf}, {başlık: düzey}). Dosya yoksa (None, {})."""
    yol = os.path.join(KOK, "ek", ad + ".basliklar.tsv")
    if not os.path.isfile(yol):
        return None, {}
    g, duzeyler = {}, {}
    for s in tsv_oku(yol):
        if s[0].startswith("#") or len(s) < 2:
            continue
        m = re.fullmatch(r"konu:([3-9])", s[1])
        if m:
            g[s[0]], duzeyler[s[0]] = "KONU", int(m.group(1))
            continue
        if s[1] not in SINIFLAR:
            raise YapiHatasi(f"ek/{ad}.basliklar.tsv: bilinmeyen sınıf {s[1]!r}")
        g[s[0]] = SINIFLAR[s[1]]
    return g, duzeyler


def satir_yamalari_oku(ad):
    """ek/<ad>.satirlar.tsv: [(kaynak satırı, yeni satır)]. Satırlar olduğu gibi (kırpılmadan) okunur."""
    yol = os.path.join(KOK, "ek", ad + ".satirlar.tsv")
    if not os.path.isfile(yol):
        return []
    with open(yol, encoding="utf-8", newline="") as f:
        ham = unicodedata.normalize("NFC", f.read())
    if "\r" in ham:
        raise YapiHatasi(f"ek/{ad}.satirlar.tsv: CR satır sonu var")
    out, gorulen = [], set()
    for no, s in enumerate(ham.split("\n"), 1):
        if not s:
            continue
        p = s.split("\t")
        if len(p) != 2 or not p[0].strip() or not p[1].strip():
            raise YapiHatasi(f"ek/{ad}.satirlar.tsv:{no}: '<kaynak satırı><SEKME><yeni satır>' bekleniyor")
        if p[0] in gorulen:
            raise YapiHatasi(f"ek/{ad}.satirlar.tsv:{no}: aynı kaynak satırı iki kez yazılmış")
        gorulen.add(p[0])
        out.append((p[0], p[1]))
    return out


def satir_yamalarini_uygula(d, satirlar, bas):
    """Yamaları 'satirlar' üzerinde yerinde uygular (yalnız gövdede, bas'tan sonra).
    Her kaynak satırı tam bir kez geçmelidir. [(satır no, eski, yeni)] döndürür."""
    yamalar = satir_yamalari_oku(d["ad"])
    if not yamalar:
        return []
    yer = collections.defaultdict(list)
    aranan = {e for e, _ in yamalar}
    for i in range(bas, len(satirlar)):
        if satirlar[i] in aranan:
            yer[satirlar[i]].append(i)
    uygulanan = []
    for eski, yeni in yamalar:
        if len(yer[eski]) != 1:
            raise YapiHatasi(f"ek/{d['ad']}.satirlar.tsv: {eski!r} kaynakta {len(yer[eski])} kez geçiyor "
                             f"(tam 1 olmalı)")
        uygulanan.append((yer[eski][0] + 1, eski, yeni))
    for no, _, yeni in uygulanan:
        satirlar[no - 1] = yeni
    uygulanan.sort()
    return uygulanan


MASKE_BASLIK = ["es", "bul", "yerine", "neden"]
_maske_onbellek = None


def maske_oku():
    """ek/maske.tsv: {es: [(bul, yerine, satır no), ...]} (her es içinde uzun 'bul' önce). Dosya yoksa {}.
    Hata iletileri 'bul' dizgisini yazmaz (kişisel veri günlüğe düşmesin), satır numarasını yazar."""
    global _maske_onbellek
    if _maske_onbellek is not None:
        return _maske_onbellek
    yol = os.path.join(KOK, "ek", "maske.tsv")
    m = {}
    if not os.path.isfile(yol) and not os.environ.get("KARAR_MASKESIZ"):
        # Maske dosyası kişisel verinin kendisini içerdiği için depoda tutulmaz (.gitignore). Dosya olmadan
        # üretmek maskesiz metni yeniden yazar; bu yüzden açıkça istenmedikçe durulur.
        raise YapiHatasi("ek/maske.tsv bulunamadı. Bu dosya KVKK maskesini taşır ve depoda tutulmaz; "
                         "maskesiz üretmek kişisel verileri yeniden açar. Dosyayı depo sahibinden edinin. "
                         "Bilerek maskesiz üretmek için KARAR_MASKESIZ=1 verin (çıktıyı yayımlamayın).")
    if os.path.isfile(yol):
        with open(yol, encoding="utf-8", newline="") as f:
            ham = unicodedata.normalize("NFC", f.read())
        if "\r" in ham:
            raise YapiHatasi("ek/maske.tsv: CR satır sonu var")
        satirlar = ham.split("\n")
        if satirlar[0] != "\t".join(MASKE_BASLIK):
            raise YapiHatasi("ek/maske.tsv: ilk satır '" + "<SEKME>".join(MASKE_BASLIK) + "' olmalı")
        hatalar, gorulen = [], {}
        for no, s in enumerate(satirlar[1:], 2):
            if not s:
                continue
            p = s.split("\t")
            if len(p) != 4:
                hatalar.append(f"satır {no}: {len(p)} sütun (4 olmalı; 'bul' sekme içeremez)")
                continue
            es, bul, yerine, _neden = p
            if not re.fullmatch(r"[0-9a-f]{16}", es):
                hatalar.append(f"satır {no}: es 16 küçük onaltılık hane olmalı")
            elif not bul.strip():
                hatalar.append(f"satır {no}: bul boş")
            elif not yerine:
                hatalar.append(f"satır {no}: yerine boş")
            elif bul in yerine:
                hatalar.append(f"satır {no}: yerine, bul dizgisini içeriyor")
            elif (es, bul) in gorulen:
                hatalar.append(f"satır {no}: aynı (es, bul) satır {gorulen[(es, bul)]}'te de var")
            else:
                gorulen[(es, bul)] = no
                m.setdefault(es, []).append((bul, yerine, no))
        if hatalar:
            raise YapiHatasi("ek/maske.tsv: " + "; ".join(hatalar))
    for kurallar in m.values():
        kurallar.sort(key=lambda x: (-len(x[0]), x[2]))
    _maske_onbellek = m
    return m


def maskele(tum):
    """KVKK maskesini kayıtların gövde paragraflarına uygular (id/es hesaplandıktan SONRA çağrılır).
    Paragraf listeleri yerinde değişir: konu notunda k.paragraflar is n.notlar olduğu için ikisi birlikte
    maskelenir. '### ' ara başlıklarına dokunulmaz. (bulunan {(es, bul)}, değişiklik sayısı, kayıt sayısı) döndürür."""
    maske = maske_oku()
    bulunan, sayi, kayit = set(), 0, 0
    if not maske:
        return bulunan, sayi, kayit
    for k in tum:
        kurallar = maske.get(k.es)
        if not kurallar:
            continue
        once = sayi
        yeni = []
        for p in k.paragraflar:
            if not p.startswith("### "):
                ozgun = p
                for bul, yerine, _ in kurallar:
                    if bul in ozgun:
                        bulunan.add((k.es, bul))
                    c = p.count(bul)
                    if c:
                        sayi += c
                        p = p.replace(bul, yerine)
            yeni.append(p)
        k.paragraflar[:] = yeni
        k.metin = "\n\n".join(k.paragraflar)
        kayit += sayi > once
    return bulunan, sayi, kayit


def maske_eksikleri(bulunan):
    """Hiçbir kayıtta bulunamayan maske satırları: [(satır no, es)]."""
    return sorted((no, es) for es, kurallar in maske_oku().items() for bul, _, no in kurallar
                  if (es, bul) not in bulunan)


def _yukseklik(n):
    return 1 + max((_yukseklik(c) for c in n.cocuklar), default=-1)


def _numarala(n, bolum, yol, konu, derinlik):
    en = 3 if len(n.cocuklar) > 99 else 2
    for j, c in enumerate(n.cocuklar, 1):
        c.no = str(j).zfill(en)
        c.bolum = (bolum + "-" if bolum else "") + c.no
        c.dizin = c.no + "-" + slug(NUMARALAYICI.sub("", c.baslik))
        # en derindeki parça dosyasının yolu (<yol>/<kod>.<bölüm>.NNN.md) 200 karakteri aşacaksa dizin adı yalnız numaradır
        alt = 3 * _yukseklik(c)
        if len(yol + c.dizin) + 1 + alt + len(yol.split("/")[1]) + 1 + len(c.bolum) + alt + 7 > 195:
            c.dizin = c.no
        c.yol = yol + c.dizin + "/"
        c.konu = konu + [c.baslik]
        c.derinlik = derinlik + 1
        _numarala(c, c.bolum, c.yol, c.konu, c.derinlik)


def oku(d):
    """Bir derlemeyi okur: KONU ağacı, belge sırasıyla kayıtlar, sınıflayıcı günlüğü.
    id ve es maskelenmemiş metinden hesaplanır; ek/maske.tsv ardından uygulanır."""
    kod = d["kod"]
    if d.get("kaynak") == "veri":
        return oku_veri(d)
    with open(d["girdi"], encoding="utf-8", newline="") as f:
        ham = f.read()
    if "\r" in ham:
        raise YapiHatasi(f"{kod}: girdide CR satır sonu var")
    satirlar = unicodedata.normalize("NFC", ham).split("\n")
    if satirlar[0] != "---":
        raise YapiHatasi(f"{kod}: ön bilgi (front matter) yok")
    son = satirlar.index("---", 1)
    sayfa = None
    for s in satirlar[1:son]:
        m = re.match(r"sayfa:\s*(\d+)", s)
        if m:
            sayfa = int(m.group(1))
    if sayfa is None:
        raise YapiHatasi(f"{kod}: ön bilgide sayfa yok")
    gk, duzeyler = gecersiz_kil_oku(d["ad"])
    yamalar = satir_yamalarini_uygula(d, satirlar, son + 1)
    kokd = Dugum(0, "", None, 0)
    yigin = [kokd]
    dugumler, kayitlar, gunluk = [], [], []
    say = collections.Counter()
    acik = None                      # açık karar
    for i in range(son + 1, len(satirlar)):
        s = satirlar[i]
        if not s.strip():
            continue
        m = BASLIK.match(s) if s[0] == "#" else None
        uzun = UZUN_KUNYE.fullmatch(s) if d["yabanci_kunye"] and not m else None
        if uzun:
            t = uzun.group(1).strip()
            if yigin[-1] is kokd:
                raise YapiHatasi(f"{kod}: konu başlığından önce karar (satır {i + 1})")
            gunluk.append((i + 1, 0, "KUNYE", 7, t))
            say["KUNYE"] += 1
            acik = Kayit(t, yigin[-1], True, i + 1)
            yigin[-1].kayitlar.append(acik)
            kayitlar.append(acik)
        elif m:
            L, t = len(m.group(1)), m.group(2).strip()
            L = duzeyler.get(t, L)
            if "\t" in t:
                raise YapiHatasi(f"{kod}: başlıkta sekme var (satır {i + 1})")
            sinif, kural = siniflandir(L, t, acik is not None, d["yabanci_kunye"], gk)
            yabanci_basligi = sinif == "YABANCI"       # ek/<ad>.basliklar.tsv: yabancı mahkeme/hakem künyesi
            if yabanci_basligi:
                sinif = "KUNYE"
            if kural in (0, 6, 7):
                gunluk.append((i + 1, L, sinif, kural, t))
            if sinif == "ALT" and acik is None:
                raise YapiHatasi(f"{kod}: açık karar yokken ALT başlık (satır {i + 1}): {t}")
            say[sinif] += 1
            if sinif == "KONU":
                while yigin[-1].duzey >= L:
                    yigin.pop()
                n = Dugum(L, t, yigin[-1], i + 1)
                yigin[-1].cocuklar.append(n)
                yigin.append(n)
                dugumler.append(n)
                acik = None
            elif sinif == "KUNYE":
                if yigin[-1] is kokd:
                    raise YapiHatasi(f"{kod}: konu başlığından önce karar (satır {i + 1})")
                acik = Kayit(t, yigin[-1], kural == 7 or yabanci_basligi, i + 1)
                yigin[-1].kayitlar.append(acik)
                kayitlar.append(acik)
            elif sinif == "ALT":
                acik.paragraflar.append("### " + t)
                acik.alt_var = True
            else:                    # GOVDE: düz paragraf
                (acik.paragraflar if acik is not None else _notlar(yigin, kokd, kod, i)).append(t)
        else:
            (acik.paragraflar if acik is not None else _notlar(yigin, kokd, kod, i)).append(s.strip())
    # numaralama, yollar
    _numarala(kokd, "", f"md/{kod}/", [], 0)
    # kayıtlar: metin, es, id
    gorulen = collections.Counter()
    idler = set()
    konum = 0
    sira = 0
    tum = []
    for n in dugumler:
        if n.notlar:
            k = Kayit(None, n, False, n.satir)
            k.paragraflar = n.notlar
            k.tur = "konu-notu"
            k.sira = 0
            n.not_kaydi = k
            tum.append(k)
        for k in n.kayitlar:
            k.tur = ""
            sira += 1
            k.sira = sira
            tum.append(k)
    # belge sırası = ağacın ön-sıra gezintisi (bir düğümün kendi kararları alt başlıklarından önce gelir)
    if [k for k in tum if k.tur == ""] != kayitlar:
        raise YapiHatasi(f"{kod}: ağaç gezintisi belge sırasını vermiyor")
    for k in tum:
        konum += 1
        k.konum = konum
        k.metin = "\n\n".join(k.paragraflar)
        nm = norm(k.metin)
        k.es = sha16(nm) if nm else ""
        anahtar = k.dugum.bolum if k.kunye is None else norm(k.kunye)
        h = sha16(kod + "\x1f" + anahtar + "\x1f" + nm)
        gorulen[h] += 1
        k.id = f"{kod}:{h}" + (f"-{gorulen[h]}" if gorulen[h] > 1 else "")
        if k.id in idler:
            raise YapiHatasi(f"{kod}: yinelenen kimlik {k.id}")
        idler.add(k.id)
        if k.kunye is not None:
            k.k = kunye_coz(k.kunye, yabanci=k.yabanci, yabanci_olabilir=d["yabanci_kunye"])
            k.tur = k.k["tur"]
    # KVKK maskesi: kimlikler ve özetler yukarıda maskelenmemiş metinden hesaplandı, bundan sonrası maskeli
    maske_bulunan, maske_sayi, maske_kayit = maskele(tum)
    M = Model()
    M.maske_bulunan, M.maske_sayi, M.maske_kayit = maske_bulunan, maske_sayi, maske_kayit
    M.d, M.sayfa, M.kok, M.dugumler, M.kayitlar, M.tum, M.gunluk, M.say = \
        d, sayfa, kokd, dugumler, kayitlar, tum, gunluk, say
    M.yamalar = yamalar
    return M


_VERI = {}           # artımlı kip: depodaki üretilmiş verinin anlık görüntüsü (uret() veri/'yi silmeden önce alınır)
KUNYE_YENILENEN = collections.Counter()   # KARAR_KUNYE_YENILE=1: (kod, alan) -> değişen kayıt (oku() iki kez çağrılır)
_KUNYE_ALAN = ("tur", "mahkeme", "daire", "esas", "karar", "kararlar", "basvuru", "tarih", "yil", "not", "bayrak")


def _veri_ham(d):
    """(konular.tsv satırları, sayfa, sıkıştırılmış JSONL baytları); ilk çağrıda belleğe alınır."""
    kod = d["kod"]
    if "konular" not in _VERI:
        konular = collections.defaultdict(list)
        with open(os.path.join(KOK, "dizin", "konular.tsv"), encoding="utf-8", newline="") as f:
            sat = f.read().split("\n")
        if sat[0].split("\t") != TSV_KONU:
            raise YapiHatasi("artımlı: dizin/konular.tsv başlık satırı beklenen gibi değil")
        for x in sat[1:]:
            if x:
                c = x.split("\t")
                konular[c[0]].append(c)
        with open(os.path.join(KOK, "veri", "manifest.json"), encoding="utf-8") as f:
            manifest = {x["kod"]: x for x in json.load(f)["derlemeler"]}
        _VERI.update(konular=konular, manifest=manifest, jsonl={})
    derleme = _VERI["manifest"].get(kod)
    if derleme is None or not _VERI["konular"].get(kod):
        raise YapiHatasi(f"artımlı: {kod} veri/manifest.json ya da dizin/konular.tsv içinde yok")
    if derleme["surum"] != (d["surum"] or None):
        raise YapiHatasi(f"artımlı: {kod} için {d['ad']} kaynak girdisi gerekli; verideki sürüm farklı")
    jsonl = _VERI["jsonl"]
    if kod not in jsonl:
        with open(os.path.join(KOK, "veri", "kararlar", kod + ".jsonl.gz"), "rb") as f:
            jsonl[kod] = f.read()
        if hashlib.sha256(jsonl[kod]).hexdigest() != derleme["sha256"]:
            raise YapiHatasi(f"artımlı: {kod} kaynak verisi manifest ile tutmuyor")
    return _VERI["konular"][kod], derleme["sayfa"], jsonl[kod]


def _gunluk_ozet(d):
    """log/<ad>.log '=== yapi' bölümlerinden: (yamalar, sınıflayıcı günlüğü, sınıf sayıları, maske sayıları)."""
    yol = os.path.join(KOK, "log", d["ad"] + ".log")
    try:
        with open(yol, encoding="utf-8") as f:
            sat = f.read().split("\n")
    except OSError:
        raise YapiHatasi(f"artımlı: {d['kod']}: log/{d['ad']}.log yok")
    bolum, yamalar, gunluk, say, maske = None, [], [], None, None
    for x in sat:
        if x.startswith("=== yapi"):
            bolum = x
            continue
        if bolum is None or not x or x.startswith("#") or x == "(yok)":
            continue
        if bolum == "=== yapi satirlar":
            no, eski, yeni = x.split("\t")
            yamalar.append((int(no), eski, yeni))
        elif bolum == "=== yapi basliklar":
            s_, L, sinif, kural, t = x.split("\t", 4)
            gunluk.append((int(s_), int(L), sinif, int(kural), t))
        elif bolum == "=== yapi":
            m = re.fullmatch(r"KONU: (\d+)  KUNYE: (\d+)  ALT: (\d+)  GOVDE: (\d+)", x)
            if m:
                say = collections.Counter(dict(zip(("KONU", "KUNYE", "ALT", "GOVDE"), map(int, m.groups()))))
            m = re.fullmatch(r"KVKK maskesi \(ek/maske\.tsv\): (\d+) değişiklik, (\d+) kayıt", x)
            if m:
                maske = (int(m.group(1)), int(m.group(2)))
    if say is None or maske is None:
        raise YapiHatasi(f"artımlı: {d['kod']}: log/{d['ad']}.log '=== yapi' bölümü eksik")
    return yamalar, gunluk, say, maske


def oku_veri(d):
    """Artımlı kip: girdisi (ara/) olmayan derlemeyi depodaki üretilmiş verisinden oku() ile aynı modele kurar.
    Metin zaten maskelidir. Ek maskeleme gerekirse özgün girdi istenir."""
    kod = d["kod"]
    konu_sat, sayfa, gzb = _veri_ham(d)
    kokd = Dugum(0, "", None, 0)
    bolumden, dugumler = {"": kokd}, []
    for c in konu_sat:                 # kod duzey bolum yol baslik ara karar dosya bayt ust (ön-sıra)
        ust = bolumden.get(c[9])
        if ust is None:
            raise YapiHatasi(f"artımlı: {kod}: konular.tsv {c[2]} üst bölümü ({c[9]}) yok")
        n = Dugum(int(c[1]), c[4], ust, 0)
        ust.cocuklar.append(n)
        dugumler.append(n)
        bolumden[c[2]] = n
    _numarala(kokd, "", f"md/{kod}/", [], 0)
    for n, c in zip(dugumler, konu_sat):
        if n.bolum != c[2] or str(n.derinlik) != c[1] or (c[3] and n.yol != c[3]):
            raise YapiHatasi(f"artımlı: {kod}: konu ağacı konular.tsv ile tutmuyor ({c[2]})")
    with gzip.open(io.BytesIO(gzb), "rt", encoding="utf-8", newline="\n") as f:
        kayitlar_ham = [json.loads(x) for x in f if x.strip()]
    tum, kayitlar = [], []
    for o in kayitlar_ham:
        n = bolumden.get(o["bolum"])
        if n is None or n is kokd:
            raise YapiHatasi(f"artımlı: {kod}: {o['id']} bölümü ({o['bolum']}) konu ağacında yok")
        par = o["metin"].split("\n\n") if o["metin"] else []
        if o["tur"] == "konu-notu":
            if n.not_kaydi is not None or n.kayitlar:
                raise YapiHatasi(f"artımlı: {kod}: {o['id']} konu notu sırası beklenmedik")
            k = Kayit(None, n, False, 0)
            n.notlar = par
            k.paragraflar = n.notlar
            k.tur = "konu-notu"
            n.not_kaydi = k
        else:
            k = Kayit(o["kunye"], n, o["tur"] == "yabanci", 0)
            k.paragraflar = par
            k.alt_var = any(p.startswith("### ") for p in par)
            for yabanci in (k.yabanci, not k.yabanci):
                try:
                    r = kunye_coz(o["kunye"], yabanci=yabanci, yabanci_olabilir=d["yabanci_kunye"])
                except YapiHatasi:     # öteki yorumla çözülemeyen künye: eşleşme yok
                    continue
                if all((r[a] or None) == o[a] if a not in ("kararlar", "yil", "bayrak") else r[a] == o[a]
                       for a in _KUNYE_ALAN) and r["anahtarlar"][0] == o["anahtar"]:
                    break
            else:
                yabanci = o["tur"] == "yabanci"
                r = kunye_coz(o["kunye"], yabanci=yabanci, yabanci_olabilir=d["yabanci_kunye"])
                if os.environ.get("KARAR_KUNYE_YENILE") != "1" or r["tur"] != o["tur"]:
                    raise YapiHatasi(f"artımlı: {kod}: {o['id']} künyesi yeniden ayrıştırılınca kayıttakiyle tutmuyor "
                                     "(ayrıştırıcıyı bilerek değiştirdiyseniz bir kez KARAR_KUNYE_YENILE=1 verin)")
                for a in _KUNYE_ALAN:
                    if (r[a] or None) != (o[a] or None):
                        KUNYE_YENILENEN[(kod, a)] += 1
            k.yabanci, k.k, k.tur = yabanci, r, r["tur"]
            n.kayitlar.append(k)
            kayitlar.append(k)
        k.sira, k.id, k.es, k.metin = o["sira"], o["id"], o["es"], o["metin"]
        tum.append(k)
    sira = [k for n in dugumler for k in ([n.not_kaydi] if n.not_kaydi else []) + n.kayitlar]
    if sira != tum:
        raise YapiHatasi(f"artımlı: {kod}: kayıt sırası ağacın ön-sıra gezintisiyle tutmuyor")
    for j, k in enumerate(tum, 1):
        k.konum = j
    for n, c in zip(dugumler, konu_sat):
        if str(len(n.kayitlar)) != c[6]:
            raise YapiHatasi(f"artımlı: {kod}: {n.bolum} karar sayısı konular.tsv ile tutmuyor")
    yamalar, gunluk, say, (m_sayi, m_kayit) = _gunluk_ozet(d)
    if say["KUNYE"] != len(kayitlar) or say["KONU"] != len(dugumler):
        raise YapiHatasi(f"artımlı: {kod}: log/{d['ad']}.log sayıları veriyle tutmuyor")
    # maske: önceden uygulanmış satırlar metinde artık yok; bu derlemenin es değerlerine ait her satır
    # 'bulunmuş' sayılır. Metinde hâlâ geçen bir eşleşme varsa üretimi durdur.
    bulunan, sayi, kayit = maskele(tum)
    if sayi:
        raise YapiHatasi(f"{kod}: maskeli veride açık eşleşme var. Yeni maske için özgün ara/ girdisi gerekli.")
    maske = maske_oku()
    for k in tum:
        for bul, _, _ in maske.get(k.es, ()):
            bulunan.add((k.es, bul))
    M = Model()
    M.maske_bulunan, M.maske_sayi, M.maske_kayit = bulunan, m_sayi, m_kayit
    M.d, M.sayfa, M.kok, M.dugumler, M.kayitlar, M.tum, M.gunluk, M.say = \
        d, sayfa, kokd, dugumler, kayitlar, tum, gunluk, say
    M.yamalar = yamalar
    return M


def _notlar(yigin, kokd, kod, i):
    if yigin[-1] is kokd:
        raise YapiHatasi(f"{kod}: ilk başlıktan önce metin (satır {i + 1})")
    return yigin[-1].notlar


# ----------------------------------------------------------------------------- yumuşak satır kırma

_CUMLE = re.compile(r'(?<=[.;:!?…]) (?=[A-ZÇĞİÖŞÜ0-9"“(])')
_BLOK_BASI = re.compile(r"(?:[-+*>#=]|\d+[.)])(?: |$)")


def sar(satir, sinir=SAR_SINIR):
    """Uzun satırı cümle sonlarından tek satır sonuyla böler (boş satır yok: aynı paragraf kalır)."""
    n = len(satir)
    if n <= sinir:
        return satir
    aday = [m.start() for m in _CUMLE.finditer(satir)]
    yildiz = [m.start() for m in re.finditer(r"\*\*", satir)]

    def uygun(p):
        return (bisect.bisect_left(yildiz, p) % 2 == 0 and not _BLOK_BASI.match(satir, p + 1)
                and satir[p - 1] != " " and satir[p + 1:p + 2] != " ")
    parcalar, bas = [], 0
    while n - bas > sinir:
        ust = bas + sinir
        kes = -1
        j = bisect.bisect_right(aday, ust) - 1
        while j >= 0 and aday[j] > bas:
            if uygun(aday[j]):
                kes = aday[j]
                break
            j -= 1
        if kes < 0:
            p = satir.rfind(" ", bas + 1, ust + 1)
            while p > bas:
                if uygun(p):
                    kes = p
                    break
                p = satir.rfind(" ", bas + 1, p)
        if kes < 0:
            break
        parcalar.append(satir[bas:kes])
        bas = kes + 1
    parcalar.append(satir[bas:])
    return "\n".join(parcalar)


def blok_yaz(k):
    """Bir kararın parça dosyasındaki metni ('## künye' + paragraflar), sonunda boş satırla."""
    b = [] if k.kunye is None else ["## " + k.kunye]
    b.extend(sar(p) for p in k.paragraflar)
    return "".join(x + "\n\n" for x in b)


# ----------------------------------------------------------------------------- parçalama

def bildirim(d, n, parca=None, sira=None):
    s = f'> {DERLEYEN}, "{d["baslik"]}" › ' + " › ".join(n.konu)
    if parca:
        s += f" · parça {parca}"
    if sira:
        s += f" · sıra {sira}"
    return s + ". " + KISA_UYARI


def on_bilgi(d, n, parca, sira, karar_sayisi, onceki, sonraki):
    fm = ["---", "derleme: " + yq(d["baslik"]), "kod: " + d["kod"], "surum: " + yq(d["surum"]),
          "derleyen: " + yq(DERLEYEN_FM), "konu:"]
    fm += ["  - " + yq(t) for t in n.konu]
    fm += ["bolum: " + yq(n.bolum), "parca: " + yq(parca), "sira: " + yq(sira), f"karar_sayisi: {karar_sayisi}"]
    if onceki:
        fm.append("onceki: " + yq(onceki))
    if sonraki:
        fm.append("sonraki: " + yq(sonraki))
    fm += ["kaynak_pdf: " + yq(d["kaynak_pdf"]), "uyari: " + yq(UYARI), "---", ""]
    return "\n".join(fm) + "\n"


ORNEK_KOD = "faiz-c6"  # AGENTS.md'deki örnek atıf ve künye aramasının derlemesi (güncel olmalı)
DOSYA_SINIR = 49500   # md/ parça dosyası tavanı (bağlantı satırları hariç); bkz. --dogrula 2


class Devam:
    """Dosya sınırını aşan bir kararın paragraf sınırından kesilmiş parçası. İlk parça '## künye' ile başlar;
    sonrakiler başlıksız sürer (gidiş-dönüşte önceki karara eklenir)."""
    __slots__ = ("kayit", "blok", "ilk", "kunye", "id", "sira", "paragraflar")

    def __init__(self, kayit, blok, ilk):
        self.kayit, self.blok, self.ilk = kayit, blok, ilk
        self.kunye = kayit.kunye if ilk else None
        self.id = kayit.id if ilk else None
        self.sira = kayit.sira
        self.paragraflar = True


def devam_bol(k):
    birim = [] if k.kunye is None else ["## " + k.kunye + "\n\n"]
    birim += [sar(p) + "\n\n" for p in k.paragraflar]
    assert "".join(birim) == k.blok
    out, simdi, boy = [], [], 0
    for x in birim:
        bx = len(x.encode("utf-8"))
        if simdi and boy + bx > HEDEF and not (len(simdi) == 1 and simdi[0].startswith("## ")):
            out.append("".join(simdi))
            simdi, boy = [], 0
        simdi.append(x)
        boy += bx
    out.append("".join(simdi))
    return [Devam(k, b, j == 0) for j, b in enumerate(out)]


def paketle(n, d):
    """Bir yaprağın (düğümün kendi kararları) dosyalara dağıtımı: [[kayıt, ...], ...]."""
    birimler, bekleyen = [], []
    if n.not_kaydi is not None:
        bekleyen.append(n.not_kaydi)
    for k in n.kayitlar:
        bekleyen.append(k)
        if k.paragraflar:              # metinsiz künye kendinden sonraki birime yapışır
            birimler.append(bekleyen)
            bekleyen = []
    if bekleyen:
        birimler.append(bekleyen)
    if not birimler:
        return []
    bas = len(("# " + n.baslik + "\n\n" + bildirim(d, n, "0000/0000", "000000-000000") + "\n\n").encode("utf-8"))
    # tek başına dosya sınırını (49.500 bayt) aşan karar paragraf sınırından ardışık dosyalara bölünür
    ad0 = f"{d['kod']}.{n.bolum}.0000.md"
    fm0 = len(on_bilgi(d, n, "0000/0000", "000000-000000", 9999, ad0, ad0).encode("utf-8"))
    yeni = []
    for b in birimler:
        k = b[-1]
        if k.kunye is not None and fm0 + bas + sum(len(x.blok.encode("utf-8")) for x in b) > DOSYA_SINIR:
            parcalar = devam_bol(k)
            yeni.append(b[:-1] + [parcalar[0]])
            yeni.extend([x] for x in parcalar[1:])
        else:
            yeni.append(b)
    birimler = yeni
    dosyalar, simdi, boy = [], [], bas
    for b in birimler:
        bb = sum(len(k.blok.encode("utf-8")) for k in b)
        if simdi and boy + bb > HEDEF:
            dosyalar.append((boy, simdi))
            simdi, boy = [], bas
        simdi.extend(b)
        boy += bb
    dosyalar.append((boy, simdi))
    # kuyruk kuralı: tavan, ön bilgi dahil bütün dosya için uygulanır ("en çok 48 KB" sözü tutsun diye)
    ad = f"{d['kod']}.{n.bolum}.0000.md"
    fm = len(on_bilgi(d, n, "0000/0000", "000000-000000", 9999, ad, ad).encode("utf-8"))
    if len(dosyalar) >= 2 and dosyalar[-1][0] < KUYRUK and fm + dosyalar[-2][0] + dosyalar[-1][0] - bas <= TAVAN:
        son = dosyalar.pop()
        onceki = dosyalar.pop()
        dosyalar.append((onceki[0] + son[0] - bas, onceki[1] + son[1]))
    return [x[1] for x in dosyalar]


def yaz(kok, goreli, metin):
    yol = os.path.join(kok, goreli)
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    veri = metin.encode("utf-8") if isinstance(metin, str) else metin
    with open(yol, "wb") as f:
        f.write(veri)
    return len(veri)


def baglantili_blok(k, baglantilar, uyarilar=None):
    """Doğrulanmış Bedesten bağlantısı varsa künyenin altına ekler. Parçalama bağlantısız blokla yapılır,
    böylece bağlantı eklemek dosya sınırlarını değiştirmez (bkz. araclar/bedesten_bagla.py)."""
    url = baglantilar.get(getattr(k, "id", None)) if k.kunye is not None else None
    if not url:
        return k.blok
    bas = "## " + k.kunye + "\n\n"
    assert k.blok.startswith(bas)
    uyari = (uyarilar or {}).get(getattr(k, "id", None))
    return bas + bedesten_bagla.baglanti_satiri(url, uyari) + "\n\n" + k.blok[len(bas):]


def parcalari_yaz(M, kok, baglantilar=None, uyarilar=None):
    """md/<kod>/ altındaki parça dosyalarını yazar; kayıtlara dosya ve satır atar."""
    baglantilar = baglantilar or {}
    d = M.d
    kod = d["kod"]
    for k in M.tum:
        k.blok = blok_yaz(k)
    toplam_dosya = toplam_bayt = 0
    boyutlar = []
    for n in M.dugumler:
        paket = paketle(n, d)
        en = max(3, len(str(len(paket))))
        adlar = [f"{kod}.{n.bolum}.{str(j).zfill(en)}.md" for j in range(1, len(paket) + 1)]
        for j, kayitlar in enumerate(paket):
            kararlar = [k for k in kayitlar if k.kunye is not None]
            sira = f"{kararlar[0].sira}-{kararlar[-1].sira}" if kararlar else ""
            parca = f"{j + 1}/{len(paket)}"
            fm = on_bilgi(d, n, parca, sira, len(kararlar), adlar[j - 1] if j > 0 else None,
                          adlar[j + 1] if j + 1 < len(paket) else None)
            if isinstance(kayitlar[0], Devam) and not kayitlar[0].ilk:   # metin önceki parçadaki kararın devamıdır
                bas = kayitlar[0].kayit
                fm = fm[:-len("---\n\n")] + "devam: " + yq(f"{bas.kunye} (sıra {bas.sira})") + "\n---\n\n"
            parcalar = [fm, "# " + n.baslik + "\n\n",
                        bildirim(d, n, parca, sira) + "\n\n"]
            satir = sum(p.count("\n") for p in parcalar) + 1
            goreli = n.yol + adlar[j]
            for k in kayitlar:
                if isinstance(k, Devam):
                    if k.ilk:
                        k.kayit.dosya, k.kayit.satir = goreli, satir
                else:
                    k.dosya, k.satir = goreli, satir
                blok = baglantili_blok(k, baglantilar, uyarilar)
                parcalar.append(blok)
                satir += blok.count("\n")
            metin = "".join(parcalar).rstrip("\n") + "\n"
            b = yaz(kok, goreli, metin)
            n.dosyalar.append(adlar[j])
            n.bayt += b
            boyutlar.append(b)
            toplam_dosya += 1
            toplam_bayt += b
    # alt ağaç toplamları
    def topla(n):
        n.top_karar, n.top_dosya = len(n.kayitlar), len(n.dosyalar)
        for c in n.cocuklar:
            topla(c)
            n.top_karar += c.top_karar
            n.top_dosya += c.top_dosya
    for c in M.kok.cocuklar:
        topla(c)
    M.dosya_sayisi, M.bayt, M.boyutlar = toplam_dosya, toplam_bayt, boyutlar


# ----------------------------------------------------------------------------- 00-icindekiler.md

def dizin_satiri(n, girinti, taban):
    """taban: bağlantıların göreli olduğu dizinden md/<kod>/ köküne ek yok (hep md/<kod>/ içinde)."""
    ad = n.baslik
    if n.dosyalar:
        ad = f"[{ad}]({n.yol[len(taban):]}{n.dosyalar[0]})"
    if n.cocuklar and n.dosyalar:
        say = f"{binlik(len(n.kayitlar))} karar · {len(n.dosyalar)} dosya; alt başlıklarıyla {binlik(n.top_karar)} karar"
    elif n.cocuklar:
        say = f"alt başlıklarıyla {binlik(n.top_karar)} karar · {binlik(n.top_dosya)} dosya"
    elif not n.dosyalar:
        say = BOS_BASLIK
    else:
        say = f"{binlik(len(n.kayitlar))} karar · {len(n.dosyalar)} dosya"
    return f"{'  ' * girinti}- {ad} — {say}"


def _dosyali(n):
    return bool(n.dosyalar) or any(_dosyali(c) for c in n.cocuklar)


def icindekiler_yaz(M, kok):
    d = M.d
    kod = d["kod"]
    taban = f"md/{kod}/"
    fm = "\n".join([
        "---", "derleme: " + yq(d["baslik"]), "kod: " + kod, "surum: " + yq(d["surum"]),
        "derleyen: " + yq(DERLEYEN_FM), "alan: " + yq(d["alan"]), f"sayfa: {M.sayfa}",
        f"karar_sayisi: {len(M.kayitlar)}", f"dosya_sayisi: {M.dosya_sayisi}",
        "kaynak_pdf: " + yq(d["kaynak_pdf"]), "paylasim: " + yq(d["paylasim"]),
        "surum_tarihi: " + yq(SURUM_TARIHI), "dogrulama: " + yq(d["dogrulama"]), "durum: " + yq(d["durum"]),
        "uyari: " + yq(UYARI), "---", ""]) + "\n"
    not_ = (f'> {DERLEYEN}, "{d["tam_ad"]}" · {binlik(M.sayfa)} sayfa · {binlik(len(M.kayitlar))} karar · '
            f'{binlik(M.dosya_sayisi)} dosya. {KISA_UYARI}')
    if d["durum"] == "eski-surum":
        not_ += f" ESKİ SÜRÜM; güncel hâli: {d['guncel']} ([md/{d['yerine']}/](../{d['yerine']}/00-icindekiler.md))."
    aciklama = ("Bağlantı, başlığın ilk parça dosyasına gider; sonraki parçalar dosyanın `sonraki` alanındadır. "
                "Bağlantısız başlıkların kendi kararı yoktur, kararlar alt başlıklarındadır.")
    if any(not n.dosyalar and not n.cocuklar for n in M.dugumler):
        aciklama += (f" \"{BOS_BASLIK}\" yazan başlığın altında kaynakta karar da alt başlık da yoktur; "
                     f"dizini yoktur.")

    def agac(n, girinti, en_derin=None):
        out = [dizin_satiri(n, girinti, taban)]
        if en_derin is None or n.derinlik < en_derin:
            for c in n.cocuklar:
                out.extend(agac(c, girinti + 1, en_derin))
        return out
    satirlar = []
    for c in M.kok.cocuklar:
        satirlar.extend(agac(c, 0))
    tam = fm + f"# {d['baslik']}\n\n{not_}\n\n{aciklama}\n\n" + "\n".join(satirlar) + "\n"
    dosyalar = {}
    if len(tam.encode("utf-8")) <= DIZIN_TAVAN:
        dosyalar["00-icindekiler.md"] = tam
    else:
        satirlar = []
        for c in M.kok.cocuklar:
            alt = f"00-icindekiler-{c.no}.md"
            ilk = agac(c, 0, 2)
            if any(g.cocuklar for g in c.cocuklar):
                bas = (fm + f"# {d['baslik']}: {c.baslik}\n\n{not_}\n\n"
                       f"[Derlemenin ana dizini](00-icindekiler.md). {aciklama}\n\n" + agac(c, 0, c.derinlik)[0] + "\n")
                # bölümün dizini de sınırı aşarsa alt başlık sınırlarından parçalara ayrılır: -<NN>-1.md, -<NN>-2.md
                parcalar = [bas]
                for g in c.cocuklar:
                    blok = "\n".join(agac(g, 1)) + "\n"
                    if parcalar[-1] != bas and len((parcalar[-1] + blok).encode("utf-8")) > DIZIN_TAVAN:
                        parcalar.append(bas)
                    parcalar[-1] += blok
                if len(parcalar) == 1:
                    ilk[0] += f" · [tüm alt başlıklar]({alt})"
                    dosyalar[alt] = parcalar[0]
                else:
                    adlar = [f"{alt[:-3]}-{j}.md" for j in range(1, len(parcalar) + 1)]
                    ilk[0] += " · tüm alt başlıklar: " + ", ".join(f"[{j}]({a})" for j, a in enumerate(adlar, 1))
                    dosyalar.update(zip(adlar, parcalar))
            satirlar.extend(ilk)
        dosyalar["00-icindekiler.md"] = (
            fm + f"# {d['baslik']}\n\n{not_}\n\n{aciklama} Bu dizinde ilk iki düzey vardır; her ana bölümün "
            f"bütün alt başlıkları \"tüm alt başlıklar\" bağlantısındaki dosyadadır.\n\n" + "\n".join(satirlar) + "\n")
    for ad, metin in dosyalar.items():
        yaz(kok, taban + ad, metin)
    return sorted(dosyalar)


# ----------------------------------------------------------------------------- kayıt nesnesi, TSV, JSONL

def kayit_nesnesi(k, d, tekrar):
    n = k.dugum
    ts, tn, tk = tekrar.get((d["kod"], k.konum), (0, 0, []))
    o = {"id": k.id, "kod": d["kod"], "derleme": d["baslik"], "surum": d["surum"] or None, "alan": d["alan"],
         "bolum": n.bolum, "konu": n.konu, "konu_yolu": " > ".join(n.konu), "sira": k.sira}
    if k.kunye is None:
        o.update({"tur": "konu-notu", "kunye": None, "mahkeme": None, "daire": None, "esas": None, "karar": None,
                  "kararlar": [], "basvuru": None, "tarih": None, "yil": None, "not": None, "anahtar": None,
                  "bayrak": []})
    else:
        r = k.k
        o.update({"tur": r["tur"], "kunye": k.kunye, "mahkeme": r["mahkeme"] or None, "daire": r["daire"] or None,
                  "esas": r["esas"] or None, "karar": r["karar"] or None, "kararlar": r["kararlar"],
                  "basvuru": r["basvuru"] or None, "tarih": r["tarih"] or None, "yil": r["yil"],
                  "not": r["not"] or None, "anahtar": r["anahtarlar"][0], "bayrak": r["bayrak"]})
    o.update({"metin": k.metin, "metin_var": bool(k.metin), "kisaltma_var": "…" in k.paragraflar, "es": k.es,
              "tekrar_sira": ts, "tekrar_sayisi": tn, "tekrar_konular": tk, "dosya": k.dosya, "satir": k.satir,
              "atif": d["atif"], "paylasim": d["paylasim"]})
    assert list(o) == SEMA_ANAHTARLARI
    return o


def json_satir(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def kararlar_tsv(M, tekrar):
    d = M.d
    out = ["\t".join(TSV_KARAR)]
    for k in M.kayitlar:
        r = k.k
        if "\t" in k.kunye or "\n" in k.kunye:
            raise YapiHatasi(f"{d['kod']}: künyede sekme ya da satır sonu")
        ts = tekrar.get((d["kod"], k.konum), (0, 0, []))[0]
        for j, a in enumerate(r["anahtarlar"]):
            karar = r["kararlar"][j] if r["kararlar"] else ""
            yil = r["yil"]
            if not r["tarih"] and len(r["kararlar"]) > 1:      # çok kararlı künyede her satır kendi kararının yılı
                yil = int(karar[:4]) if karar[:4].isdigit() else None
                if yil is not None and not YIL_ALT <= yil <= int(SURUM_TARIHI[:4]):
                    yil = None
            out.append("\t".join([
                str(k.sira), k.id, k.kunye, a, r["tur"], r["mahkeme"], r["daire"], r["esas"], karar, r["tarih"],
                str(yil) if yil else "", "1" if k.metin else "0", str(len(k.metin.encode("utf-8"))),
                k.es, str(ts), k.dosya, str(k.satir)]))
    return "\n".join(out) + "\n"


def gz(veri):
    b = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=b, compresslevel=9, mtime=0) as g:
        g.write(veri)
    return b.getvalue()


# ----------------------------------------------------------------------------- kılavuz metinleri

RESMI = ("karararama.yargitay.gov.tr, emsal.uyap.gov.tr, karararama.danistay.gov.tr, "
         "kararlarbilgibankasi.anayasa.gov.tr, mevzuat.gov.tr")
SON_CUMLE = (f"Bu metinler Av. Hakan Dimdik'in derlemelerinden seçme alıntılardır; kararın tam metnini ve "
             f"güncelliğini resmî kaynaktan doğrulayın ({RESMI}). Hukuki görüş değildir.")


def hukuki_dogruluk(S):
    return f"""- Metinler derleyenin seçtiği ALINTILARDIR, kararın tamamı değildir. Tek başına `…` satırı atlanmış metni, metin içindeki `...` gizlenmiş adı gösterir.{S.get('maske_cumle', '')}
- Çoğu künyede esas ve tarih yoktur (yalnız %{sayi_eki(S['esas_yuzde'], True)} E. vardır). Olmayan esas numarasını, tarihi, daireyi eklemeyin, künyeyi düzeltmeyin; bu depoda bulamadığınız bir kararı bu depoya dayandırmayın.
- Alıntıdan kararın sonucu (onama, bozma) çıkmıyorsa sonucu bilmediğinizi söyleyin.
- Altında metin olmayan künyeye ({binlik(S['metinsiz'])} tane) kaynak metin koymamıştır (çoğu art arda sıralanmış seri karar); önceki ya da sonraki metni onlara mal etmeyin.
- Aynı alıntı birden çok konuda, aynı paragraf birçok künyenin altında tekrar eder (kayıtların yaklaşık %{sayi_eki(S['tekrar_yuzde'])} kopyadır). Künye sayısı bağımsız karar sayısı değildir; `es` değeri aynı olanları bir kez sayın.
- Konu başlıkları derleyenin tasnifidir, mahkemenin cümlesi değildir.
- `[UYAP – Kararın tam metni]` bağlantısı eşleştirilmiş metadata'dır. Sonunda `⚠` varsa Bedesten künye tarihi hüküm tarihine uymuyor: metni bu künyenin tam metni saymayın, uyarıyı aktarın.
- Merciin düzeyini her zaman belirtin (İBK, HGK, daire, BAM, ilk derece, yabancı/hakem). Çelişen alıntılar varsa ikisini de gösterin, yeni tarihliyi belirtin.
- Kararın güncelliği (içtihat, kanun değişikliği, sonraki İBK) bu depodan anlaşılamaz; bunu söyleyin. `ESKİ SÜRÜM` işaretli derlemeyi yalnız kullanıcı isterse kullanın.
- Bulamazsanız "derlemelerde bulamadım" deyin; genel bilgi veriyorsanız derleme dışı olduğunu ayırın.
- Her hukuki yanıtın sonuna şunu ekleyin: "{SON_CUMLE}"
"""


def agents_md(S, kisa_dizin=False):
    # 2. adımdaki `cut -f1,3,5,7,8` ve sütun adları dizin şemasıyla birlikte değişmeli
    assert [TSV_KONU[i - 1] for i in (1, 3, 4, 5, 7, 8)] == ["kod", "bolum", "yol", "baslik", "karar", "dosya"]
    dizin_tanimi = "alanlara göre içindekiler bağlantıları" if kisa_dizin else "hukuk alanına göre, ana bölümleriyle"
    return f"""# Karar Derlemeleri: yapay zekâ araçları için kılavuz

## Bu depo nedir
Av. Hakan Dimdik'in (x.com/hakandimdik) hazırlayıp X'te paylaştığı {S['derleme']} emsal karar derlemesinin Markdown çevirisi: {binlik(S['sayfa'])} sayfa, yaklaşık {S['bin']} bin karar alıntısı. Seçim, tasnif ve başlıklar derleyenin emeğidir; depo yalnız biçim dönüştürür. Son güncelleme {S['tarih_tr']}. Sonraki kararlar ve mevzuat değişiklikleri kapsam dışıdır.

## Yerleşim
- `dizin/derlemeler.md`: {S['derleme']} derleme, {dizin_tanimi}. İlk okunacak dosya.
- `md/<kod>/00-icindekiler.md`: bir derlemenin konu başlıkları, karar ve dosya sayılarıyla.{S['iki_duzey']}
- `md/<kod>/<NN-konu>/…/<kod>.<bölüm>.<NNN>.md`: metin. Her dosya tek konudur, en çok {S['kb']} KB. `#` konu başlığı, `##` karar künyesi; künyenin altındaki paragraflar o karardan alıntıdır. Paragraf sınırı boş satırdır.
- `dizin/konular.tsv`: bütün konu başlıkları. `ara` sütunu sadeleştirilmiş konu yoludur.
- `dizin/kararlar/<kod>.tsv`: her künye numarası için bir satır (mahkeme, daire, karar no, yıl, dosya, satır). `anahtar` sütunu `<tür>|<birim>|k<karar no>` biçimindedir (ör. `3hd`, `hgk`, `istanbul-bam-12hd`).
- `veri/kararlar/<kod>.jsonl.gz`: aynı içerik kayıt kayıt (RAG ve analiz için). Önce `veri/README.md`; kararları ayıklamak için `md/` altını ayrıştırmayın.
- `araclar/ara.py`: Türkçe harfe duyarsız, tekrarları birleştiren arama.

## En az belirteçle nasıl bulunur
1. Konu belliyse: `dizin/derlemeler.md` → ilgili `00-icindekiler.md` → dosya. Üç{S['dort_okuma']} okuma yeter.
2. Kavram araması: `python3 araclar/ara.py "icra inkar tazminati" likit`. Seçenekler: `-b` yalnız künye ve konu başlığında, `-c` yalnız sayılar, `-d kira` derleme, `-m hgk` merci, `-y 2020-` yıl, `-e` eski sürümler de, `-h` hepsi. Başlıklarda: `rg -i 'gorevli mahkeme' dizin/konular.tsv | cut -f1,3,5,7,8` (4. sütun yol).
3. Künye araması: `rg -w '{S['ornek_anahtar_rg']}' dizin/kararlar/`; yalnız numarayla `rg -w '{S['ornek_anahtar']}' dizin/kararlar/` (`-w` şart) ya da `python3 araclar/ara.py -b "HGK 2021/164 K."`. Satırdaki `dosya` ve `satir` ile yalnız o kararı okuyun.
4. Ham `rg`: `rg -i` Türkçe harfleri eşlemez. `[iİıI]`, `[aâ]`, `['’]` sınıflarını yazın; önce `rg -c` ile sayın; çıktıyı `rg -o '.{{0,150}}DESEN.{{0,150}}' -m 5` ile sınırlayın.
5. Bir dosyadaki kararlar: `rg -n '^## ' <dosya>`.
6. `dizin/*.tsv` dosyalarını baştan sona okumayın, yalnız aratın. Çok dosyada önce aramayla daraltın, kaçını okuduğunuzu söyleyin.
7. Kabuk yoksa (web'den okuma): `dizin/derlemeler.md` → `md/<kod>/00-icindekiler.md` → oradaki bağlantı; `sonraki` yalnız aynı konunun parçalarını bağlar. Yükleme ciltleri: `python3 araclar/cilt.py <kod>`; ciltteki `[kod:no]` sıra numarasıdır, künye değildir.

## Nasıl atıf yapılır
`<künye, dosyada yazdığı gibi> — Av. Hakan Dimdik, "<derleme adı>" (<sürüm>), <konu yolu>; <dosya yolu>`
Örnek: `{S['ornek_atif']}`
Sürüm yoksa ya da adın içindeyse parantez yazılmaz; konu yolu numaralarla kısaltılabilir ({S['ornek_kisa_yol']}), dosya yolu tam yazılır.
Alıntıyı tırnak içinde, kelimesi kelimesine verin; özetliyorsanız özet olduğunu söyleyin. Dosya yolu ve sıra numarası sürüme özgüdür. Derleyenin adı her zaman anılır.

## Hukuki doğruluk (zorunlu)
{hukuki_dogruluk(S)}
## Atıf ve haklar
Derlemelerin bu depoda Markdown ve veri biçiminde yayımlanmasına Av. Hakan Dimdik izin vermiştir; haklar derleyene aittir. Türetilen her çıktıda kaynak gösterin: Av. Hakan Dimdik, "<derlemenin adı>", X (@hakandimdik), {SURUM_TARIHI[:4]}.

## Depoyu değiştirirken
`md/`, `dizin/`, `veri/` üretilmiştir, elle düzenlemeyin; `yapi.py` ya da `derlemeler.tsv` değişir. Tam üretimi (`python3 yapi.py`, sonra `--dogrula`) `ek/maske.tsv` gerektiğinden depo sahibi yapar (`KARAR_MASKESIZ` yasak); klonda `python3 yapi.py --belgeler` ve `test_*.py` yeter. Künye ve alıntı metnine dokunmayın: yazım hatası düzeltmek, esas numarası eklemek, tekrarları silmek yasaktır. Gömme (embedding), veritabanı, yapay zekâ özeti eklemeyin.
"""


def talimat_txt():
    return f"""Bu kaynaklar Av. Hakan Dimdik'in (x.com/hakandimdik) emsal karar derlemeleridir. Yanıt verirken:

1. Künyeyi (ör. Yargıtay 3. HD 2018/6854 K.) dosyada yazdığı gibi aktar. Olmayan esas numarasını, tarihi, daireyi ekleme; künyeyi düzeltme.
2. Metinler derleyenin seçtiği alıntılardır, kararın tamamı değildir. Alıntıyı tırnak içinde, kelimesi kelimesine ver; özetliyorsan özet olduğunu söyle.
3. Tek başına "…" satırı atlanmış metni, metin içindeki "..." gizlenmiş adı gösterir.
4. Altında metin olmayan künyeye kaynak metin koymamıştır (çoğu art arda sıralanmış seri karardır; hangi komşu alıntıyı paylaştığı yazmaz). Onu alıntısız an; önceki ya da sonraki metni ona mal etme.
5. Aynı paragraf birçok künyenin altında tekrar edebilir; künye sayısı bağımsız karar sayısı değildir.
6. Her atıfta derleyeni ve derlemeyi an: Av. Hakan Dimdik, "<derleme adı>", konu başlığı.
7. Kaynaklarda yoksa "derlemelerde bulamadım" de; genel bilgiyle doldurma.
8. Her yanıtın sonuna ekle: "{SON_CUMLE}"
"""


def llms_txt():
    ham = f"https://raw.githubusercontent.com/{DEPO}/main"
    return f"""# Karar Derlemeleri

> Av. Hakan Dimdik'in derleyip X'te paylaştığı emsal karar derlemelerinin Markdown çevirisi; metinler derleyenin seçtiği alıntılardır, kararın tamamı değildir, kullanmadan önce resmî kaynaktan doğrulayın. Markdown conversion of Turkish case-law compilations by attorney Hakan Dimdik: selected excerpts, not full decisions; verify every decision in the official sources before relying on it.

## Önce okunacaklar

- [Yapay zekâ araçları için kılavuz]({ham}/AGENTS.md)
- [Derleme ve konu dizini]({ham}/dizin/derlemeler.md)
- [Bütün konu başlıkları (TSV)]({ham}/dizin/konular.tsv)
- [Veri kümesi kılavuzu]({ham}/veri/README.md)
- [Veri kümesi bildirimi]({ham}/veri/manifest.json)

## Derleme dizinleri

- Ham metin: `{ham}/md/<kod>/00-icindekiler.md`
- İşlenmiş sayfa (göreli bağlantılar mutlak olur): `https://github.com/{DEPO}/blob/main/md/<kod>/00-icindekiler.md`
"""


def veri_readme(S, D, ist):
    taban = f"https://raw.githubusercontent.com/{DEPO}/main/veri/"
    eski = ", ".join(f"`{d['kod']}` (güncel hâli: {d['guncel']})" for d in D if d["durum"] == "eski-surum")
    eski_kodlar = ", ".join(f'"{d["kod"]}"' for d in D if d["durum"] == "eski-surum")
    sira_acik = ("derleme sırası, sonra karar sırası; eski sürümler sonda" if S["eski_sonda"] else
                 "derleme sırası, sonra karar sırası")
    eski_uyari = ("" if S["eski_sonda"] else " Bu sürümde `tekrar_sira` 0 olan kayıt eski sürümde olabilir; yalnız "
                  "`tekrar_sira == 0` süzgeci güncel derlemedeki eşini eler.")
    alan = [
        ("id", "str", "`<kod>:<16 hex>`; kod + künye + metnin özeti. Künye ve metin değişmedikçe sürümler arasında sabittir. Aynı (künye, metin) çifti yinelenirse `-2`, `-3` eklenir."),
        ("kod", "str", "Derlemenin kısa kodu (`itiraz`, `kira-v8-c1`)."),
        ("derleme", "str", "Derlemenin tam adı."),
        ("surum", "str|null", "Derleyenin sürüm adı (`V7`, `Cilt 2`) ya da null."),
        ("alan", "str", "Hukuk alanı (README'deki gruplardan biri)."),
        ("bolum", "str", "Konu ağacındaki yer (`01-03`). Sürüme özgüdür."),
        ("konu", "[str]", "Kökten yaprağa konu başlıkları, derleyenin yazdığı gibi."),
        ("konu_yolu", "str", "`konu` alanının ` > ` ile birleştirilmişi."),
        ("sira", "int", "Derleme içinde 1'den başlayan karar sırası (belge sırası). `konu-notu` kaydı karar değildir, sırası 0'dır. Sürüme özgüdür."),
        ("tur", "str", "`yargitay`, `bam`, `danistay`, `aym`, `uyusmazlik`, `ilk-derece`, `kurul`, `yabanci`, `konu-notu`."),
        ("kunye", "str|null", "Başlık, kaynakta yazdığı gibi. Hiç değiştirilmez. Konu notunda null."),
        ("mahkeme", "str|null", "`Yargıtay`, `<Şehir> BAM`, `Danıştay`, `AYM`, `Uyuşmazlık Mahkemesi`, ilk derece mahkemesinin adı; yabancı kararlarda parantez dışındaki ilk virgüle kadarki metin."),
        ("daire", "str|null", "`3. HD`, `HGK`, `İBK`, `13. D.`, `İDDK`, `Birinci Bölüm` vb.; künyede yoksa null."),
        ("esas", "str|null", "Künyede yazıyorsa esas numarası."),
        ("karar", "str|null", "İlk karar numarası. Yılı yazılmamışsa `?/N`."),
        ("kararlar", "[str]", "Künyedeki bütün karar numaraları."),
        ("basvuru", "str|null", "AYM bireysel başvuru numarası."),
        ("tarih", "str|null", "Künyede yazıyorsa karar tarihi (ISO)."),
        ("yil", "int|null", f"Tarihin, yoksa karar, başvuru ya da esas numarasının yılı. Yaklaşıktır. {YIL_ALT}'den küçük ya da sürüm yılından büyük çıkarsa (yazım hatası) null olur ve `yil_supheli` bayrağı konur."),
        ("not", "str|null", "Künyenin sonundaki parantez içi derleyen notu."),
        ("anahtar", "str|null", "ASCII arama anahtarı: `<tur>|<birim>|<no>`, ör. `yargitay|3hd|k2018/6854`."),
        ("bayrak", "[str]", "Ayrıştırma uyarıları: `cok_karar`, `k_eki_yok`, `yil_yok`, `karar_no_yok`, `dipnot`, `yazim`, `mahkeme_cikarim`, `yil_supheli`, `kurum_belirsiz`."),
        ("metin", "str", "Alıntı. Paragraflar `\\n\\n` ile ayrılır; Markdown işaretleri (`**kalın**`) korunur; `### …` ile başlayan paragraf yabancı mahkeme ve hakem kararlarındaki özgün metin/çeviri ara başlığıdır. Metinsiz künyede boş dizgi."),
        ("metin_var", "bool", "Metin boş değilse true."),
        ("kisaltma_var", "bool", "Yalnız `…` olan bir paragraf (atlanmış metin) varsa true."),
        ("es", "str", "Metnin özeti (boşlukları sadeleştirilmiş metnin SHA-1'inin ilk 16 hanesi); metinsizde boş."),
        ("tekrar_sira", "int", f"Aynı `es` değerini taşıyan kayıtlar içinde 0'dan başlayan sıra ({sira_acik})."),
        ("tekrar_sayisi", "int", "Aynı metni taşıyan kayıt sayısı; metinsizde 0."),
        ("tekrar_konular", "[str]", "Aynı metnin geçtiği `<kod>/<bolum>` değerleri."),
        ("dosya", "str", "Depodaki parça dosyasının yolu. Sürüme özgüdür."),
        ("satir", "int", "O dosyada `## künye` satırının numarası. Sürüme özgüdür."),
        ("atif", "str", "Önerilen atıf metni."),
        ("paylasim", "str", "Derlemenin paylaşıldığı gönderi."),
    ]
    assert [a[0] for a in alan] == SEMA_ANAHTARLARI
    # GFM tabloda kaçışsız | (kod içinde bile) hücreyi böler
    tablo = "\n".join("| `" + a + "` | " + t.replace("|", "\\|") + " | " + c.replace("|", "\\|") + " |"
                      for a, t, c in alan)
    # yükleme parçaları alan tablosundan üretilir (şema değişirse birlikte değişir)
    kisa = {"str": "S", "str|null": "S", "int": "I", "int|null": "I", "bool": "B", "[str]": "L"}
    ogeler = [f'"{a}": {kisa[t]}' for a, t, _ in alan]
    f_sat, sat = [], "    "
    for o in ogeler:
        if len(sat) + len(o) + 2 > 100:
            f_sat.append(sat.rstrip())
            sat = "    "
        sat += o + ", "
    f_sat.append(sat.rstrip())
    features = "\n".join(f_sat)
    pd_dtype = ", ".join(f'"{a}": "{"string" if t == "str|null" else "Int64"}"'
                         for a, t, _ in alan if t in ("str|null", "int|null"))
    return f"""# Karar Derlemeleri: kayıt veri kümesi

**English abstract.** {ist['kayit']:,} records from {S['derleme']} Turkish case-law compilations prepared and shared by attorney Hakan Dimdik (x.com/hakandimdik): one JSON object per cited decision (court heading as written, parsed court / chamber / decision number where present, topic path, and the excerpt chosen by the compiler). The texts are selected excerpts, not full decisions; most headings carry no docket number or date. Publication in this repository is with the compiler's permission. Rights in the compilations belong to the compiler; attribution is required. Verify every decision in the official sources before relying on it.

## Toplamlar

Sürüm `{SURUM}`, şema `{SEMA}`. {S['derleme']} derleme · {binlik(ist['kayit'])} kayıt ({binlik(ist['karar'])} karar künyesi, {binlik(ist['konu_notu'])} konu notu) · metinli {binlik(ist['metinli'])} · farklı metin {binlik(ist['farkli'])} · metinsiz künye {binlik(ist['metinsiz'])}. Sıkıştırılmış toplam {mb(ist['gz_bayt'])} MB. Dosya başına sayılar ve SHA-256 özetleri `manifest.json` içindedir; `ornek.jsonl` biçimi görmek için küçük bir örnektir.

## Yükleme

Taban adres: `{taban}`. `main` dalı güncellendikçe içerik değişir; sonucu yinelenebilir kılmak için adresteki `main` yerine bir [sürüm etiketi](https://github.com/{DEPO}/tags) ya da commit kimliği yazın.

```bash
pip install pandas "datasets>=4" aiohttp requests duckdb   # yalnız kullanacağınız örneğin paketleri yeter
```

```python
import pandas as pd
taban = "{taban}"
# dtype verilmezse bir dosyada hep null olan metin sütunu ve null içeren yil sütunu float64 olur
tur = {{{pd_dtype}}}
df = pd.read_json(taban + "kararlar/eser.jsonl.gz", lines=True, compression="gzip", dtype=tur)
```

```python
import json, urllib.request
from datasets import Features, List, Value, load_dataset   # datasets >= 4; eskisinde List yerine Sequence
taban = "{taban}"
m = json.load(urllib.request.urlopen(taban + "manifest.json"))
# Şema açık verilmelidir: ilk satırlarda null olan sütunun türü kendiliğinden çıkarılamaz.
S, I, B, L = Value("string"), Value("int64"), Value("bool"), List(Value("string"))
features = Features({{
{features}
}})
ds = load_dataset("json", data_files=[taban + x["dosya"] for x in m["derlemeler"]], features=features,
                  split="train")
```

```sql
-- duckdb
INSTALL httpfs; LOAD httpfs;
SELECT kunye, konu_yolu FROM read_json_auto('{taban}kararlar/eser.jsonl.gz') WHERE yil >= 2024 LIMIT 10;
```

## Alanlar

Her satır bir JSON nesnesidir; anahtarlar bu sıradadır. Bir anahtarın adı ya da türü değişirse `sema` artar.

| Alan | Tür | Açıklama |
|---|---|---|
{tablo}

## Önerilen süzgeç

`tur != 'konu-notu' and metin_var and tekrar_sira == 0` → {binlik(ist['suzgec'])} satır: her farklı alıntı bir kez. Aynı metin başka künyelerin ya da konuların altında da geçiyorsa `tekrar_sayisi` ve `tekrar_konular` bunu gösterir; hiçbir kayıt silinmemiştir.

Eski sürümler: {eski}. Bunlardaki kararların neredeyse tamamı güncel derlemelerde de vardır, ancak alıntılar aynı olmayabilir (özellikle `cisg`); çıkarırsanız yalnız eski sürümde bulunan bazı alıntılar da düşer. Dışarıda bırakmak için önce bu kodları çıkarın, sonra her `es` değerinin ilk kaydını alın.{eski_uyari} Durum bilgisi `derlemeler.tsv` dosyasının `durum` ve `yerine` sütunlarındadır.

```python
eski = {{{eski_kodlar}}}
df = df[(df.tur != "konu-notu") & df.metin_var & ~df.kod.isin(eski)].drop_duplicates("es")
```

## Gömme (embedding) önerisi

- Gömülecek metin: `derleme + ' — ' + konu_yolu + '\\n' + kunye + '\\n' + metin`.
- Kayıtlar doğal parçalardır: metin ortancası {S['ortanca_kb']} KB, %99'u {S['p99_kb']} KB'ın altındadır, en büyüğü {S['enbuyuk_kb']} KB'tır.
- 512 belirteçlik modellerde `\\n\\n` üzerinden bölün ve bağlam satırını (derleme, konu yolu, künye) her parçada yineleyin.
- Yalnız `…` olan paragrafları atmayın; derleyenin metin atladığını gösterir.

## Bilinen sınırlar

- Metinler seçme alıntıdır; kararın sonucu (onama, bozma) çoğu zaman alıntıdan anlaşılmaz.
- Esas numarası yazan künye oranı %{S['esas_yuzde']}, tarih yazan künye oranı %{S['tarih_yuzde']}; çoğunda ikisi de yoktur. `yil` çoğunlukla karar numarasından türetilir, yaklaşıktır.
- `mahkeme`, `daire`, `karar` gibi alanlar künyeden düzenli ifadeyle çıkarılmıştır; eksik olan tahmin edilmez, şüpheli durumlar `bayrak` alanındadır. Asıl olan `kunye` alanıdır.
- {binlik(ist['metinsiz'])} künyenin altında metin yoktur (`metin_var` false); kaynak o künyenin altına metin koymamıştır. En çok {S['ms_ad']} derlemesindedir ({binlik(S['ms_sayi'])} künye); orada bunların {binlik(S['ms_seri'])} tanesi, art arda gelen 2 ile {S['ms_enuzun']} künyelik {binlik(S['ms_dizi'])} dizi hâlindedir (seri kararlar), yalnız {binlik(S['ms_tek'])} tanesi tek başınadır. Dizideki kararların hangi komşu alıntıyı paylaştığını kaynak söylemez; bu yüzden hiçbir metin kopyalanmamış, hiçbir grup çıkarılmamıştır. Önceki ya da sonraki kaydın metnini onlara mal etmeyin.
- `konu-notu` türündeki kayıt karar değildir: bir konu başlığı ile ilk künye arasındaki metindir, `sira` değeri 0'dır, `kunye` null'dır. Bu sürümde {binlik(ist['konu_notu'])} tane vardır.
- Sıra: bir derlemenin belge sırası `sira` alanıdır (JSONL satırları da bu sıradadır). Dosya yolundan sıralarken bir başlığın kendi dosyaları alt dizinlerinden önce gelir; düz alfabetik yol sıralaması bu sırayı vermez.
- Metin Unicode NFC biçimine getirilmiştir (dönüştürücü çıktısındaki birkaç ayrık harf+işaret çifti birleşik harfe çevrilir); bunun dışında künye ve metin kaynaktaki gibidir.{S['yama_cumle']}
- Kayıtların yaklaşık %{sayi_eki(S['tekrar_yuzde'])} daha önce geçen bir alıntının yinelenmesidir; alıntısını en az bir başka kayıtla paylaşan kayıtların oranı %{S['paylasan_yuzde']}. Künye sayısı bağımsız karar sayısı değildir.
- Paragraf sınırları PDF dönüştürmesinden gelir, sezgiseldir. PDF sayfa numarası tutulmaz.
- `ESKİ SÜRÜM` durumundaki derlemelerin kararları güncel hâllerinde yinelenir (yukarıdaki süzgece bakın).

## Hukuki doğruluk (sistem istemine yapıştırmak için)

{hukuki_dogruluk(S)}
## Atıf ve haklar

Bu derlemelerden yararlanırken kaynak olarak Av. Hakan Dimdik'i gösterin. Bu depoda yayımlanmak üzere derlemelerin Markdown ve yapılandırılmış veri biçimlerine dönüştürülmesi ve paylaşılması için Av. Hakan Dimdik'ten izin alınmıştır. Derlemeler üzerindeki haklar derleyene aittir; bu depo içerik üzerinde hak iddia etmez. Derleyenin talebi hâlinde içerik kaldırılır. Önerilen atıf biçimi her kaydın `atif` alanındadır: *Av. Hakan Dimdik, "<derlemenin adı>", X (@hakandimdik), {SURUM_TARIHI[:4]}.*

## Sürüm ve etiket

Sürüm `manifest.json` içindeki `surum` değeridir; yayımlanan sürümler `vYYYY.AA.GG` biçiminde [etiketlenir](https://github.com/{DEPO}/tags), her sürümün etiketi olmayabilir. `id`, aynı kod altında künye ve metin değişmedikçe aynı kalır; yeni bir kodla yayımlanan sürümün (ör. `kira` → `kira-v8-c1`) kayıtları yeni `id` alır. `sira`, `bolum`, `dosya` ve `satir` sürüme özgüdür; kalıcı kimlik olarak kullanmayın.
"""


README_UST = """# Karar Derlemeleri (Markdown)

**Derleyen: Av. Hakan Dimdik** ([@hakandimdik](https://x.com/hakandimdik))

Bu depodaki emsal karar derlemelerinin tamamını Av. Hakan Dimdik hazırlamış ve X hesabında herkesin yararlanması için paylaşmıştır. Kararların seçimi, konulara göre tasnifi ve başlıklandırılması onun emeğidir. Bu depo yalnızca biçim dönüştürür: PDF'leri, başlık hiyerarşisini koruyarak Markdown'a çevirir; arama, not alma (Obsidian) ve yapay zekâ araçlarına yükleme kolaylaşsın diye.

**{derleme} derleme · {sayfa} sayfa · yaklaşık {bin} bin karar künyesi.** Son güncelleme {tarih_tr}.
"""

README_DOGRULAMA = """## Dönüştürme ve doğrulama

Dönüştürme [pdf-md](https://github.com/hasanimer/pdf-md-skill) betiğiyle yapıldı. Her çıktı, PDF'ten ikinci bir motorla (`pdftotext`) çıkarılan metinle boşluklar atılarak karakter karakter karşılaştırıldı: {tam} derleme tam eşleşti. Kalan {kalan} derlemedeki farkları araç “kabul edilebilir” saydı; farkların listesi ve oranı `log/<ad>.log` içindedir. Aşağıda yalnız ikisi açıklanmıştır.

- Kapak ve içindekiler sayfaları atlandı (ilk yer imine kadar), `Sayfa N / M` altbilgileri atıldı, karar künyelerinin sonundaki `:` silindi.
- *Arsa Payı Karşılığı İnşaat ve Kentsel Dönüşüm* derlemesindeki 3 fark kayıp değildir: başka yazı tipiyle basılmış `₺` ve `III` parçalarını başvuru metni satır sonuna atıyor, Markdown doğru yerde tutuyor.
- *Trafik Kazaları, Cilt XV* için tek fark, 499. sayfada “sorumlusuna” sözcüğünü satır sonunda bölen tiredir. Markdown’da sözcük bitişik yazılıdır.
- Yayımlanan konu başlığı sayısı ile PDF yer imi sayısı, Faiz Cilt 14 ve Kurumsal Tahkim Kuralları Cilt I dışındaki derlemelerde birebir aynıdır; bu ikisinde yer imi olmayan alt başlıklar da konu sayılmıştır.
- `yapi.py` dönüştürücü çıktısını konu başlıklarına göre parçalara böler; `python3 yapi.py --dogrula` parça dosyalarından yeniden kurulan başlık dizisini ve boşluksuz metni dönüştürücü çıktısıyla karşılaştırır, dizinlerle veri kümesinin tutarlılığını ve üretimin yinelenebilirliğini denetler (`log/yapi.log`).

Her dosyanın yoklama, dönüştürme ve doğrulama çıktısı `log/<ad>.log` içindedir.

## Bilinen sınırlar

- Paragraf sınırları sezgiseldir; doğrulama yalnız metnin eksiksizliğini ölçer.
- *Kira Hukuku V7*'de s. 1061 ve s. 4301 çevresinde 12 punto kalın olmayan bir bölüm var. Gövde metni başlık sanılmasın diye bu stil başlık sayılmadı.{yama}
- Metin Unicode NFC biçimine getirilir (dönüştürücü çıktısındaki birkaç ayrık harf+işaret çifti birleşik harf olur); doğrulama da NFC'den sonra karşılaştırır. Kaynaktaki küçük kusurlar olduğu gibi kalır (ör. Boşanma derlemesinde `#` ile başlayan iki gövde satırı).
- Başlıklar biçimine göre sınıflanır (konu, karar künyesi, yabancı mahkeme ve hakem kararlarında özgün metin/çeviri ara başlığı). {govde}Sınıflayıcının kararsız kaldığı başlıklar `log/<ad>.log` içinde `=== yapi basliklar` altındadır; düzeltme `ek/<ad>.basliklar.tsv` (başlığın sınıfı) ya da `ek/<ad>.satirlar.tsv` (kaynak satırının kendisi) ile yapılır.
- Künyelerin yalnız %{esas_yuzde} esas numarası vardır; {metinsiz} künyenin altında metin yoktur (çoğu art arda sıralanmış seri kararlardır; hangi komşu alıntıyı paylaştıklarını kaynak söylemez, metin kopyalanmamıştır). Kayıtların yaklaşık %{tekrar_yuzde} daha önce geçen bir alıntının yinelenmesidir; künye sayısı bağımsız karar sayısı değildir.{maske}
- Alınmayanlar: eski sürümler (Kira V2–V6, Tahkim V1–V2) ve karar derlemesi olmayan paylaşımlar (dilekçe örnekleri, sunumlar, bilgi notları).
- X araması eksiksiz olmayabilir; Google Drive dışında bir bağlantıyla paylaşılmış derleme varsa burada yoktur.

## Kişisel veriler (KVKK)

Resmî kaynaklar kararları anonimleştirerek yayımlar ve alıntılardaki adların çoğu zaten `...` ile gizlidir. Bu depoda ayrıca, derlemede açık kalmış gerçek kişi adları (taraflar, yakınları, tanıklar, bilirkişiler, vekiller), kişiye ait araç plakaları, konut adresleri ve telefon numaraları `...` ile maskelenmiştir. Akademisyen, hâkim ve kurum adları ile Anayasa Mahkemesi ve AİHM'in kendi yayımladığı başvuru adları maskelenmez.

Trafik Kazaları serisinin 32 cildinde ve 15 Aralık’ta eklenen 54 dosyada otomatik tarama ve örnek denetimi yapıldı. Önceki derlemelerde otomatik tarama ve okuyucu denetimi uygulandı. Gözden kaçan bilgiler olabilir. Adınızın ya da sizi tanıtan bir bilginin geçtiğini düşünüyorsanız dosya yolunu ve satırı belirterek **info@hasanimer.com** adresine yazın; başvurular 6698 sayılı KVKK m. 13 uyarınca en geç 30 gün içinde (pratikte en kısa sürede) sonuçlandırılır ve kayıt maskelenir. Maskeli adları başka kaynaklardan bulmaya ya da kişileri yeniden tanınır kılmaya çalışmayın.

### KVKK ve üretken yapay zekâ kullanım kuralları

Bu depoyu üretken yapay zekâ araçlarıyla kullanırken Kişisel Verileri Koruma Kurumu'nun **Avukatların Mesleki Faaliyetlerinde Kişisel Verilerin Korunmasına İlişkin Uygulama Rehberi** (KVKK Yayınları No: 115, Temmuz 2026) kapsamındaki şu ilkeler gözetilmelidir:

- **Yurt içine ve yurt dışına aktarım (KVKK m. 8 ve m. 9):** Claude, Codex/ChatGPT, NotebookLM veya Gemini gibi üretken yapay zekâ araçlarına müvekkil dosyası, dava evrakı veya kişisel veri içeren belge yüklenmesi yalnızca teknik destek ya da hukuki araştırma sayılmaz; hizmet sağlayıcı veya sunucular yurt dışındaysa KVKK m. 9 kapsamında yurt dışına aktarım (yurt içinde mukim olsa dahi m. 8 kapsamında yurt içi aktarım) teşkil eder.
- **Veri minimizasyonu ve özel nitelikli kişisel veriler (KVKK m. 4, m. 6, m. 12; 2018/10 sayılı Karar):** Müvekkile, taraflara, çocuklara, tanıklara veya üçüncü kişilere ait kimlik/iletişim verileri ile sağlık, ceza mahkûmiyeti gibi özel nitelikli kişisel verileri sisteme yüklemeyin. Sorguları yalnızca amaçla bağlantılı, sınırlı, ölçülü ve anonimleştirilmiş hukuki olgularla kurun.
- **Araç politikaları, sır saklama ve veri güvenliği:** Kullanılan yapay zekâ aracının veri saklama, model eğitimi, insan incelemesi, alt veri işleyen ve güvenlik politikalarını inceleyin; Avukatlık Kanunu m. 36 kapsamındaki sır saklama yükümlülüğü, KVKK m. 12 kapsamındaki teknik/idari tedbirler (büro içi kullanım kuralları, çalışan eğitimi, yetki sınırlandırması) ve olası veri ihlallerinde 72 saat içinde Kurula bildirim yükümlülüğünü gözetin.
- **Hukuka uygun kaynaklar:** Kişisel veri sorgulamaya yönelik hukuka aykırı yazılım ve kaynaklar kullanılmamalıdır (Kurulun 2019/308 sayılı İlke Kararı). Derlemedeki maskeli (`...`) verileri dış kaynaklardan tamamlayarak kişileri yeniden tanınır kılmayın.

## Atıf ve teşekkür

Derlemeleri hazırlayan ve bu depoda yayımlanmasına izin veren Av. Hakan Dimdik'e teşekkür ederiz.

- **Derlemeler:** Av. Hakan Dimdik — [x.com/hakandimdik](https://x.com/hakandimdik). `kaynaklar.tsv` derlemelerin (çok ciltli serilerde klasörün) paylaşıldığı gönderiyi, `indir.tsv` özgün PDF'in Drive kimliğini tutar.
- **Kira Hukuku derlemesi:** derleyenin belirttiği üzere Av. Yankı Büyüksezer'in paylaştığı kararlara da yer verilmiştir.
- **Dönüştürme:** [pdf-md](https://github.com/hasanimer/pdf-md-skill).

Önerilen atıf biçimi: *Av. Hakan Dimdik, "<derlemenin adı>", X (@hakandimdik), 2026.*

**Lisans.** Yalnız dönüştürme araçları ve betikler (`araclar/`, `*.py`, `*.sh`) [MIT lisanslıdır](LICENSE). Lisans derleme içeriğini (`md/`, `dizin/`, `veri/` ve derlemelerin seçimi, tasnifi, başlıkları, alıntıları) kapsamaz; o içerik üzerindeki haklar derleyene aittir.

## Yeniden üretme

Tam üretim yalnız özgün PDF'ler ve KVKK maskesi (`ek/maske.tsv`) ile, yani depo sahibinde yapılabilir. Tam bir klonda (yukarıdaki kısmi klonda değil) kılavuz metinleri `python3 yapi.py --belgeler` ile yenilenir; araçlar `python3 test_kunye.py`, `python3 test_ara.py` ve `python3 test_bedesten.py` ile sınanır.

Gerekenler: bash, curl, Python 3, [uv](https://docs.astral.sh/uv/), `pdftotext` (poppler) ve [pdf-md](https://github.com/hasanimer/pdf-md-skill). Özgün PDF'ler depoda tutulmaz (`pdf/` yok sayılır); `indir.tsv` içindeki Drive kimliklerinden yeniden indirilir.

```bash
./indir.sh
ls pdf/*.pdf | xargs -P 4 -n 1 ./cevir.sh
python3 yapi.py && python3 yapi.py --dogrula
python3 araclar/cilt.py            # isteğe bağlı: yükleme ciltleri (yukle/)
```

Yalnız yeni dosyalar dönüştürüldüyse hem üretim hem doğrulama komutunda `KARAR_ARTIMLI=1` kullanın. Bu kip eski metinleri manifest ile doğrulanan maskeli JSONL verisinden okur. Eski metinlere yeni bir maske uygulamak için özgün girdi ve ilgili maske kuralları gerekir. Yalnızca yeni dosyaların kurallarını içeren bir listeyi eski PDF’lerin tam üretimi için kullanmayın. Künye ayrıştırıcısı bilerek değiştirildiyse ilk üretimde bir kez `KARAR_KUNYE_YENILE=1` ekleyin; değişen alan sayıları yazılır.

KVKK maskesi `ek/maske.tsv` dosyasındadır. Dosya maskelenen değerlerin kendisini içerdiği için depoda tutulmaz; tam üretim ve `--dogrula` bu dosya olmadan çalışmaz, `--belgeler` çalışır.

`cevir.sh` betiği `~/.claude/skills/pdf-md/scripts/pdf2md.py` yolunda arar; başka yerdeyse `PDF2MD` değişkeniyle verin; çıktıyı `ara/<ad>/` altına yazar (depoda tutulmaz). Dosyaya özel seçenekler `ek/<ad>.args` içindedir. `derlemeler.tsv` derlemelerin kayıt defteridir (kod, ad, başlık, alan, sürüm, sıra); `yapi.py` (yalnız Python standart kitaplığı) `md/`, `dizin/`, `veri/` ile `AGENTS.md`, `llms.txt`, `TALIMAT.txt` ve bu dosyayı baştan üretir. `kaynaklar.tsv` paylaşım bağlantılarını ve gönderi kimliklerini tutar; çok ciltli seriler tek `<seri>_KLASOR` satırındadır, derleme başına bağlantı JSONL'deki `paylasim` alanındadır.
"""


def readme_md(S, D, ist, modeller):
    ust = README_UST.format(derleme=S["derleme"], sayfa=binlik(S["sayfa"]), bin=S["bin"],
                            tarih_tr=S["tarih_tr"])
    out = [ust,
           "**Yapay zekâ araçları:** önce [AGENTS.md](AGENTS.md) dosyasını okuyun; konu dizini: "
           "[dizin/derlemeler.md](dizin/derlemeler.md).\n",
           f"""## Nasıl kullanılır

| Ne | Nerede | Kime |
|---|---|---|
| Okuma ve arama | `md/<kod>/`: konu başlığına göre klasörler, en çok {S['kb']} KB'lık dosyalar; her derlemenin dizini `00-icindekiler.md`, hepsinin dizini [dizin/derlemeler.md](dizin/derlemeler.md) | GitHub'da ya da klonda okuyanlar, Obsidian, kod yardımcıları |
| Yükleme dosyaları | `python3 araclar/cilt.py <kod>` ile `yukle/<kod>/` altında üretilen, en çok 3 MB'lık ciltler; yanında konu dizini ve [TALIMAT.txt](TALIMAT.txt) | NotebookLM, ChatGPT, Claude Projects gibi dosya yüklenen ürünler |
| Veri | `veri/kararlar/<kod>.jsonl.gz`: karar başına bir kayıt; [veri/README.md](veri/README.md) | Geliştiriciler (RAG, analiz) |

Dosya yüklenen ürünlerde (NotebookLM, ChatGPT, Claude Projects) üç adım:

1. Depoyu indirin (aşağıda), `python3 araclar/cilt.py eser` çalıştırın (kod, aşağıdaki tabloların "dizin" sütunundadır; çok ciltli derlemede `kira-v8` bütün ciltleri seçer). Ciltler `yukle/eser/` altına yazılır; depoda tutulmaz. `--zip` eklerseniz 2. ve 3. adımın dosyaları da tek pakette toplanır (`yukle/eser-yukle.zip`).
2. Ciltleri ve yanlarındaki `<kod>.konular.tsv` dosyasını ürüne kaynak olarak yükleyin. Ürünlerin dosya boyutu ve sayısı sınırları değişir; yüklemeden önce ürünün güncel sınırına bakın, cilt sığmıyorsa `md/<kod>/` altındaki küçük dosyaları kullanın.
3. `TALIMAT.txt` içeriğini ürünün talimat kutusuna (Claude Projects'te proje talimatı, ChatGPT'de özel GPT ya da proje talimatı) yapıştırın; talimat kutusu yoksa (NotebookLM) dosyayı kaynak olarak ekleyin ve ilk iletide ona uyulmasını isteyin.

**İndirme.** Deponun tamamı açılınca yaklaşık 1,2 GB'tır (git geçmişiyle daha fazla). Yalnız istediğiniz derlemeyi almak için:

```bash
git clone --filter=blob:none --sparse --depth 1 https://github.com/{DEPO}
cd karar-derlemeleri
git sparse-checkout set araclar dizin md/kira-v8-c8
```

Sonradan derleme eklemek için: `git sparse-checkout add md/<kod>`. `ara.py` yalnız indirilmiş `md/<kod>` klasörlerinde arar. ZIP indirirseniz Windows'ta kısa bir klasöre açın (ör. `C:\\kd`); uzun yollar açılamayabilir. Windows'ta `python3` yerine `py` yazılır.

**Arama.** Klonda `python3 araclar/ara.py "icra inkar tazminati"` Türkçe harfe duyarsız arar, tekrar eden alıntıları birleştirir ve eski sürümleri ayırır; künye de yazılabilir (`python3 araclar/ara.py "3. HD 2018/6854 K."`). İndirmeden aramak için GitHub'a giriş yapıp [depoda kod araması](https://github.com/search?q=repo%3A{DEPO.replace('/', '%2F')}+path%3Amd+%22tahliye+taahh%C3%BCd%C3%BC%22&type=code) kullanın; bu arama metni yazıldığı gibi arar.

**Claude'da kullanım.** Hazır beceri (skill) ve kurulumu: [claude/README.md](claude/README.md).

Dosyalarda `#` konu başlığı, `##` karar künyesidir (ör. `Yargıtay HGK 2021/164 K.`); künyenin altındaki paragraflar o karardan alıntıdır.

**Tam metne erişim** için künyenin altındaki “UYAP – Kararın tam metni” bağlantısını açın. ⚠ işareti, Bedesten künyesindeki tarih ile metindeki hüküm tarihinin uyuşmadığını gösterir. Bu durumda metin başka bir karara ait olabilir. [Ciltlere göre bağlantı sayıları](veri/bedesten/PROGRESS.md) ve [eşleştirme kuralları](veri/bedesten/README.md) ayrı dosyalarda yer alır.
"""]
    alanlar = []
    for d in D:
        if d["alan"] not in alanlar:
            alanlar.append(d["alan"])
    for a in alanlar:
        out.append(f"## {a}\n\n| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |\n|---|--:|--:|--:|---|---|---|")
        for d in D:
            if d["alan"] != a:
                continue
            m = modeller[d["kod"]]
            ad = d["tam_ad"]
            if d["durum"] == "eski-surum":
                ad += f" — ESKİ SÜRÜM (güncel hâli: {d['guncel']})"
            out[-1] += (f"\n| {ad} | {binlik(m['sayfa'])} | {binlik(m['karar'])} | {mb(m['bayt'])} | "
                        f"[{d['kod']}](md/{d['kod']}/00-icindekiler.md) | [PDF]({d['kaynak_pdf']}) | "
                        f"[gönderi]({d['paylasim']}) |")
        out[-1] += "\n"
    govde = ""
    if ist["govde"]:
        cok = max(D, key=lambda d: ist["govde:" + d["kod"]])
        govde = (f"Künye biçiminde olmayan {ist['govde']} başlık satırı düz paragraf olarak yazıldı "
                 f"({ist['govde:' + cok['kod']]} tanesi {cok['kisa'].partition(':')[0]} derlemesinde). ")
    out.append(README_DOGRULAMA.format(tam=ist["tam_eslesme"], kalan=len(D) - ist["tam_eslesme"], govde=govde, yama=S["yama_readme"], esas_yuzde=sayi_eki(S["esas_yuzde"], True),
                                       metinsiz=binlik(ist["metinsiz"]), tekrar_yuzde=sayi_eki(S["tekrar_yuzde"]),
                                       maske=S["maske_readme"]))
    return "\n".join(out)


# ----------------------------------------------------------------------------- dizin/derlemeler.md

def derlemeler_md(S, D, modeller, ist, kisa=False):
    out = ["# Karar Derlemeleri: derleme ve konu dizini",
           f"Derleyen: {DERLEYEN_FM}. {S['derleme']} derleme · {binlik(S['sayfa'])} sayfa · "
           f"{binlik(ist['karar'])} karar alıntısı · {binlik(ist['dosya'])} dosya.",
           f"Metinler derleyenin seçtiği alıntılardır, kararın tamamı değildir; künyelerin çoğunda esas numarası "
           f"ve tarih yoktur. Kullanmadan önce resmî kaynaktan doğrulayın. Kılavuz: [AGENTS.md](../AGENTS.md).",
           ""]
    if kisa:
        out += ["Ana bölüm başlıkları için derlemelerin içindekiler bağlantılarını açın.", ""]
    alanlar = list(dict.fromkeys(d["alan"] for d in D))
    D = sorted(D, key=lambda d: alanlar.index(d["alan"]))
    alan = None
    i = 0
    while i < len(D):
        d = D[i]
        if d["alan"] != alan:
            alan = d["alan"]
            out += [f"## {alan}", ""]
        if d["seri"]:
            grup = [x for x in D if x["seri"] == d["seri"]]
            # "Faiz Cilt 1" -> "Faiz"; "İhtar Cilt I: Nitelik, Şekil, Tebliğ" -> "İhtar"
            ad = d["kisa"].split(d["surum"])[0].strip() if d["surum"] and d["surum"] in d["kisa"] else d["kisa"]
            out.append(f"### {ad} ({len(grup)} cilt)")
            for x in grup:
                m = modeller[x["kod"]]
                ust = x["kisa"].partition(": ")[2] if kisa else "; ".join(c["baslik"] for c in m["ust"])
                ust = " " + ust if ust else ""
                # Ciltlerin boyutları ve dosya sayıları içindekilerde ve README'de bulunur.
                out.append(f"- [{x['surum'] or x['kod']}](../md/{x['kod']}/00-icindekiler.md){ust} — "
                           f"{binlik(m['karar'])} karar")
            out.append("")
            i += len(grup)
            continue
        m = modeller[d["kod"]]
        out.append(f"### {d['baslik']} — [md/{d['kod']}/](../md/{d['kod']}/00-icindekiler.md)")
        s = (f"{binlik(m['sayfa'])} s. · {binlik(m['karar'])} karar · {binlik(m['dosya'])} dosya · "
             f"{mb(m['bayt'])} MB · sürüm: {d['surum'] or '–'}")
        if d["durum"] == "eski-surum":
            s += f" · ESKİ SÜRÜM, güncel hâli: {d['guncel']}"
        out.append(s)
        if not kisa:
            for c in m["ust"]:
                out.append(f"- {c['no']} {c['baslik']} — {binlik(c['karar'])} karar")
        out.append("")
        i += 1
    return "\n".join(out).rstrip("\n") + "\n"


# ----------------------------------------------------------------------------- günlük

def gunluk_yaz(M, tekrar):
    """log/<ad>.log sonundaki '=== yapi' bölümlerini yeniler (varsa eskisini değiştirir)."""
    d = M.d
    yol = os.path.join(KOK, "log", d["ad"] + ".log")
    eski = ""
    if os.path.isfile(yol):
        with open(yol, encoding="utf-8") as f:
            eski = f.read()
    m = re.search(r"^=== yapi", eski, re.M)
    if m:
        eski = eski[:m.start()]
    if eski and not eski.endswith("\n"):
        eski += "\n"
    out = ["=== yapi satirlar",
           "# ek/<ad>.satirlar.tsv ile sınıflandırmadan önce değiştirilen kaynak satırları",
           "# satır\tkaynakta\tyerine"]
    out += [f"{no}\t{eski}\t{yeni}" for no, eski, yeni in M.yamalar] or ["(yok)"]
    out += ["=== yapi basliklar",
           "# kural 0 (ek/<ad>.basliklar.tsv), 6 (rakamsız BÜYÜK HARF -> KONU) ve 7 (hiçbir kalıba uymayan) kararları",
           "# satır\tdüzey\tsınıf\tkural\tmetin"]
    out += [f"{s}\t{L}\t{sinif}\t{kural}\t{t}" for s, L, sinif, kural, t in M.gunluk] or ["(yok)"]
    bay = collections.Counter(b for k in M.kayitlar for b in k.k["bayrak"])
    tur = collections.Counter(k.tur for k in M.kayitlar)
    tek = sum(1 for k in M.tum if tekrar.get((d["kod"], k.konum), (0,))[0] > 0)
    out += ["=== yapi",
            f"kod: {d['kod']}",
            f"KONU: {M.say['KONU']}  KUNYE: {M.say['KUNYE']}  ALT: {M.say['ALT']}  GOVDE: {M.say['GOVDE']}",
            f"metinsiz künye: {sum(1 for k in M.kayitlar if not k.metin)}  konu notu: "
            f"{sum(1 for k in M.tum if k.kunye is None)}  tekrar (tekrar_sira > 0): {tek}",
            f"dosya: {M.dosya_sayisi}  bayt: {M.bayt}  en büyük dosya: {max(M.boyutlar) if M.boyutlar else 0}",
            "tür: " + "  ".join(f"{k}={v}" for k, v in sorted(tur.items())),
            "bayrak: " + ("  ".join(f"{k}={v}" for k, v in sorted(bay.items())) or "(yok)"),
            f"KVKK maskesi (ek/maske.tsv): {M.maske_sayi} değişiklik, {M.maske_kayit} kayıt"]
    with open(yol, "w", encoding="utf-8") as f:
        f.write(eski + "\n".join(out) + "\n")


# ----------------------------------------------------------------------------- üretim

def yuzde(a, b, basamak=0):
    v = 100.0 * a / b if b else 0.0
    return (f"{v:.{basamak}f}").replace(".", ",")


def ozet_sayilar(D, ist, metin_boy, ms, yamalar, iki_duzey, o0, eski_sonda):
    """Kılavuz şablonlarının sayıları. o0: örnek künyenin JSONL nesnesi. eski_sonda: tekrar gruplarında eski
    sürümler sonda mı."""
    metin_boy.sort()
    S = {"derleme": len(D), "sayfa": ist["sayfa"], "bin": round(ist["karar"] / 1000),
         "tarih_tr": ".".join(reversed(SURUM_TARIHI.split("-"))),
         "kb": max(48, -(-ist["enbuyuk_dosya"] // 1000)),
         "esas_yuzde": yuzde(ist["esasli"], ist["karar"], 1), "tarih_yuzde": yuzde(ist["tarihli"], ist["karar"], 1),
         "tekrar_yuzde": yuzde(ist["metinli"] - ist["farkli"], ist["kayit"]),
         "ortanca_kb": f"{metin_boy[len(metin_boy) // 2] / 1000:.1f}".replace(".", ","),
         "p99_kb": f"{metin_boy[int(len(metin_boy) * 0.99)] / 1000:.1f}".replace(".", ","),
         "enbuyuk_kb": f"{metin_boy[-1] / 1000:.1f}".replace(".", ","),
         "ornek_anahtar": "k2018/6854", "ornek_anahtar_rg": "yargitay\\|3hd\\|k2018/6854", "ornek_atif": "",
         "ornek_kisa_yol": "§1 › I", "metinsiz": ist["metinsiz"], "eski_sonda": eski_sonda,
         "paylasan_yuzde": yuzde(ist["paylasan"], ist["kayit"])}
    # metinsiz künyeler: en çok hangi derlemede, kaçı dizi hâlinde
    ms_kod = max(D, key=lambda d: (sum(ms[d["kod"]]), -d["sira"]))
    dz = ms[ms_kod["kod"]]
    S.update({"ms_ad": "*" + ms_kod["kisa"] + "*", "ms_sayi": sum(dz), "ms_seri": sum(x for x in dz if x > 1),
              "ms_dizi": sum(1 for x in dz if x > 1), "ms_tek": sum(1 for x in dz if x == 1),
              "ms_enuzun": max(dz) if dz else 0})
    S["iki_duzey"] = S["dort_okuma"] = ""
    if iki_duzey:
        kimde = ", ".join(f"`{k}`" for k in iki_duzey)
        S["iki_duzey"] = (f" {kimde} dizini iki düzeydir; alt başlıklar `00-icindekiler-*.md` "
                          f"dosyalarındadır.")
        S["dort_okuma"] = f" ({kimde} için dört)"
    S["yama_readme"] = S["yama_cumle"] = ""
    if yamalar:
        # dipnotlu künyeler gibi toplu düzeltmeler tek tek yazılmaz, sayıyla özetlenir
        az = [(d, ym) for d, ym in yamalar if len(ym) <= 5]
        cok = [(d, ym) for d, ym in yamalar if len(ym) > 5]
        toplu = ""
        if cok:
            toplu = (f" Sonunda dipnot numarası olduğu için başlık sayılmayan {sum(len(ym) for _, ym in cok)} künye de "
                     f"(" + ", ".join(f"`{d['kod']}`" for d, _ in cok) + ") `ek/<ad>.satirlar.tsv` ile karar başlığına "
                     "çevrildi; dipnot numarası künyeden çıkarıldı, dipnotun metni gövdede durur.")
        S["yama_readme"], S["yama_cumle"] = toplu, toplu
        if az:
            liste = "; ".join(dict.fromkeys(f"`{e}` → `{y}`" for d, ym in az for _, e, y in ym))
            dosyalar = ", ".join(f"`ek/{d['ad']}.satirlar.tsv`" for d, _ in az)
            n = sum(len(ym) for _, ym in az)
            S["yama_readme"] = (f" Bu yüzden düz satır olarak çıkan {n} kaynak satırı elle düzeltildi ({dosyalar}): "
                                f"{liste}. Başlığa çevrilen satırlar konu başlığı ya da karar künyesi olarak işlenir; "
                                f"künyede baştaki liste tiresi ve sondaki iki nokta atılmıştır. Düzeltmeler "
                                f"`log/<ad>.log` içinde `=== yapi satirlar` altında, `log/yapi.log` içinde de yazılıdır."
                                + toplu)
            S["yama_cumle"] = (f" İstisna: dönüştürücünün düz satır olarak çıkardığı {n} başlık satırı elle "
                               f"düzeltilmiştir ({liste})." + toplu)
    # KVKK maskesi: metinler yalnız maske uygulandıysa anılır (boş ek/maske.tsv maskesiz üretimi değiştirmez)
    S["maske_cumle"] = S["maske_readme"] = ""
    if ist["maske"]:
        S["maske_cumle"] = (" Kişisel veriler ayrıca (KVKK) `...` ile maskelendi; `id` ve `es` maskesiz "
                            "metinden hesaplanır.")
        S["maske_readme"] = (f"\n- Kişisel veriler (KVKK): {binlik(ist['maske_kayit'])} kayıtta "
                             f"{binlik(ist['maske'])} yer `...` olarak maskelendi (künye ve başlıklar hariç). "
                             f"Otomatik taramada gözden kaçan adlar olabilir. "
                             f"`id` ve `es` maskelemeden önceki metinden hesaplanır, kimlikler değişmez.")
    if o0 is not None:
        kisa_yol = " › ".join((NUMARALAYICI.match(t).group(1).rstrip(".") if NUMARALAYICI.match(t) else t)
                              for t in o0["konu"])
        S["ornek_anahtar"] = o0["anahtar"].split("|")[-1]
        S["ornek_anahtar_rg"] = o0["anahtar"].replace("|", "\\|")
        S["ornek_kisa_yol"] = kisa_yol
        tam_ad = next(d["tam_ad"] for d in D if d["kod"] == o0["kod"])
        S["ornek_atif"] = f'{o0["kunye"]} — {DERLEYEN}, "{tam_ad}", {kisa_yol}; {o0["dosya"]}'
    return S


def belgeleri_yaz(kok, S, D, ist, modeller):
    derleme_dizini = derlemeler_md(S, D, modeller, ist)
    kisa_dizin = len(derleme_dizini.encode("utf-8")) > DERLEMELER_DIZIN_TAVAN
    if kisa_dizin:
        derleme_dizini = derlemeler_md(S, D, modeller, ist, kisa=True)
    yaz(kok, "dizin/derlemeler.md", derleme_dizini)
    yaz(kok, "veri/README.md", veri_readme(S, D, ist))
    yaz(kok, "AGENTS.md", agents_md(S, kisa_dizin=kisa_dizin))
    yaz(kok, "CLAUDE.md", "@AGENTS.md\n")
    yaz(kok, "llms.txt", llms_txt())
    yaz(kok, "TALIMAT.txt", talimat_txt())
    yaz(kok, "README.md", readme_md(S, D, ist, modeller))


def belgeler(kok):
    """Yalnız kılavuzları yazar (--belgeler). Sayılar depodaki JSONL, konular.tsv, manifest ve günlüklerden okunur;
    md/, veri/kararlar/ ve dizin/*.tsv yazılmaz, bu yüzden KVKK maskesi gerekmez."""
    D = defter_oku(veriden=True)
    ist, metin_boy, ms, yamalar, iki_duzey, modeller, ornek = collections.Counter(), [], {}, [], [], {}, None
    es_say, eski_ilk = collections.Counter(), False
    eski_kod = {d["kod"] for d in D if d["durum"] == "eski-surum"}
    for d in D:
        kod = d["kod"]
        konu_sat, sayfa, gzb = _veri_ham(d)
        yama, _, say, (m_sayi, m_kayit) = _gunluk_ozet(d)
        top, ust = collections.Counter(), []
        for c in konu_sat:                 # kod duzey bolum yol baslik ara karar dosya bayt ust
            for i in range(1, c[2].count("-") + 2):
                top["-".join(c[2].split("-")[:i])] += int(c[6])
            if c[1] == "1":
                ust.append((c[2], c[4]))
        kok_md, boy, ic = os.path.join(KOK, "md", kod), [], 0
        for dp, _, fn in os.walk(kok_md):
            for f in fn:
                if f.startswith("00-icindekiler"):
                    ic += 1
                else:
                    boy.append(os.path.getsize(os.path.join(dp, f)))
        if not ic or len(boy) != sum(int(c[7]) for c in konu_sat):
            raise YapiHatasi(f"{kod}: md/{kod}/ eksik ya da konular.tsv ile tutmuyor (kısmi klon?); --belgeler bütün "
                             "md/ ağacını ister, hiçbir şey yazılmadı")
        karar, diziler, uz = 0, [], 0
        for s in gzip.decompress(gzb).decode("utf-8").split("\n"):
            if not s:
                continue
            o = json.loads(s)
            ist["kayit"] += 1
            if o["es"]:
                es_say[o["es"]] += 1
            if o["metin"]:
                ist["metinli"] += 1
                metin_boy.append(len(o["metin"].encode("utf-8")))
            if o["kunye"] is None:
                ist["konu_notu"] += 1
                continue
            karar += 1
            if kod == ORNEK_KOD and ornek is None:
                ornek = o
            ist["esasli"] += bool(o["esas"])
            ist["tarihli"] += bool(o["tarih"])
            ist["suzgec"] += bool(o["metin"]) and o["tekrar_sira"] == 0
            if kod in eski_kod and o["es"] and o["tekrar_sira"] == 0 and \
                    any(x.split("/")[0] not in eski_kod for x in o["tekrar_konular"]):
                eski_ilk = True
            if o["metin"]:
                if uz:
                    diziler.append(uz)
                uz = 0
            else:
                uz += 1
                ist["metinsiz"] += 1
        ms[kod] = diziler + ([uz] if uz else [])
        ist["karar"] += karar
        ist["dosya"] += len(boy)
        ist["sayfa"] += sayfa
        ist["gz_bayt"] += len(gzb)
        ist["govde"] += say["GOVDE"]
        ist["govde:" + kod] = say["GOVDE"]
        ist["tam_eslesme"] += d["dogrulama"] == "tam eşleşme"
        ist["maske"] += m_sayi
        ist["maske_kayit"] += m_kayit
        ist["enbuyuk_dosya"] = max([ist["enbuyuk_dosya"]] + boy)
        if yama:
            yamalar.append((d, yama))
        if ic > 1:
            iki_duzey.append(kod)
        modeller[kod] = {"sayfa": sayfa, "karar": karar, "dosya": len(boy), "bayt": sum(boy),
                         "ust": [{"no": b, "baslik": a, "karar": top[b]} for b, a in ust]}
    ist["farkli"] = len(es_say)
    ist["paylasan"] = sum(n for n in es_say.values() if n > 1)
    belgeleri_yaz(kok, ozet_sayilar(D, ist, metin_boy, ms, yamalar, iki_duzey, ornek, not eski_ilk), D, ist, modeller)


def uret(kok, sessiz=False):
    """Bütün çıktıları 'kok' altına yazar. kok == KOK ise günlükler de yenilenir."""
    asil = os.path.abspath(kok) == KOK
    D = defter_oku()

    def bilgi(*a):
        if not sessiz:
            print(*a, file=sys.stderr, flush=True)

    # 1. geçiş: metin özetleri (tekrar grupları bütün derlemeleri ister)
    # (k.es maskelenmemiş metnin özetidir: tekrar grupları maskeden etkilenmez)
    # eski sürümler grubun sonundadır: tekrar_sira 0 varsa güncel derlemedeki kayıttır
    gruplar = collections.defaultdict(list)
    maske_bulunan = set()
    for d in D:
        M = oku(d)
        maske_bulunan |= M.maske_bulunan
        for k in M.tum:
            if k.es:
                gruplar[k.es].append((d["durum"] == "eski-surum", d["sira"], k.konum, d["kod"], k.dugum.bolum))
    for (kod, a), n in sorted(KUNYE_YENILENEN.items()):
        print(f"  künye alanı yenilendi: {kod} {a}: {n} kayıt", file=sys.stderr)
    KUNYE_YENILENEN.clear()
    eksik = maske_eksikleri(maske_bulunan)
    if eksik:
        raise YapiHatasi(f"ek/maske.tsv: {len(eksik)} satırın 'bul' dizgisi, o es değerli hiçbir kaydın gövdesinde "
                         f"yok: " + ", ".join(f"satır {no} (es {es})" for no, es in eksik))
    tekrar = {}
    farkli = len(gruplar)
    paylasan = sum(len(g) for g in gruplar.values() if len(g) > 1)
    for es in gruplar:
        g = sorted(gruplar[es])
        konular = sorted({f"{x[3]}/{x[4]}" for x in g})
        for j, x in enumerate(g):
            tekrar[(x[3], x[2])] = (j, len(g), konular)
    del gruplar

    # Bedesten eşleşmeleri (veri/bedesten/) üretilmez, elle/araçla tutulur: silinmez, bağlantılar oradan okunur
    baglantilar = bedesten_bagla.baglantilari_oku(KOK)
    uyarilar = bedesten_bagla.uyarilari_oku(KOK, baglantilar)   # şüpheli bağlantılar (tarih_denetimi.jsonl)
    for alt in ("md", "dizin", "veri"):
        p = os.path.join(kok, alt)
        if not os.path.isdir(p):
            continue
        if alt == "veri":
            for x in os.listdir(p):
                if x != "bedesten":
                    q = os.path.join(p, x)
                    shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
        else:
            shutil.rmtree(p)
    os.makedirs(kok, exist_ok=True)

    modeller, manifest_d, konu_sat = {}, [], ["\t".join(TSV_KONU)]
    ist = collections.Counter()
    metin_boy = []
    ornek = {"bayrak": {}, "metinsiz": None, "alt": None, "not": None, "tahkim": []}
    ornek_kayit = None
    enbuyuk_dosya = 0
    ms, yamalar, iki_duzey = {}, [], []
    for d in D:
        kod = d["kod"]
        M = oku(d)
        parcalari_yaz(M, kok, baglantilar, uyarilar)
        ic_dosyalar = icindekiler_yaz(M, kok)
        yaz(kok, f"dizin/kararlar/{kod}.tsv", kararlar_tsv(M, tekrar))
        satirlar = []
        for k in M.tum:
            o = kayit_nesnesi(k, d, tekrar)
            s = json_satir(o)
            satirlar.append(s)
            if kod == "tahkim" and len(ornek["tahkim"]) < 100:
                ornek["tahkim"].append((o["id"], s))
            for b in o["bayrak"]:
                ornek["bayrak"].setdefault(b, (o["id"], s))
            if k.kunye is None:
                if ornek["not"] is None:
                    ornek["not"] = (o["id"], s)
            else:
                if not k.metin and ornek["metinsiz"] is None:
                    ornek["metinsiz"] = (o["id"], s)
                if k.alt_var and d["yabanci_kunye"] and ornek["alt"] is None:
                    ornek["alt"] = (o["id"], s)
                if kod == ORNEK_KOD and ornek_kayit is None:
                    ornek_kayit = o
            if k.metin:
                metin_boy.append(len(k.metin.encode("utf-8")))
                if o["tekrar_sira"] == 0 and k.kunye is not None:
                    ist["suzgec"] += 1
        g = gz(("\n".join(satirlar) + "\n").encode("utf-8"))
        yaz(kok, f"veri/kararlar/{kod}.jsonl.gz", g)
        manifest_d.append({"kod": kod, "baslik": d["baslik"], "surum": d["surum"] or None, "alan": d["alan"],
                           "sayfa": M.sayfa, "dosya": f"kararlar/{kod}.jsonl.gz", "bayt": len(g),
                           "sha256": hashlib.sha256(g).hexdigest(), "kayit": len(M.tum), "md": f"md/{kod}/",
                           "durum": d["durum"], "yerine": d["yerine"] or None})
        for n in M.dugumler:
            ara = " > ".join(" ".join(re.sub(r"[^a-z0-9]+", " ", F(NUMARALAYICI.sub("", t))).split())
                             for t in n.konu)
            yol = n.yol if _dosyali(n) else ""    # altında hiç dosya olmayan başlığın dizini yoktur
            konu_sat.append("\t".join([kod, str(n.derinlik), n.bolum, yol, n.baslik, ara, str(len(n.kayitlar)),
                                       str(len(n.dosyalar)), str(n.bayt), n.ust.bolum if n.ust.duzey else ""]))
        modeller[kod] = {"sayfa": M.sayfa, "karar": len(M.kayitlar), "dosya": M.dosya_sayisi, "bayt": M.bayt,
                         "ust": [{"no": c.no, "baslik": c.baslik, "karar": c.top_karar, "alt": len(c.cocuklar)}
                                 for c in M.kok.cocuklar]}
        ist["kayit"] += len(M.tum)
        ist["karar"] += len(M.kayitlar)
        ist["konu_notu"] += sum(1 for k in M.tum if k.kunye is None)
        ist["metinli"] += sum(1 for k in M.tum if k.metin)
        ist["metinsiz"] += sum(1 for k in M.kayitlar if not k.metin)
        ist["esasli"] += sum(1 for k in M.kayitlar if k.k["esas"])
        ist["tarihli"] += sum(1 for k in M.kayitlar if k.k["tarih"])
        ist["dosya"] += M.dosya_sayisi
        ist["sayfa"] += M.sayfa
        ist["gz_bayt"] += len(g)
        ist["md_bayt"] += M.bayt
        ist["konu"] += M.say["KONU"]
        ist["alt"] += M.say["ALT"]
        ist["govde"] += M.say["GOVDE"]
        ist["govde:" + kod] = M.say["GOVDE"]
        ist["yabanci"] += sum(1 for k in M.kayitlar if k.tur == "yabanci")
        ist["tam_eslesme"] += d["dogrulama"] == "tam eşleşme"
        ist["yil_supheli"] += sum(1 for k in M.kayitlar if "yil_supheli" in k.k["bayrak"])
        ist["maske"] += M.maske_sayi
        ist["maske_kayit"] += M.maske_kayit
        diziler, uz = [], 0                 # art arda gelen metinsiz künye dizilerinin uzunlukları
        for k in M.kayitlar + [None]:
            if k is not None and not k.metin:
                uz += 1
            elif uz:
                diziler.append(uz)
                uz = 0
        ms[kod] = diziler
        if M.yamalar:
            yamalar.append((d, M.yamalar))
        if "00-icindekiler.md" != ",".join(ic_dosyalar):
            iki_duzey.append(kod)
        enbuyuk_dosya = max([enbuyuk_dosya] + M.boyutlar)
        if asil and d["kaynak"] == "ara":
            gunluk_yaz(M, tekrar)
        bilgi(f"  {kod}: {len(M.kayitlar)} karar, {M.dosya_sayisi} dosya")
        del M
    ist["farkli"], ist["paylasan"] = farkli, paylasan
    ist["enbuyuk_dosya"] = enbuyuk_dosya

    S = ozet_sayilar(D, ist, metin_boy, ms, yamalar, iki_duzey, ornek_kayit, eski_sonda=True)

    yaz(kok, "dizin/konular.tsv", "\n".join(konu_sat) + "\n")
    manifest = {"surum": SURUM, "sema": SEMA, "depo": DEPO, "derleyen": DERLEYEN, "haklar": HAKLAR, "uyari": UYARI,
                "toplam": {"derleme": len(D), "kayit": ist["kayit"], "metinli": ist["metinli"],
                           "farkli_metin": ist["farkli"]},
                "derlemeler": manifest_d}
    yaz(kok, "veri/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    secim, gorulen = [], set()
    ekler = ornek["tahkim"] + [ornek["bayrak"][b] for b in sorted(ornek["bayrak"])] + \
        [x for x in (ornek["metinsiz"], ornek["alt"], ornek["not"]) if x]
    for kimlik, s in ekler:
        if kimlik not in gorulen:
            gorulen.add(kimlik)
            secim.append(s)
    yaz(kok, "veri/ornek.jsonl", "\n".join(secim) + "\n")
    belgeleri_yaz(kok, S, D, ist, modeller)
    yaz(kok, ".ignore", "log/\nveri/ornek.jsonl\n")
    yaz(kok, ".rgignore", "log/\nveri/ornek.jsonl\n")
    yaz(kok, ".gitattributes", "*.gz binary\n")
    return D, ist, S


# ----------------------------------------------------------------------------- doğrulama

KOK_DOSYALARI = ["AGENTS.md", "CLAUDE.md", "llms.txt", "TALIMAT.txt", "README.md", ".ignore", ".rgignore",
                 ".gitattributes"]


def agac_ozeti(kok):
    """Üretilen bütün dosyaların sha256'sı: {göreli yol: özet}."""
    oz = {}
    for alt in ("md", "dizin", "veri"):
        taban = os.path.join(kok, alt)
        for dp, dn, fn in os.walk(taban):
            if alt == "veri" and dp == taban and "bedesten" in dn:
                dn.remove("bedesten")
            dn.sort()
            for f in sorted(fn):
                p = os.path.join(dp, f)
                with open(p, "rb") as fh:
                    oz[os.path.relpath(p, kok)] = hashlib.sha256(fh.read()).hexdigest()
    for f in KOK_DOSYALARI:
        p = os.path.join(kok, f)
        if os.path.isfile(p):
            with open(p, "rb") as fh:
                oz[f] = hashlib.sha256(fh.read()).hexdigest()
    return oz


_BOSLUK = re.compile(r"\s+")


def kaynak_dizisi(M):
    """Dönüştürücü çıktısından: [(sınıf, başlık, boşluksuz gövde)], belge sırasıyla."""
    out = []
    for n in M.dugumler:
        out.append(("KONU", n.baslik, _BOSLUK.sub("", "".join(n.notlar))))
        for k in n.kayitlar:
            parca = [("KUNYE", k.kunye, [])]
            for p in k.paragraflar:
                if p.startswith("### "):
                    parca.append(("ALT", p[4:], []))
                else:
                    parca[-1][2].append(p)
            out.extend((s, t, _BOSLUK.sub("", "".join(g))) for s, t, g in parca)
    return out


def parca_dizisi(kod):
    """Parça dosyalarından (yol sırasıyla; ön bilgi, H1 ve bildirim satırı atılarak) aynı dizi."""
    out = []
    with open(os.path.join(KOK, "dizin", "konular.tsv"), encoding="utf-8") as f:
        sat = [s.rstrip("\n").split("\t") for s in f][1:]
    for s in sat:
        if s[0] != kod:
            continue
        out.append(["KONU", s[4], []])
        dizin = os.path.join(KOK, s[3])
        # konular.tsv belge sırasındadır (ön-sıra): bir düğümün kendi dosyaları alt dizinlerinden önce okunur
        dosyalar = sorted(x for x in os.listdir(dizin) if x.endswith(".md") and x.startswith(kod + ".")) \
            if s[3] and os.path.isdir(dizin) else []
        for ad in dosyalar:
            with open(os.path.join(dizin, ad), encoding="utf-8") as f:
                L = bedesten_bagla.ayikla(f.read().split("\n"))[0]   # bağlantı satırları kaynakta yok
            i = L.index("---", 1) + 1
            while not L[i]:
                i += 1
            if L[i] != "# " + s[4]:
                raise YapiHatasi(f"{ad}: H1 konu başlığıyla aynı değil")
            i += 1
            while not L[i]:
                i += 1
            if not L[i].startswith("> "):
                raise YapiHatasi(f"{ad}: bildirim satırı yok")
            for x in L[i + 1:]:
                if x.startswith("## "):
                    out.append(["KUNYE", x[3:], []])
                elif x.startswith("### "):
                    out.append(["ALT", x[4:], []])
                else:
                    out[-1][2].append(x)
    return [(a, b, _BOSLUK.sub("", "".join(c))) for a, b, c in out]


def dogrula():
    hatalar, rapor = [], []

    def hata(s):
        hatalar.append(s)

    def denetim(no, ad, once):
        yeni = len(hatalar) - once
        rapor.append(f"[{'TAMAM' if yeni == 0 else 'HATA'}] {no}. {ad}" + (f" ({yeni} hata)" if yeni else ""))

    D = defter_oku()
    # --- 1. gidiş-dönüş
    once = len(hatalar)
    toplam = collections.Counter()
    sinif_say = {}
    yama_rapor = []
    maske_bulunan, maske_say = set(), {}
    for d in D:
        M = oku(d)            # kaynak, ek/maske.tsv uygulanmış olarak okunur: parça dosyalarıyla aynı metin
        maske_bulunan |= M.maske_bulunan
        maske_say[d["kod"]] = (M.maske_sayi, M.maske_kayit)
        yama_rapor += [f"    {d['kod']} satır {no}: {e!r} -> {y!r}" for no, e, y in M.yamalar]
        a = kaynak_dizisi(M)
        try:
            b = parca_dizisi(d["kod"])
        except (YapiHatasi, OSError, ValueError, IndexError) as e:
            hata(f"1 {d['kod']}: parça dosyaları okunamadı: {e}")
            continue
        if a != b:
            j = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            xa = a[j][:2] if j < len(a) else None
            xb = b[j][:2] if j < len(b) else None
            hata(f"1 {d['kod']}: gidiş-dönüş tutmuyor (öğe {j}: kaynak {xa!r}, parça {xb!r}; "
                 f"uzunluk {len(a)}/{len(b)})")
        c = collections.Counter(x[0] for x in a)
        c["GOVDE"] = M.say["GOVDE"]
        c["harf"] = sum(len(x[1]) + len(x[2]) for x in a)
        sinif_say[d["kod"]] = c
        toplam.update(c)
    denetim(1, "gidiş-dönüş: parça dosyalarından kurulan (sınıf, başlık, boşluksuz gövde) dizisi = girdi "
            "(işlenmiş ara/ kaynağı veya depodaki JSONL)", once)
    rapor.append(f"    karşılaştırmadan önce girdide değiştirilen satır: {len(yama_rapor)}"
                 + ("" if yama_rapor else " (yok)"))
    rapor.extend(yama_rapor)
    maske = maske_oku()
    maske_satir = sum(len(x) for x in maske.values())
    maskeli = [(kod, s, n) for kod, (s, n) in maske_say.items() if s]
    rapor.append(f"    KVKK maskesi (ek/maske.tsv): {maske_satir} satır, uygulanan değişiklik "
                 f"{sum(s for _, s, _ in maskeli)}, kayıt {sum(n for _, _, n in maskeli)}"
                 + ("; derleme başına: " + "  ".join(f"{kod}={s} ({n} kayıt)" for kod, s, n in maskeli)
                    if maskeli else ""))
    rapor.append(f"    KONU {toplam['KONU']}  KUNYE {toplam['KUNYE']}  ALT {toplam['ALT']}  GOVDE {toplam['GOVDE']}"
                 f"  boşluksuz karakter {toplam['harf']}")

    # --- 2, 6, 7. boyutlar, adlar
    once = len(hatalar)
    md_boy, uzun_satir, en_uzun_satir = [], 0, 0
    ad_hata = yol_hata = kalabalik = 0
    en_uzun_yol, en_kalabalik = 0, 0
    icindekiler_boy = []
    for dp, dn, fn in os.walk(os.path.join(KOK, "md")):
        dn.sort()
        if dp == os.path.join(KOK, "md"):
            if set(dn) != {d["kod"] for d in D} or fn:
                hata("6 md/ kökündeki dizinler derlemeler.tsv ile tutmuyor")
        elif len(dn) + len(fn) > 150:
            kalabalik += 1
            hata(f"6 {os.path.relpath(dp, KOK)}: {len(dn) + len(fn)} girdi (> 150)")
        en_kalabalik = max(en_kalabalik, len(dn) + len(fn))
        for x in dn + fn:
            if not re.fullmatch(r"[a-z0-9._-]+", x):
                ad_hata += 1
                hata(f"6 geçersiz ad: {os.path.relpath(os.path.join(dp, x), KOK)}")
        for f in sorted(fn):
            p = os.path.join(dp, f)
            g = os.path.relpath(p, KOK)
            en_uzun_yol = max(en_uzun_yol, len(g))
            if len(g) > 200:
                yol_hata += 1
                hata(f"6 yol 200 karakteri aşıyor ({len(g)}): {g}")
            with open(p, "rb") as fh:
                v = fh.read()
            v_bag = v
            if not f.startswith("00-icindekiler"):   # sınır bağlantı satırları hariç ölçülür
                v = "\n".join(bedesten_bagla.ayikla(v.decode("utf-8").split("\n"))[0]).encode("utf-8")
            if len(v) > DOSYA_SINIR:
                hata(f"2 {g}: {len(v)} bayt (> 49.500)")
            if f.startswith("00-icindekiler"):
                icindekiler_boy.append(len(v))
                if len(v) > 48000:
                    hata(f"7 {g}: {len(v)} bayt (> 48.000)")
                continue
            md_boy.append(len(v))
            if not v_bag.endswith(b"\n") or v_bag.endswith(b"\n\n") or b"\r" in v_bag:
                hata(f"2 {g}: satır sonu biçimi bozuk")
            t = v.decode("utf-8")
            govde = t[t.index("\n---\n", 4) + 5:]
            for s in govde.split("\n"):
                if len(s) > 1300:
                    uzun_satir += 1
                    hata(f"2 {g}: {len(s)} karakterlik gövde satırı (> 1.300)")
                if len(s) > en_uzun_satir:
                    en_uzun_satir = len(s)
    for alt in ("dizin", "veri"):
        for dp, dn, fn in os.walk(os.path.join(KOK, alt)):
            for f in fn:
                b = os.path.getsize(os.path.join(dp, f))
                if b > 45_000_000:
                    hata(f"2 {os.path.relpath(os.path.join(dp, f), KOK)}: {b} bayt (> 45 MB)")
    md_boy.sort()
    denetim("2/6", "boyut ve ad sınırları (md/ dosya <= 49.500 bayt, gövde satırı <= 1.300, dizin/veri <= 45 MB, "
            "adlar [a-z0-9._-], yol <= 200, md/ kökü defterle aynı, alt dizinler <= 150 girdi)", once)
    if md_boy:
        rapor.append(f"    parça dosyası {len(md_boy)}  toplam {sum(md_boy)} bayt  ortanca {md_boy[len(md_boy) // 2]}"
                     f"  en büyük {md_boy[-1]}  en küçük {md_boy[0]}  en uzun gövde satırı {en_uzun_satir}"
                     f"  en uzun yol {en_uzun_yol}  en kalabalık dizin {en_kalabalik}")

    # --- 3, 4, 5. TSV, JSONL, sayılar
    once = len(hatalar)
    tum_id = set()
    kayit_toplam = konu_notu_toplam = 0
    kalinti, maske_kayitlari = [], []      # 9. denetimin bulguları (aşağıda raporlanır)
    for d in D:
        kod = d["kod"]
        tsv_id, onbellek = [], (None, None)
        try:
            with open(os.path.join(KOK, "dizin", "kararlar", kod + ".tsv"), encoding="utf-8") as f:
                bas = f.readline().rstrip("\n").split("\t")
                if bas != TSV_KARAR:
                    hata(f"3 {kod}.tsv: başlık satırı farklı")
                for no, s in enumerate(f, 2):
                    c = s.rstrip("\n").split("\t")
                    if len(c) != len(TSV_KARAR):
                        hata(f"3 {kod}.tsv:{no}: {len(c)} sütun")
                        continue
                    if not tsv_id or tsv_id[-1] != c[1]:
                        tsv_id.append(c[1])
                    if onbellek[0] != c[15]:
                        p = os.path.join(KOK, c[15])
                        if not os.path.isfile(p):
                            hata(f"3 {kod}.tsv:{no}: dosya yok: {c[15]}")
                            onbellek = (c[15], [])
                            continue
                        with open(p, encoding="utf-8") as fh:
                            onbellek = (c[15], fh.read().split("\n"))
                    L = onbellek[1]
                    j = int(c[16])
                    if j < 1 or j > len(L) or L[j - 1] != "## " + c[2]:
                        hata(f"3 {kod}.tsv:{no}: {c[15]}:{j} satırı '## {c[2][:40]}' değil")
        except OSError as e:
            hata(f"3 {kod}.tsv okunamadı: {e}")
        if len(set(tsv_id)) != len(tsv_id):
            hata(f"4 {kod}: TSV'de kimlikler ardışık/tekil değil")
        # jsonl
        js_id, js_not = [], 0
        try:
            with gzip.open(os.path.join(KOK, "veri", "kararlar", kod + ".jsonl.gz"), "rt", encoding="utf-8",
                           newline="\n") as f:
                for no, s in enumerate(f, 1):
                    try:
                        o = json.loads(s)
                    except ValueError:
                        hata(f"5 {kod}.jsonl.gz:{no}: JSON ayrıştırılamadı")
                        continue
                    if list(o) != SEMA_ANAHTARLARI:
                        hata(f"5 {kod}.jsonl.gz:{no}: anahtarlar şemayla aynı değil")
                        continue
                    if o["id"] in tum_id:
                        hata(f"4 yinelenen kimlik: {o['id']}")
                    tum_id.add(o["id"])
                    kurallar = maske.get(o["es"])
                    if kurallar:          # 9. maske kalıntısı: JSONL metni (### ara başlıkları maskelenmez)
                        g = "\n\n".join(p for p in o["metin"].split("\n\n") if not p.startswith("### "))
                        for bul, _, sno in kurallar:
                            if bul in g:
                                kalinti.append(f"9 {kod}: ek/maske.tsv satır {sno} (es {o['es']}) JSONL "
                                               f"metninde kalmış: {o['id']}")
                        maske_kayitlari.append((kod, o["dosya"], o["satir"], o["id"], o["es"], kurallar))
                    if o["tur"] == "konu-notu":
                        js_not += 1
                    else:
                        js_id.append(o["id"])
        except OSError as e:
            hata(f"5 {kod}.jsonl.gz okunamadı: {e}")
        kayit_toplam += len(js_id) + js_not
        konu_notu_toplam += js_not
        ks = None
        try:
            with open(os.path.join(KOK, "md", kod, "00-icindekiler.md"), encoding="utf-8") as f:
                m = re.search(r"^karar_sayisi: (\d+)$", f.read(), re.M)
                ks = int(m.group(1)) if m else None
        except OSError:
            pass
        if not (len(tsv_id) == len(js_id) == ks):
            hata(f"4 {kod}: TSV kimlik {len(tsv_id)}, JSONL (konu notu hariç) {len(js_id)}, karar_sayisi {ks}")
        elif tsv_id != js_id:
            hata(f"4 {kod}: TSV ve JSONL kimlik sırası farklı")
        if kod in sinif_say and sinif_say[kod]["KUNYE"] != len(js_id):
            hata(f"4 {kod}: kaynakta {sinif_say[kod]['KUNYE']} künye, JSONL'de {len(js_id)}")
    bos_yol = 0
    with open(os.path.join(KOK, "dizin", "konular.tsv"), encoding="utf-8") as f:
        for no, sat in enumerate(f, 1):
            c = sat.rstrip("\n").split("\t")
            if no == 1:
                continue
            if c[3]:
                if not os.path.isdir(os.path.join(KOK, c[3])):
                    hata(f"3 konular.tsv:{no}: dizin yok: {c[3]}")
            else:
                bos_yol += 1
                if c[6] != "0" or c[7] != "0":
                    hata(f"3 konular.tsv:{no}: yol boş ama karar/dosya sayısı sıfır değil")
    denetim("3/4/5", "konular.tsv yolları var; dizin/kararlar satırları dosyadaki '## künye' satırını gösteriyor; TSV = JSONL = karar_sayisi; "
            "kimlikler tekil; JSONL şeması", once)
    rapor.append(f"    kayıt {kayit_toplam}  (karar {kayit_toplam - konu_notu_toplam}, konu notu {konu_notu_toplam})"
                 f"  tekil kimlik {len(tum_id)}  boş başlık (yol boş) {bos_yol}")

    # --- 7. kılavuz boyutları
    once = len(hatalar)
    sinirlar = [("AGENTS.md", 6500, "bayt"), ("dizin/derlemeler.md", DERLEMELER_DIZIN_TAVAN, "bayt"), ("llms.txt", 2000, "bayt"),
                ("veri/ornek.jsonl", 400000, "bayt"), ("TALIMAT.txt", 1400, "karakter")]
    olcum = []
    for ad, sinir, birim in sinirlar:
        p = os.path.join(KOK, ad)
        if not os.path.isfile(p):
            hata(f"7 {ad} yok")
            continue
        with open(p, "rb") as f:
            v = f.read()
        b = len(v) if birim == "bayt" else len(v.decode("utf-8"))
        olcum.append(f"{ad} {b} {birim}")
        if b > sinir:
            hata(f"7 {ad}: {b} {birim} (> {sinir})")
    with open(os.path.join(KOK, "CLAUDE.md"), encoding="utf-8") as f:
        if f.read() != "@AGENTS.md\n":
            hata("7 CLAUDE.md tek satır '@AGENTS.md' değil")
    denetim(7, "kılavuz ve dizin boyutları (AGENTS.md <= 6.500, dizin/derlemeler.md <= 40.000, 00-icindekiler*.md "
            "<= 48.000, llms.txt <= 2.000, TALIMAT.txt <= 1.400 karakter, ornek.jsonl < 400.000)", once)
    rapor.append("    " + "  ".join(olcum) + f"  README.md {os.path.getsize(os.path.join(KOK, 'README.md'))} bayt"
                 + (f"  en büyük 00-icindekiler {max(icindekiler_boy)} bayt" if icindekiler_boy else ""))

    # --- 8. yinelenebilirlik: farklı özet tohumuyla ayrı süreçte ikinci üretim
    once = len(hatalar)
    rapor_ek = ""
    gecici = tempfile.mkdtemp(prefix="yapi-dogrula-")
    try:
        ortam = dict(os.environ, PYTHONHASHSEED="20261127")
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--cikti", gecici], env=ortam,
                           capture_output=True, text=True)
        if r.returncode != 0:
            hata(f"8 ikinci üretim başarısız: {r.stderr.strip()[-500:]}")
        else:
            a, b = agac_ozeti(KOK), agac_ozeti(gecici)
            fark = sorted(set(a) ^ set(b)) + sorted(k for k in a if k in b and a[k] != b[k])
            for k in fark[:20]:
                hata(f"8 iki üretim arasında fark: {k}")
            if len(fark) > 20:
                hata(f"8 ... toplam {len(fark)} farklı dosya")
            rapor_ek = f"    karşılaştırılan dosya {len(a)}, farklı {len(fark)}"
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    denetim(8, "iki üretim bayt bayt aynı (ayrı süreç, farklı PYTHONHASHSEED; sha256)", once)
    rapor.append(rapor_ek)

    # --- 9. KVKK maskesi: her satır bir kayıtta bulundu, maskelenen dizgi md/ ve JSONL'de kalmadı
    once = len(hatalar)
    for no, es in maske_eksikleri(maske_bulunan):
        hata(f"9 ek/maske.tsv satır {no} (es {es}): 'bul' o es değerli hiçbir kaydın gövdesinde yok")
    for x in kalinti:
        hata(x)
    onbellek = (None, None)
    for kod, dosya, satir, kimlik, es, kurallar in sorted(maske_kayitlari, key=lambda x: (x[1], x[2])):
        if onbellek[0] != dosya:
            try:
                with open(os.path.join(KOK, dosya), encoding="utf-8") as f:
                    onbellek = (dosya, f.read().split("\n"))
            except OSError as e:
                hata(f"9 {kod}: {dosya} okunamadı: {e}")
                onbellek = (dosya, [])
        L = onbellek[1]
        # kaydın bloğu: '## künye' satırından (konu notunda ilk paragraftan) sonraki '## ' satırına kadar;
        # başlık satırları (# ile başlayan) maskelenmez, sar() ile bölünmüş satırlar paragrafta birleştirilir
        bas = satir if 0 < satir <= len(L) and L[satir - 1].startswith("## ") else satir - 1
        son = next((i for i in range(bas, len(L)) if L[i].startswith("## ")), len(L))
        blok = "\n".join(x for x in L[max(bas, 0):son] if not x.startswith("#"))
        govde = "\n\n".join(p.replace("\n", " ") for p in blok.split("\n\n"))
        for bul, _, sno in kurallar:
            if bul in govde:
                hata(f"9 {kod}: ek/maske.tsv satır {sno} (es {es}) "
                     f"{dosya}:{satir} bloğunda kalmış: {kimlik}")
    denetim(9, "KVKK maskesi: kurallar kaynak kayıtlarla eşleşiyor; maskelenen dizgi "
            "kayıtların md/ bloğunda ve JSONL metninde yok", once)
    if any(d["kaynak"] == "veri" for d in D):
        rapor.append("    JSONL girdisinde kural eşleşmesi, maskesiz metin yerine es değerinden denetlendi.")
    rapor.append(f"    maskeli es değerli kayıt {len(maske_kayitlari)}  (değişiklik sayıları 1. denetimin altında)")

    metin = ["yapi.py --dogrula", f"sürüm {SURUM}", ""] + [x for x in rapor if x] + [""]
    metin += ["HATALAR:"] + hatalar if hatalar else ["Sonuç: TAMAM, bütün denetimler geçti."]
    if hatalar:
        metin.append(f"Sonuç: {len(hatalar)} HATA")
    cikti = "\n".join(metin) + "\n"
    with open(os.path.join(KOK, "log", "yapi.log"), "w", encoding="utf-8") as f:
        f.write(cikti)
    sys.stdout.write(cikti)
    return 1 if hatalar else 0


def secenekler(argv):
    p = argparse.ArgumentParser(
        prog="yapi.py",
        description="derlemeler.tsv + ara/<ad>/<ad>.md -> md/, dizin/, veri/ ve kılavuz dosyaları. "
                    "Seçenek verilmezse her şeyi baştan üretir (md/, dizin/, veri/ silinip yeniden yazılır).",
        epilog="Elle düzeltme: ek/<ad>.basliklar.tsv (başlık sınıfı), ek/<ad>.satirlar.tsv (kaynak satırı), "
               "ek/maske.tsv (KVKK maskesi; id/es maskeden önce hesaplanır).",
        usage="python3 yapi.py [-h] [--dogrula | --belgeler | --cikti DİZİN]", add_help=False)
    p.add_argument("-h", "--help", action="help", help="bu yardımı yazar ve çıkar; hiçbir şey üretmez")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--dogrula", action="store_true",
                   help="üretilmiş ağacı denetler, log/yapi.log yazar; hata varsa sıfırdan farklı çıkar")
    g.add_argument("--belgeler", action="store_true",
                   help="yalnız kılavuz dosyalarını depodaki veriden yeniden yazar; karar metnine dokunmaz, "
                        "ara/ ve ek/maske.tsv istemez")
    g.add_argument("--cikti", metavar="DİZİN",
                   help="çıktıları depo yerine DİZİN altına yazar, günlüklere dokunmaz (yinelenebilirlik denetimi)")
    return p.parse_args(argv)


def main(argv):
    s = secenekler(argv)          # --help ve bilinmeyen seçenek burada çıkar; hiçbir şey yazılmaz
    try:
        if s.dogrula:
            return dogrula()
        if s.belgeler:
            belgeler(KOK)
            return 0
        if s.cikti:
            uret(s.cikti, sessiz=True)
            return 0
        D, ist, S = uret(KOK)
        print(f"{len(D)} derleme · {binlik(ist['sayfa'])} sayfa · {binlik(ist['karar'])} karar "
              f"({binlik(ist['yabanci'])} yabancı) · {binlik(ist['konu'])} konu · {binlik(ist['dosya'])} dosya · "
              f"{mb(ist['md_bayt'])} MB md · {mb(ist['gz_bayt'])} MB veri · en büyük dosya "
              f"{binlik(ist['enbuyuk_dosya'])} bayt · metinsiz künye {binlik(ist['metinsiz'])} · konu notu "
              f"{binlik(ist['konu_notu'])} · yil_supheli {binlik(ist['yil_supheli'])}")
        return 0
    except YapiHatasi as e:
        print("HATA:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
