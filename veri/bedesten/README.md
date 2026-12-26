# Bedesten eşleştirme

Derleme künyelerini UYAP Bedesten'deki özgün kararlarla eşleştirir ve doğrulanan kararın altına resmî tam metin bağlantısı ekler. Bağlantılar kaynak metinden ayrı metadata'dır; künye, alıntı, `id` ve `es` değişmez.

## Dosyalar

- `eslesmeler/parti-NN.jsonl`: en çok 10.000 kayıtlık partilerin sonucu, kayıt başına bir satır (`id` ile derleme kaydına bağlanır). Alanlar: `id`, `match_status` (`kesin`, `olasi`, `eslesmedi`, `cok_aday`, `hatali_kunye`, `kapsam_disi`), `match_confidence` (alıntının 5'li sözcük dizilerinin tam metinde bulunma oranı), `match_method` (aşağıda), `bedesten_document_id`, `bedesten_url`, `verified_at` (kontrol tarihi; yalnız Bedesten kaynaklı ya da canlı kontrol edilen kayıtlarda dolu), `source_dataset`, `neden`, `bedesten_kontrol` (`tutar`, `tutar_numara_karartilmis`, `elle`). Belge kimliği ve adres yalnız `kesin` satırlarda bulunur. 372 satırda `verified_at` dolu, `bedesten_kontrol` boştur; bunlar PROGRESS.md'deki "kontrol edilen" sayısına girmez.
- `match_method` değerleri ve etkin bağlantı sayıları: `mrfg_id` (268.920; kimlik, veri setinin `document_id` değeridir), `malpraktis_repo_sync` (6.373; aynı sahibin malpraktis emsal deposundan aktarılan eşleşmeler), `bedesten_arama` (519; Bedesten aramasıyla bulunanlar). Her satırın kaynağı `source_dataset` alanındadır.
- `dogrulanmis.jsonl`: elle resmî kaynaktan doğrulanmış kayıtlar (pilot; şu an boş). Parti sonuçlarından önceliklidir. `yeniden_baglanan.jsonl` da şu an boştur.
- `kaldirilan.jsonl`: bağlantısı sonradan geri alınan kayıtlar. Partide `kesin` ya da elle doğrulanmış olsa da bu kayıtlara bağlantı eklenmez; künye ve alıntı değişmez. Alanlar: `id`, `bedesten_document_id` (geri alınan bağlantı; eşleşmedekiyle aynı olmalıdır), `neden`, `ikiz_document_id`, `aciklama`, `kaynak`, `kontrol`. Neden şimdilik yalnız `bedesten_cift_kunye`: Bedesten aynı metni iki ayrı künyeyle yayımlıyor ve metindeki tarih ya da numara künyenin hangisine ait olduğunu şüpheli kılıyor; birden çok aday varken bağlantı vermeme kuralının uzantısıdır.
- `tarih_denetimi.jsonl`: künye tarihi / hüküm tarihi denetimi (`araclar/bedesten_tarih_denetle.py`), bağlantılı ve tarihi uyuşmayan kayıt başına bir satır. Alanlar: `id`, `bedesten_document_id`, `sinif` (`ikiz_dogrulandi`, `supheli`, `yazim_farki`), `mahkeme`, `bedesten_kunye` (veri setindeki E./K.), `kunye_tarihi` (Bedesten künyesindeki karar tarihi), `hukum_tarihi` (metnin hüküm cümlesindeki tarih), ikizde `ikiz_document_id`, `ikiz_kunye`, `ikiz_tarihi`; birden çok aday varsa `ikiz_adaylari`; `kaynak`, `kontrol`. Kuralı aşağıda.
- `cift_kunye_listesi.tsv`: Bedesten'de aynı metinle iki künyede yayımlanan kararların 29.11.2026 tarihli topluluk listesi (67 çift; doğru ve yanlış künye, tarihleriyle). `bedesten_tarih_denetle.py denetle` listedeki yanlış künyelerin hiçbirinin bağlantı taşımadığını sınar.
- `ornekler/parti-NN.md`: her partiden rastgele 20 bağlantının Bedesten'de canlı kontrol sonucu (hukuki kontrol için). 10-18. partiler için örnek dosyası yoktur. Örneklerdeki yol, satır ve kimlikler kontrol tarihindeki hâliyledir; sonraki üretimlerde değişmiş olabilir.
- [PROGRESS.md](PROGRESS.md) ve [ilerleme.json](ilerleme.json) eşleştirme sonuçlarını gösterir. `baglanti_aktif`, Markdown metninde tam metin bağlantısı bulunan kayıt sayısıdır. `baglanti_kaldirilan` geri alınanları sayar. Geriye dönük uyumluluk için `baglanti_mrfg_id` ve mahkeme ya da derleme bazındaki `kesin` değerleri, geri alınanlar dahil bütün kesin eşleşmeleri içerir. `bedesten_kontrol_edilen` canlı kontrol edilen kayıtları sayar. Aynı belgeye bağlanan farklı alıntılar ayrı sayılır.

## Kesin eşleşme (bağlantı eklenir)

Hepsi birlikte aranır: (1) künyede mahkeme türü, daire ve karar yılı/numarası yazılıdır ve yerel aday dizininde tek bir kararla birebir tutar (birden çok aday varsa bağlantı eklenmez); (2) künyede esas numarası ya da tarih yazıyorsa onlar da tutar; (3) alıntının en az %80'i (5'li sözcük dizileri; en az 12 sözcük) tam metinde geçer. Yargıtay aynı gerekçe paragraflarını yüzlerce kararda tekrarladığından alıntı benzerliği tek başına hiçbir zaman yetmez; daire ya da karar numarası olmayan künye bağlantı almaz. Yalnız karar numarası da yetmez. Hiçbir kimlik ya da adres üretilmez.

Aday kimlikler yerel bir veri setinden (Hugging Face `mrfg/turkish-court-decisions`, sabit revizyon) bulunur. Veri setinin `document_id` değeri Bedesten belge kimliğiyle aynıdır (Yargıtay, BAM ve Danıştay örnekleriyle sınandı); bağlantılar bu kimlikle eklenir ve tek tek Bedesten'de kontrol edilmez. Veri setinin metni depoya yazılmaz. Her partide push'tan önce rastgele 20 bağlantı Bedesten `getDocumentContent` ile canlı alınır; mahkeme/daire, karar no, esas, tarih ve alıntı karşılaştırılır. Biri bile tutmazsa parti depoya yazılmaz, push edilmez ve bağlantı ekleme durur. BAM metinlerinde numaralar `...` ile karartılmışsa örnek, alıntı örtüşmesi en az 0,95 ve mahkeme çelişmiyorsa geçer ve işaretlenir. Alıntısız künye (`olasi`, `alinti_yok`), veri setinde bulunmayan karar (`eslesmedi`) ve kapsam dışı kararlar (`kapsam_disi`) bağlantı almaz. Kapsam dışında AYM, TBB Disiplin Kurulu, bilirkişilik bölge kurulları, Uyuşmazlık Mahkemesi, ilk derece mahkemeleri ve yabancı merciler bulunur.

## Metin başlığı kuralı (hukuk prosu, 27.11.2026)

Bağlantı yalnız eşleşen belgenin metin başlığındaki karar numarası künyeyle tutarsa verilir:

* Başlıkta açıkça yazan karar no künyedekinden farklıysa (tüm mahkemeler) kayıt `olasi`, `neden: metin_numarasi_farkli`; bağlantı yok.
* BAM metninin başlığında (incelenen karar bölümünden önce) karar no yoksa ya da karartılmışsa kayıt `olasi`, `neden: metinde_karar_no_yok`; bağlantı yok.
* Çelişkili kayıt için doğru karar veri setinde başka bir kimlikte bulunur, o belgenin başlığındaki daire ve karar no künyeyle birebir tutar, künyedeki esas/tarih metinde geçer, alıntı örtüşür ve bu koşulları sağlayan TEK belge varsa o kimliğe bağlanır (`yeniden_baglanan.jsonl`, `match_method: mrfg_id`, `verified_at: null`).
* Sınamalar: `python3 test_bedesten.py`.

## Künye tarihi / hüküm tarihi kuralı (çift künye taraması, 13.12.2026)

Bedesten bazen aynı metni iki künyeyle yayımlar; yanlış künyede başka bir dosyanın kararı durur. Metnin hüküm cümlesindeki tarih ("… 26.02.2025 tarihinde oy birliğiyle karar verildi.", "karar verildi. 09/10/2025") yalnız doğru künyenin karar tarihine uyar. Topluluk listesinde veri setinde iki belgesi de bulunan 45 çiftin 44'ünde yanlış künyeli belgenin tarihi hüküm tarihiyle uyuşmadı, doğru künyelininki uyuştu (kaçan, hüküm cümlesi farklı kalıpta olan bir ilk derece kararıydı; kalıp eklendi).

Bağlantılı her belge için Bedesten künyesindeki karar tarihi (veri setinin `karar_tarihi`) hüküm tarihiyle karşılaştırılır. Hüküm tarihi: karşı oy / muhalefet şerhi başlığından önceki SON hüküm cümlesi; "… TARİH tarihinde … karar verildi" biçiminde "karar verildi"ye en yakın tarih, yoksa "karar verildi. TARİH"; sonraki kâtip damgası ve "karar verildiği / verilmiştir" gibi olay anlatımları sayılmaz. Uyuşmazsa ve metnin kendisi künye tarihini "KARAR TARİHİ" / "İSTİNAF KARAR TARİHİ" etiketiyle vermiyorsa (BAM'de sondaki tarih çoğu zaman yazım/imza tarihidir), fark bir yıldan uzak değilse (uzak farklar çift künye değil, başlıksız şerhten ya da alıntıdan çıkarılmış tarihtir):

* **`ikiz_dogrulandi`**: veri setinde gövdesi aynı (başlıktaki sayılar dışında), aynı daireden, başka karar numaralı ve künye tarihi hüküm tarihine eşit TEK bir belge vardır. İki belge Bedesten'de canlı alınır; gövdeler aynı, başlıklar künyelerle tutarlı ve hüküm tarihi ikizinkine eşitse bağlantı `kaldirilan.jsonl`'ye (`bedesten_cift_kunye`) eklenir. Künye derleyenindir, değiştirilmez.
* **`supheli`**: uygun ikiz yok (ya da birden çok aday var) ve fark yazım hatası görünümünde değil. Bağlantı kalır; md'de bağlantı satırının sonuna `⚠ Bedesten künyesindeki karar tarihi (…) metindeki hüküm tarihiyle (…) uyuşmuyor; metin bu künyeye ait olmayabilir.` eklenir. İkizin veri setinden sonra yayımlanmış olması mümkündür; doğrulanmamış şüphedir.
* **`yazim_farki`**: yalnız yıl (±1), yalnız ay farklı ya da gün ile ay yer değiştirmiş: büyük olasılıkla yazım hatası; kayda geçer, işaretlenmez.

Teyit bekleyen (`canli` çalışmamış ya da teyit edilememiş) `ikiz_dogrulandi` kayıtları da `supheli` gibi uyarı alır.

Hüküm tarihi bulunamayan, künye tarihi olmayan ve veri setinde bulunmayan belgeler denetlenmez; etiketli ve uzak tarihli farklar yalnız sayılır. Çalıştırma: `python3 araclar/bedesten_tarih_denetle.py tara --veri <veri seti kökü> --db <depo dışı>/tarih.duckdb`, ardından `canli --durum <depo dışı>`, `python3 araclar/bedesten_bagla.py` ve `denetle`.

## Bağlantı biçimi

`https://mevzuat.adalet.gov.tr/ictihat/{documentId}` UYAP Mevzuat ve İçtihat Programı'nın karar görüntüleme sayfasıdır; sayfa, aynı kimlikle Bedesten `emsal-karar/getDocumentContent` çağırır. Markdown'da künyenin altına `[UYAP – Kararın tam metni](...)` satırı eklenir. Bu satırlar yüzünden `satir` değerleri (sürüme özgüdür) ve parça dosyası boyutları yeniden hesaplanır; parça sınırları değişmez. `yapi.py` bağlantıları bu dizinden okur, yeniden üretimde korur; `--dogrula` gidiş-dönüş karşılaştırmasında bağlantı satırlarını yok sayar, boyut sınırını bağlantısız ölçer.

## Çalıştırma

```sh
python -m pip install duckdb
python araclar/bedesten_eslestir.py indeks --veri <veri seti kökü> --db <depo dışı>/indeks.duckdb
python araclar/bedesten_eslestir.py aday   --veri <veri seti kökü> --db <depo dışı>/indeks.duckdb
python araclar/bedesten_eslestir.py calistir --db <...>/indeks.duckdb --durum <depo dışı durum dizini> \
    --aralik 16 --gunluk-tavan 1000 --push-beklet 1
python araclar/bedesten_bagla.py --denetle
```

Canlı istekler (yalnız örnek kapısı) tek iş parçacıklıdır: en az 16 saniye arayla, 429/5xx'te üstel geri çekilme ve kalıcı yavaşlama, günlük tavan. Her istek durum dizinindeki günlüğe yazılır; Yargıtay karar arama portalı kullanılmaz. Çalıştırma kesilirse son checkpoint'ten sürer.

`calistir` yalnız eşleştirmeyi baştan yapmak içindir. `--push-yok` ya da `--push-beklet` verilmezse her partiyi commit edip `main` dalına gönderir; önce `--push-yok` ile deneyin.
