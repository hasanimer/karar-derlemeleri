#!/usr/bin/env python3
"""araclar/ara.py ve araclar/cilt.py için sınamalar. Çalıştırma: python3 test_ara.py (md/ gerekir)."""
import json
import os
import subprocess
import sys
import tempfile
import zipfile

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "araclar"))
import ara  # noqa: E402


def calistir(arac, *arg):
    r = subprocess.run([sys.executable, os.path.join(KOK, "araclar", arac), *arg], capture_output=True, text=True,
                       encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return r.returncode, r.stdout, r.stderr


def main():
    n = 0

    def tut(kosul, *bilgi):
        nonlocal n
        assert kosul, bilgi
        n += 1

    # uzun mahkeme adları kısa biçime çevrilir (girdi sadeleştirilmiştir)
    for uzun, kisa in (("Yargıtay 3. Hukuk Dairesi", "3hd"), ("Yargıtay Hukuk Genel Kurulu", "hgk")):
        k = ara.mahkeme_kisalt(ara.F(uzun))
        tut(kisa in k.replace(" ", "").replace(".", ""), uzun, k)

    # künye: -b'siz de bulunur, numara tam eşlenir
    for sorgu in (["-b", "3. HD 2018/6854 K."], ["3. HD 2018/6854 K."], ["Yargıtay 3. Hukuk Dairesi 2018/6854 K."]):
        kod, cikti, hata = calistir("ara.py", *sorgu)
        tut(kod == 0 and "2018/6854" in cikti and "md/kira-v8-c6/" in cikti, sorgu, kod, cikti[:300], hata[:300])
    # yazılış biçimleri (künye: 'Yargıtay 3. HD 2018/6854 K.'), işaret, tarih, daireli esas, dolgu sözcükler
    kisa = ara.F("Yargıtay 3. HD 2018/6854 K.")
    ibk = ara.F("Yargıtay İBK 01.01.2018 tarihli, 2016/2 E., 2018/4 K.")
    aym = ara.F("AYM 13.05.2025 tarihli, 2023/8548 Başvuru No.")
    for sorgu, kunye, beklenen in (
            ("Yargıtay 3. HD 20.06.2018 T., 2017/5555 E., 2018/6854 K.", kisa, True),
            ("Yargıtay 3. HD E. 2017/3-111 K. 2018/6854", kisa, True),
            ("Yargıtay 3. HD'nin 2018/6854 sayılı kararı", kisa, True),
            ("T.C. Yargıtay 3. Hukuk Dairesinin 2018/6854 sayılı ilamı", kisa, True),
            ("3. HD K. 2018/6854", kisa, True), ("3. HD E. 2018/6854", kisa, False), ("13. HD 2018/6854", kisa, False),
            ("Yargıtay İBK 1/1/2018 T., 2018/4 K.", ibk, True), ("Yargıtay İBK 2.1.2018 T., 2018/4 K.", ibk, False),
            ("Yargıtay İçtihadı Birleştirme Hukuk Genel Kurulu 2018/4 K.", ibk, True),
            ("İBK K. 2016/2", ibk, False), ("İBK E. 2016/2", ibk, True), ("İBK 2016/2", ibk, True),
            ("AYM, B. No: 2023/8548", aym, True), ("Anayasa Mahkemesi 2023/8548 Başvuru No.", aym, True)):
        tut(ara.KunyeTerimi(ara.F(sorgu)).uyar(kunye, kunye)[0] is beklenen, sorgu)
    # alıntıda yalnız gizlenen eski sürümde geçen numara güncel künyelerde de aranır; yanlış mercide ipucu verilir
    kod, cikti, hata = calistir("ara.py", "2024/4280")
    tut(kod == 0 and "2024/4280 K." in cikti, kod, hata[:300])
    kod, cikti, hata = calistir("ara.py", "-b", "Yargıtay 19. CD 2018/6854")
    tut(kod == 1 and "aynı numarayı taşıyanlar" in hata, kod, hata[:300])
    kod, cikti, hata = calistir("ara.py", "-b", "2018/685")
    tut("2018/6854" not in cikti, cikti[:300])

    # eski sürümler yalnız istenince
    kod, cikti, hata = calistir("ara.py", "-d", "kira", "tahliye taahhudu")
    tut("md/kira/" not in cikti and "eski" in ara.F(hata), hata[:300])
    kod, cikti, hata = calistir("ara.py", "-d", "=kira", "tahliye taahhudu")
    tut("md/kira/" in cikti and "ESKİ SÜRÜM" in cikti, cikti[:300])

    # ciltler: eski sürüm işareti, ZIP içeriği, bilinmeyen kod
    with tempfile.TemporaryDirectory() as g:
        yardim = calistir("cilt.py", "-h")[1]
        cikti_secenegi = ["--cikti", g] if "--cikti" in yardim else None
        if cikti_secenegi:
            kod, cikti, hata = calistir("cilt.py", "arsa-payi-ilk", "--zip", *cikti_secenegi)
            tut(kod == 0 and "ESKİ SÜRÜM" in hata + cikti, kod, hata[:300])
            zipler = [os.path.join(d, f) for d, _, fs in os.walk(g) for f in fs if f.endswith(".zip")]
            tut(len(zipler) == 1, zipler)
            with zipfile.ZipFile(zipler[0]) as z:
                adlar = z.namelist()
            tut(any(a.endswith("arsa-payi-ilk.konular.tsv") for a in adlar) and any("TALIMAT" in a for a in adlar), adlar)
    kod, cikti, hata = calistir("cilt.py", "boyle-bir-kod-yok")
    tut(kod != 0 and "Traceback" not in hata, kod, hata[:300])

    # claude.ai becerisi: ZIP kaynakla aynı, açıklama en çok 200 karakter
    with open(os.path.join(KOK, "claude", "karar-derlemeleri", "SKILL.md"), encoding="utf-8") as f:
        beceri = f.read()
    with zipfile.ZipFile(os.path.join(KOK, "claude", "karar-derlemeleri.zip")) as z:
        tut(z.namelist() == ["karar-derlemeleri/SKILL.md"] and
            z.read("karar-derlemeleri/SKILL.md").decode("utf-8") == beceri, "ZIP güncel değil")
    aciklama = next(x for x in beceri.split("\n") if x.startswith("description: "))[len("description: "):]
    tut(len(aciklama) <= 200, len(aciklama))
    for yol in (".claude-plugin/marketplace.json", "claude/.claude-plugin/plugin.json"):
        with open(os.path.join(KOK, yol), encoding="utf-8") as f:
            tut(json.load(f)["name"] == "karar-derlemeleri", yol)
    print(f"test_ara.py: {n} denetim geçti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
