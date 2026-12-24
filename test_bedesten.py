#!/usr/bin/env python3
"""Bedesten metin başlığı kuralı (hukuk prosu, 2026-11-27) için sınamalar.

Çalıştırma: python3 test_bedesten.py
Kural: başlıkta açık karar no var ve künyedeki değilse bağlantı yok (metin_numarasi_farkli, tüm mahkemeler);
BAM başlığında karar no yok/karartılmışsa bağlantı yok (metinde_karar_no_yok).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "araclar"))
from bedesten_eslestir import baslik_denetle, baslik_metni, daire_basta  # noqa: E402

BAM_FARKLI = ("T.C.\nİZMİR\nBÖLGE ADLİYE MAHKEMESİ\n6. HUKUK DAİRESİ\n\nT Ü R K M İ L L E T İ A D I N A\n"
              "İ S T İ N A F K A R A R I\n\nDOSYA NO : 2022/1385\nKARAR NO : 2022/2065\n\nİNCELENEN KARARIN\n"
              "MAHKEMESİ : İZMİR 3. ASLİYE TİCARET MAHKEMESİ\nTARİHİ : 08/02/2022\nESAS NO : 2021/958\nKARAR NO : 2022/106\n")
BAM_KARARTILMIS = ("T.C. KONYA BAM .. HUKUK DAİRESİ\nT.C.\nKONYA\nBÖLGE ADLİYE MAHKEMESİ\n.. HUKUK DAİRESİ\n\n"
                   "DOSYA NO :\nKARAR NO :\n\nT Ü R K M İ L L E T İ A D I N A\nİNCELENEN KARARIN\n"
                   "MAHKEMESİ : KONYA .. ASLİYE TİCARET MAHKEMESİ\nTARİHİ : 04/07/2019\nNUMARASI : .... Esas .... Karar\n")
BAM_NOKTALI = "T.C. ANKARA BÖLGE ADLİYE MAHKEMESİ 21.HUKUK DAİRESİ .... TÜRK MİLLETİ ADINA KARAR ... İNCELENEN DOSYANIN"
BAM_ESAS_KARAR = ("ANKARA BAM 26. HUKUK DAİRESİ 2021/1021 Esas - 2024/165 Karar T.C. ANKARA BÖLGE ADLİYE MAHKEMESİ "
                  "26. HUKUK DAİRESİ ESAS NO : 2021/1021 KARAR NO : 2024/165 İNCELENEN KARARIN MAHKEMESİ : ANKARA")
BAM_YALNIZ_ALT = ("T.C. İSTANBUL BÖLGE ADLİYE MAHKEMESİ 35. HUKUK DAİRESİ DOSYA NO: 2018/3484 İNCELENEN KARARIN "
                  "MAHKEMESİ: İSTANBUL 5. ASLİYE TİCARET MAHKEMESİ KARAR NO : 2018/1939")
BAM_YAZIM = "T.C. İSTANBUL BÖLGE ADLİYE MAHKEMESİ 44. HUKUK DAİRESİ DOSYA NO: 2022/664 KARAR NO: 2024/1835984) İNCELENEN"
YARGITAY = ("Hukuk Genel Kurulu 2017/1281 E. , 2018/35 K. \"İçtihat Metni\" MAHKEMESİ :Asliye Hukuk Mahkemesi "
            "... (Yargıtay HGK 2010/1 E., 2010/5 K. sayılı kararı)")
YARGITAY_FARKLI = "3. Hukuk Dairesi 2019/100 E. , 2019/200 K. \"İçtihat Metni\""
DANISTAY = "Danıştay 6. Daire Başkanlığı 2019/123 E. , 2020/45 K. \"İçtihat Metni\""


def kayit(tur, karar):
    return {"tur": tur, "karar": karar}


DURUMLAR = [
    ("BAM başlıkta başka karar no (İzmir 2069 -> 2065)", kayit("bam", "2022/2069"), BAM_FARKLI, "metin_numarasi_farkli"),
    ("BAM başlık künyeyle tutuyor", kayit("bam", "2022/2065"), BAM_FARKLI, None),
    ("BAM alt mahkeme karar no'su sayılmaz", kayit("bam", "2022/106"), BAM_FARKLI, "metin_numarasi_farkli"),
    ("BAM karartılmış boş alanlar (Konya)", kayit("bam", "2022/608"), BAM_KARARTILMIS, "metinde_karar_no_yok"),
    ("BAM noktalı karartma", kayit("bam", "2022/201"), BAM_NOKTALI, "metinde_karar_no_yok"),
    ("BAM 'esas - karar' biçimi", kayit("bam", "2024/165"), BAM_ESAS_KARAR, None),
    ("BAM 'esas - karar' biçimi, farklı", kayit("bam", "2024/169"), BAM_ESAS_KARAR, "metin_numarasi_farkli"),
    ("BAM kendi karar no yok, yalnız alt mahkemede geçiyor", kayit("bam", "2018/1939"), BAM_YALNIZ_ALT, "metinde_karar_no_yok"),
    ("BAM resmî metinde bitişik rakam (1835 != 1835984)", kayit("bam", "2024/1835"), BAM_YAZIM, "metin_numarasi_farkli"),
    ("Yargıtay HGK tutuyor (atıf yapılan karar engel değil)", kayit("yargitay", "2018/35"), YARGITAY, None),
    ("Yargıtay başlıkta farklı karar no", kayit("yargitay", "2019/201"), YARGITAY_FARKLI, "metin_numarasi_farkli"),
    ("Yargıtay başlıkta numara yok -> BAM kuralı uygulanmaz", kayit("yargitay", "2019/201"), "Hukuk Dairesi İçtihat Metni", None),
    ("Danıştay tutuyor", kayit("danistay", "2020/45"), DANISTAY, None),
    ("Danıştay farklı", kayit("danistay", "2020/46"), DANISTAY, "metin_numarasi_farkli"),
    ("Yargıtay HGK daireli esas (2012/7-1092 E.), alt mahkeme numaraları engel değil", kayit("yargitay", "2013/758"),
     "Hukuk Genel Kurulu 2012/7-1092 E. , 2013/758 K. MAHKEMESİ : Hatay NUMARASI : 2004/2299 E- 2005/272 K.", None),
    ("Yargıtay HGK daireli esas, farklı karar no", kayit("yargitay", "2013/759"),
     "Hukuk Genel Kurulu 2012/7-1092 E. , 2013/758 K.", "metin_numarasi_farkli"),
    ("Yargıtay esas yılı resmî metinde bozuk (209/11154 E.)", kayit("yargitay", "2010/12156"),
     "2. Hukuk Dairesi 209/11154 E. , 2010/12156 K. MAHKEMESİ : Silifke NUMARASI : Esas no: 2006/391 Karar no:2009/88", None),
    ("BAM 'karar n:' kısaltması; 'dosya no 2020/457 karar' karar sayılmaz", kayit("bam", "2021/1193"),
     "T.C. İSTANBUL BÖLGE ADLİYE MAHKEMESİ 43. HUKUK DAİRESİ DOSYA N: 2020/457 KARAR N: 2021/1193 TÜRK MİLLETİ ADINA", None),
    ("BAM 'karar n:' kısaltması, farklı", kayit("bam", "2021/1194"),
     "T.C. İSTANBUL BÖLGE ADLİYE MAHKEMESİ 43. HUKUK DAİRESİ DOSYA N: 2020/457 KARAR N: 2021/1193 TÜRK MİLLETİ ADINA",
     "metin_numarasi_farkli"),
    ("Baştaki sıfır", kayit("yargitay", "2018/35"), "Hukuk Genel Kurulu 2017/1281 E. , 2018/0035 K.", None),
]


def main():
    hata = 0
    for ad, r, metin, bek in DURUMLAR:
        gel = baslik_denetle(r, baslik_metni(metin))
        if gel != bek:
            hata += 1
            print(f"HATA: {ad}: beklenen {bek!r}, gelen {gel!r}")
    daire = {"anahtar": "bam|istanbul-bam-8hd|k2025/974"}
    basliklar = (
        ("T.C. İstanbul BAM 8. Hukuk Dairesi", True),
        ("İSTANBUL BAM 8.HUKUK DAİRESİ", True),
        ("İstanbul Bölge Adliye Mahkemesi 8. Hukuk Dairesi", True),
        ("T.C. İzmir BAM 8. Hukuk Dairesi", False),
        ("T.C. İstanbul BAM 18. Hukuk Dairesi", False),
        ("T.C. İstanbul BAM 8. Ceza Dairesi", False),
        ("T.C. Ankara BAM 4. Hukuk Dairesi İstanbul BAM 8. Hukuk Dairesi", False),
        ("Atıf: İstanbul BAM 8. Hukuk Dairesi", False),
        ("T.C. İSTANBUL BÖLGE ADLİYE MAHKEMESİ BAM 8. HUKUK DAİRESİ Esas-Karar No: 2023/90 - 2025/206", True),
        ("T.C. İSTANBUL BÖLGE ADLİYE MAHKEMESİ BAM 9. HUKUK DAİRESİ Esas-Karar No: 2023/90 - 2025/206", False),
        ("T.C. ANKARA BÖLGE ADLİYE MAHKEMESİ BAM 8. HUKUK DAİRESİ Esas-Karar No: 2023/90 - 2025/206", False),
    )
    for baslik, bek in basliklar:
        if daire_basta(daire, baslik_metni(baslik)) != bek:
            hata += 1
            print(f"HATA: daire denetimi: {baslik}")
    # kaldirilan.jsonl: geri alınan bağlantılar eklenmez, geçersiz satır reddedilir
    import json
    import tempfile
    from pathlib import Path
    from unittest.mock import patch
    import bedesten_bagla as BB
    import bedesten_eslestir as BE
    with tempfile.TemporaryDirectory() as kok:
        os.makedirs(os.path.join(kok, "veri", "bedesten", "eslesmeler"))
        satir = {"match_status": "kesin", "bedesten_document_id": "1145502000", "neden": None,
                 "bedesten_url": "https://mevzuat.adalet.gov.tr/ictihat/1145502000"}
        with open(os.path.join(kok, BB.ESLESME_DIZIN, "parti-01.jsonl"), "w", encoding="utf-8") as f:
            for i in ("a:1", "a:2"):
                f.write(json.dumps(dict(satir, id=i)) + "\n")
        kald = os.path.join(kok, BB.KALDIRILAN)
        with open(kald, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "a:1", "bedesten_document_id": "1145502000", "neden": "bedesten_cift_kunye"}) + "\n")
        if set(BB.baglantilari_oku(kok)) != {"a:2"}:
            hata += 1
            print("HATA: kaldirilan.jsonl kaydı bağlantıyı kaldırmadı")
        # Aynı belgeye bağlı iki kayıttan yalnız birinin bağlantısı geri alınmış.
        with patch.object(BE, "ROOT", Path(kok)):
            kayitlar = [{"id": i, "tur": "yargitay", "kod": "a"} for i in ("a:1", "a:2")]
            j = BE.ilerleme_yaz(kayitlar, {})
            rapor = (Path(kok) / "veri/bedesten/PROGRESS.md").read_text(encoding="utf-8")
            if (j["islenen"], j["baglanti_mrfg_id"], j["baglanti_kaldirilan"], j["baglanti_aktif"]) != (2, 2, 1, 1) \
                    or not all(f"| {k} | 1 / 2 (%50.0) |" in rapor for k in ("yargitay", "a")):
                hata += 1
                print("HATA: geri alınan bağlantı ilerleme sayımına yansımalı")
        for kotu in ({"id": "a:2", "bedesten_document_id": "999999", "neden": "bedesten_cift_kunye"},
                     {"id": "a:2", "bedesten_document_id": "1145502000", "neden": "baska"}):
            with open(kald, "w", encoding="utf-8") as f:
                f.write(json.dumps(kotu) + "\n")
            try:
                BB.baglantilari_oku(kok)
                hata += 1
                print(f"HATA: geçersiz kaldırma kaydı kabul edildi: {kotu}")
            except ValueError:
                pass
    # tarih denetimi: hüküm cümlesindeki tarih (bedesten_tarih_denetle.py)
    from bedesten_tarih_denetle import hukum_tarihi, yazim_farki_mi
    for metin, bek in HUKUM:
        gel = hukum_tarihi(metin)
        if gel != bek:
            hata += 1
            print(f"HATA: hüküm tarihi {metin[-60:]!r}: beklenen {bek!r}, gelen {gel!r}")
    from bedesten_tarih_denetle import sinifla
    for k, h, e, bek in SINIF:
        if sinifla(k, h, e) != bek:
            hata += 1
            print(f"HATA: sinifla({k}, {h}, {e}) = {sinifla(k, h, e)} != {bek}")
    for k, h, bek in (("2009-05-28", "2008-05-28", True), ("2016-05-05", "2016-12-05", True),
                      ("2021-03-04", "2021-04-03", True), ("2025-02-24", "2025-02-26", False)):
        if yazim_farki_mi(k, h) != bek:
            hata += 1
            print(f"HATA: yazim_farki_mi({k}, {h}) != {bek}")
    from bedesten_tarih_denetle import etiketli_tarihler
    for metin, bek in (("İSTİNAF KARAR TARİHİ: 25/03/2026 ... KARAR YAZIM TARİHİ : 26/03/2026", {"2026-03-25"}),
                       ("KARAR TARİHİ : 17/03/2021 GEREKÇELİ KARARIN YAZILDIĞI TARİH : 19/03/2021", {"2021-03-17"}),
                       ("İSTİNAF KARARININ VERİLDİĞİ TARİH: 08/04/2026", {"2026-04-08"}),
                       ("Karar Tarihi: 06/02/2025", {"2025-02-06"})):
        if etiketli_tarihler(metin) != bek:
            hata += 1
            print(f"HATA: etiketli_tarihler({metin!r}) = {etiketli_tarihler(metin)} != {bek}")
    # şüpheli bağlantı satırı: tanınır, ayikla ile çıkar, md bağlantısız hâline döner
    url = "https://mevzuat.adalet.gov.tr/ictihat/1145502000"
    uyarili = BB.baglanti_satiri(url, "Bedesten künyesindeki karar tarihi (24.02.2025) metindeki hüküm tarihiyle "
                                      "(26.02.2025) uyuşmuyor; metin bu künyeye ait olmayabilir.")
    for s, bek in ((BB.baglanti_satiri(url), True), (uyarili, True), (uyarili + " ⚠ ikinci", False),
                   (BB.ONEK + url + ") ", False), (BB.ONEK + url + ")x", False)):
        if BB.baglanti_mi(s) != bek:
            hata += 1
            print(f"HATA: baglanti_mi({s!r}) != {bek}")
    for kotu in ("", " boşluklu", "iki\nsatır", "⚠ iç içe"):
        try:
            BB.baglanti_satiri(url, kotu or " ")
            hata += 1
            print(f"HATA: geçersiz uyarı kabul edildi: {kotu!r}")
        except ValueError:
            pass
    md = ["## Yargıtay 3. HD 2025/1035 K.", "", "alıntı", ""]
    if BB.ayikla(md[:2] + [uyarili, ""] + md[2:])[0] != md:
        hata += 1
        print("HATA: uyarılı bağlantı satırı ayikla ile çıkmadı")
    if hata:
        sys.exit(f"test_bedesten.py: {hata} hata")
    print(f"test_bedesten.py: {len(DURUMLAR)} başlık + {len(basliklar)} daire + 3 kaldırma + ilerleme sayımı + {len(HUKUM)} hüküm tarihi + bağlantı satırı denetimleri geçti")


HUKUM = [
    ("ONANMASINA, 1086 sayılı Kanun’un 440. maddesi gereğince karar düzeltme yolu açık olmak üzere, "
     "26.02.2025 tarihinde oy birliğiyle karar verildi.", "2025-02-26"),
    ("temyiz itirazlarının reddine 21.2.2001 gününde oybirliği ile karar verildi.", "2001-02-21"),
    ("KESİN olmak üzere oy birliği ile karar verildi. 09/10/2025 Başkan Üye", "2025-10-09"),
    ("oy birliği ile karar verildi.16/05/2025 ... Başkan ... *e-imzalıdır*", "2025-05-16"),
    ("açıkça okunup usulen anlatıldı. 04/11/2025\n\nKatip ... Hakim ...", "2025-11-04"),
    # karşı oy sonda: hüküm cümlesi yine bulunur
    ("ONANMASINA, 13.05.2015 tarihinde oyçokluğuyla karar verildi.\n\nKARŞI OY\n... 20.10.2012 tarihli "
     "dilekçesiyle ... sayın çoğunluğun görüşüne katılmıyorum.", "2015-05-13"),
    # olay anlatımı ("karar verildiği", "karar verilmiştir") hüküm cümlesi sayılmaz
    ("mahkemece 12.03.2019 tarihinde davanın reddine karar verildiği anlaşılmıştır.", None),
    ("Mahkemece ilk olarak 25.6.2012 tarihinde karar verilmiş, bu karar bozulmuştur.", None),
    ("Kararın tebliğinden itibaren 15 gün içinde temyiz yolu açık olmak üzere karar verildi.", None),
    # hüküm cümlesinden sonraki kâtip damgası / yazım tarihi sayılmaz
    ("BOZULMASINA, 28.05.2013 tarihinde oybirliğiyle karar verildi.\n\n31.05.2013 / AY", "2013-05-28"),
    # aynı cümlede iki tarih: "karar verildi"ye en yakını
    ("18.08.2006 tarihinde yapılan pay satışına ilişkin hükmün BOZULMASINA 5.4.2010 tarihinde oybirliğiyle karar verildi.",
     "2010-04-05"),
    ("17.03.2015 tarihinde yapılan birinci müzakerede, 24.03.2015 tarihinde yapılan ikinci müzakerede oyçokluğuyla "
     "karar verildi.", "2015-03-24"),
    # karşı oydaki alıntı hükmü ezmez
    ("ONANMASINA, 26.02.2025 tarihinde oy birliğiyle karar verildi.\n\nKARŞI OY\nDairenin reddine karar verildi. "
     "01/02/2019 tarihli kararı ...", "2025-02-26"),
    ("Dair, oy çokluğu ile karar verildi.29/09/2025\n\nMUHALEFET ŞERHİ\n... 14.07.2025 tarihinde ... karar verildi.",
     "2025-09-29"),
    # gövdede alıntılanan eski karar (son 2.500 karakterin dışında) hüküm sayılmaz
    ("16.05.1956 tarihinde ilk toplantıda ittifakla karar verildi. " + "gerekçe " * 400
     + "10.01.2024. tarihinde oy birliğiyle karar verildi.", "2024-01-10"),
    # hüküm cümlesi tanınmazsa son eşleşme alıntı olabilir; sinifla bunu uzak_tarih sayar
    ("16.05.1956 tarihinde ilk toplantıda ittifakla karar verildi. " + "gerekçe " * 400
     + "tarihinde oy birliğiyle karar verilmiştir.", "1956-05-16"),
]

SINIF = [
    ("2025-02-24", "2025-02-26", set(), "farkli"),
    ("2025-02-26", "2025-02-26", set(), "uyusuyor"),
    ("2026-03-25", "2026-03-26", {"2026-03-25"}, "etiketli"),
    ("2009-05-28", "2008-05-28", set(), "yazim_farki"),
    ("2008-05-28", "2019-05-28", set(), "uzak_tarih"),
    ("2024-01-10", "1956-05-16", set(), "uzak_tarih"),
    ("2023-07-06", "2023-09-26", set(), "farkli"),
]


if __name__ == "__main__":
    main()
