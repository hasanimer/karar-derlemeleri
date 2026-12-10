# Devir notu (08.12.2026, 10.12.2026'da güncellendi)

Bu not, yarım kalan işi `ek/maske.tsv` bulunan bilgisayarda sürdürmek içindir. İş bitince bu dosyayı silin.

## Yapılanlar (main'de)

- **#2 çift künye:** Yargıtay 3. HD 2025/1035 K. (`adi-ortaklik`, iki kayıt) altındaki UYAP bağlantısı kaldırıldı. Bedesten aynı metni 2024/2036 E., 2025/1035 K. (1145502000) ve 2024/983 E., 2025/1179 K. (1145514900) künyeleriyle yayımlıyor. Künye ve alıntı değişmedi. Geri alınan bağlantılar `veri/bedesten/kaldirilan.jsonl` dosyasında tutulur; `araclar/bedesten_bagla.py` bu kayıtlara bağlantı eklemez. Issue'da sözü geçen diğer 66 çift gelirse aynı dosyaya satır eklenir.
- **#1 lisans:** `LICENSE` eklendi: yalnız araçlar ve betikler (`araclar/`, `*.py`, `*.sh`) MIT. Derleme içeriği kapsam dışında. README'de ve `yapi.py` şablonunda "Lisans" paragrafı var.
- **Yedi yeni derleme kaynak tablolarına eklendi** (`derlemeler.tsv`, `indir.tsv`, `kaynaklar.tsv`). Toplam 67 satır, 24 yeni PDF:
  - `tasinir-satis`, `eser`, `muspet-menfi-zarar`, `faiz-c1`…`faiz-c14`, `ihtar-c1`…`ihtar-c5`: Borçlar ve sözleşmeler
  - `ihtiyari-arabuluculuk`: Arabuluculuk ve tahkim (Dava Şartı Arabuluculuk serisinden sonra)
  - `mal-rejimi`: V2 V1'in yerini aldı (`kod` aynı, `ad` `Mal_Rejiminin_Tasfiyesi_Emsal_Kararlar_V2`)
  - `yapi.py`'nin kayıt denetimi 67 satırla geçti.
- **Dört yeni derleme daha eklendi (10.12.2026)**, yine yalnız kaynak tablolarına. Toplam 75 satır, 8 yeni PDF:
  - `kira-tespit-vekalet` (Kira Tespit Davasında Karşı Vekâlet Ücreti, V2): Borçlar ve sözleşmeler, `kira`dan sonra
  - `imar-ihya-c1`…`imar-ihya-c5` (İmar İhya Davası, 5 cilt, Drive klasörü): İmar hukuku
  - `yemin-delili`, `isticvap`: Usul hukuku, `ispat`tan sonra
  - `yapi.py`: seri gönderisi artık klasör adındaki cilt sayısından önceki kısımdan bulunur (`Imar_Ihya_5_Cilt_KLASOR` → `imar-ihya`); eski kural bunu `imar` sanıyordu. Faiz, İhtar ve Arabuluculuk aynı sonucu verir.
  - Kayıt denetimi 75 satırla geçti (`ara/` girdileri yokken, girdi denetimi atlanarak). 8 PDF'in indiği doğrulandı; çevrilmedi.

## Durum: main şu an tutarsız

`derlemeler.tsv` 75 derlemeyi listeliyor, ama `md/`, `dizin/`, `veri/`, README ve AGENTS.md hâlâ 44 derlemelik üretimi gösteriyor. Ağaç `yapi.py` ile yeniden üretilene kadar böyle kalır.

## Kalan adımlar (maskenin olduğu bilgisayarda)

1. `git pull`
2. Yeni PDF'leri indirin. `indir.sh` var olanları atlar:
   `./indir.sh`
3. Yeni PDF'leri dönüştürün:
   `for f in pdf/{Tasinir,Eser,Ihtiyari,Mal_Rejiminin_Tasfiyesi_Emsal_Kararlar_V2,Muspet,Faiz,Ihtar,Isticvap,Yemin,Kira_Tespit,Imar_Ihya}*.pdf; do ./cevir.sh "$f"; done`
   Her biri için `log/<ad>.log` içinde "Sonuç: TAM EŞLEŞME" olmalı.
4. Yeni derlemelerdeki kişisel verileri tespit edip okuyucu denetiminden geçirin; satırları `ek/maske.tsv`'ye ekleyin. Maske satırları maskelenmemiş metnin `es` özetine bağlıdır. Mal Rejimi V2 yeni metin olduğu için V1'in maske satırları ona uymayabilir; `--dogrula` bulunamayan satırları hata olarak verir.
5. Üretin ve doğrulayın:
   `python3 yapi.py && python3 yapi.py --dogrula`
6. Bedesten eşleştirmesi: yeni derlemeler için `araclar/bedesten_eslestir.py` partileri (`veri/bedesten/README.md`).
7. `python3 test_bedesten.py && python3 test_kunye.py`, ardından `python3 araclar/bedesten_bagla.py --denetle`.

## Dikkat

- Bu bilgisayarda (macOS) 24 yeni PDF indirildi ve pdf-md ile `ara/` altına çevrildi; denenen Faiz Cilt 9 tam eşleşti. `pdf/` ve `ara/` git'e girmez; diğer bilgisayarda adım 2 ve 3 yeniden yapılır.
- `test_kunye.py`, `ara/` klasörü varsa içinde eski derlemelerin başlıklarını arar. `ara/` yalnız yeni derlemeleri içeriyorsa bu denetim düşer (beklenen durum; eski `ara/` çıktılarıyla geçer).
- `ek/maske.tsv` maskelenen değerlerin açık hâlini içerir: GitHub, e-posta ya da bulut üzerinden taşımayın.
- İmar İhya cilt adları Drive klasöründeki dosya adlarından alındı.
- İhtar cilt konuları ("Nitelik, Şekil, Tebliğ" vb.) dosya adlarından türetildi; PDF kapaklarıyla karşılaştırılmadı.
