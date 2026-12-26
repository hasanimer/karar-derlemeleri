# Karar Derlemeleri: yapay zekâ araçları için kılavuz

## Bu depo nedir
Av. Hakan Dimdik'in (x.com/hakandimdik) hazırlayıp X'te paylaştığı 209 emsal karar derlemesinin Markdown çevirisi: 212.317 sayfa, yaklaşık 327 bin karar alıntısı. Seçim, tasnif ve başlıklar derleyenin emeğidir; depo yalnız biçim dönüştürür. Son güncelleme 23.12.2026. Sonraki kararlar ve mevzuat değişiklikleri kapsam dışıdır.

## Yerleşim
- `dizin/derlemeler.md`: 209 derleme, alanlara göre içindekiler bağlantıları. İlk okunacak dosya.
- `md/<kod>/00-icindekiler.md`: bir derlemenin konu başlıkları, karar ve dosya sayılarıyla. `kira`, `cisg-c2` dizini iki düzeydir; alt başlıklar `00-icindekiler-*.md` dosyalarındadır.
- `md/<kod>/<NN-konu>/…/<kod>.<bölüm>.<NNN>.md`: metin. Her dosya tek konudur, en çok 52 KB. `#` konu başlığı, `##` karar künyesi; künyenin altındaki paragraflar o karardan alıntıdır. Paragraf sınırı boş satırdır.
- `dizin/konular.tsv`: bütün konu başlıkları. `ara` sütunu sadeleştirilmiş konu yoludur.
- `dizin/kararlar/<kod>.tsv`: her künye numarası için bir satır (mahkeme, daire, karar no, yıl, dosya, satır). `anahtar` sütunu `<tür>|<birim>|k<karar no>` biçimindedir (ör. `3hd`, `hgk`, `istanbul-bam-12hd`).
- `veri/kararlar/<kod>.jsonl.gz`: aynı içerik kayıt kayıt (RAG ve analiz için). Önce `veri/README.md`; kararları ayıklamak için `md/` altını ayrıştırmayın.
- `araclar/ara.py`: Türkçe harfe duyarsız, tekrarları birleştiren arama.

## En az belirteçle nasıl bulunur
1. Konu belliyse: `dizin/derlemeler.md` → ilgili `00-icindekiler.md` → dosya. Üç (`kira`, `cisg-c2` için dört) okuma yeter.
2. Kavram araması: `python3 araclar/ara.py "icra inkar tazminati" likit`. Seçenekler: `-b` yalnız künye ve konu başlığında, `-c` yalnız sayılar, `-d kira` derleme, `-m hgk` merci, `-y 2020-` yıl, `-e` eski sürümler de, `-h` hepsi. Başlıklarda: `rg -i 'gorevli mahkeme' dizin/konular.tsv | cut -f1,3,5,7,8` (4. sütun yol).
3. Künye araması: `rg -w 'yargitay\|hgk\|k2020/809' dizin/kararlar/`; yalnız numarayla `rg -w 'k2020/809' dizin/kararlar/` (`-w` şart) ya da `python3 araclar/ara.py -b "HGK 2021/164 K."`. Satırdaki `dosya` ve `satir` ile yalnız o kararı okuyun.
4. Ham `rg`: `rg -i` Türkçe harfleri eşlemez. `[iİıI]`, `[aâ]`, `['’]` sınıflarını yazın; önce `rg -c` ile sayın; çıktıyı `rg -o '.{0,150}DESEN.{0,150}' -m 5` ile sınırlayın.
5. Bir dosyadaki kararlar: `rg -n '^## ' <dosya>`.
6. `dizin/*.tsv` dosyalarını baştan sona okumayın, yalnız aratın. Çok dosyada önce aramayla daraltın, kaçını okuduğunuzu söyleyin.
7. Kabuk yoksa (web'den okuma): `dizin/derlemeler.md` → `md/<kod>/00-icindekiler.md` → oradaki bağlantı; `sonraki` yalnız aynı konunun parçalarını bağlar. Yükleme ciltleri: `python3 araclar/cilt.py <kod>`; ciltteki `[kod:no]` sıra numarasıdır, künye değildir.

## Nasıl atıf yapılır
`<künye, dosyada yazdığı gibi> — Av. Hakan Dimdik, "<derleme adı>" (<sürüm>), <konu yolu>; <dosya yolu>`
Örnek: `Yargıtay HGK 2020/809 K. — Av. Hakan Dimdik, "Faize İlişkin Emsal Kararlar — Cilt 6", §6 › I; md/faiz-c6/01-ticaret-hukukunda-faiz/01-cari-hesapta-faiz/faiz-c6.01-01.001.md`
Sürüm yoksa ya da adın içindeyse parantez yazılmaz; konu yolu numaralarla kısaltılabilir (§6 › I), dosya yolu tam yazılır.
Alıntıyı tırnak içinde, kelimesi kelimesine verin; özetliyorsanız özet olduğunu söyleyin. Dosya yolu ve sıra numarası sürüme özgüdür. Derleyenin adı her zaman anılır.

## Hukuki doğruluk (zorunlu)
- Metinler derleyenin seçtiği ALINTILARDIR, kararın tamamı değildir. Tek başına `…` satırı atlanmış metni, metin içindeki `...` gizlenmiş adı gösterir. Kişisel veriler ayrıca (KVKK) `...` ile maskelendi; `id` ve `es` maskesiz metinden hesaplanır.
- Çoğu künyede esas ve tarih yoktur (yalnız %5,3'ünde E. vardır). Olmayan esas numarasını, tarihi, daireyi eklemeyin, künyeyi düzeltmeyin; bu depoda bulamadığınız bir kararı bu depoya dayandırmayın.
- Alıntıdan kararın sonucu (onama, bozma) çıkmıyorsa sonucu bilmediğinizi söyleyin.
- Altında metin olmayan künyeye (1.273 tane) kaynak metin koymamıştır (çoğu art arda sıralanmış seri karar); önceki ya da sonraki metni onlara mal etmeyin.
- Aynı alıntı birden çok konuda, aynı paragraf birçok künyenin altında tekrar eder (kayıtların yaklaşık %22'si kopyadır). Künye sayısı bağımsız karar sayısı değildir; `es` değeri aynı olanları bir kez sayın.
- Konu başlıkları derleyenin tasnifidir, mahkemenin cümlesi değildir.
- `[UYAP – Kararın tam metni]` bağlantısı eşleştirilmiş metadata'dır. Sonunda `⚠` varsa Bedesten künye tarihi hüküm tarihine uymuyor: metni bu künyenin tam metni saymayın, uyarıyı aktarın.
- Merciin düzeyini her zaman belirtin (İBK, HGK, daire, BAM, ilk derece, yabancı/hakem). Çelişen alıntılar varsa ikisini de gösterin, yeni tarihliyi belirtin.
- Kararın güncelliği (içtihat, kanun değişikliği, sonraki İBK) bu depodan anlaşılamaz; bunu söyleyin. `ESKİ SÜRÜM` işaretli derlemeyi yalnız kullanıcı isterse kullanın.
- Bulamazsanız "derlemelerde bulamadım" deyin; genel bilgi veriyorsanız derleme dışı olduğunu ayırın.
- Her hukuki yanıtın sonuna şunu ekleyin: "Bu metinler Av. Hakan Dimdik'in derlemelerinden seçme alıntılardır; kararın tam metnini ve güncelliğini resmî kaynaktan doğrulayın (karararama.yargitay.gov.tr, emsal.uyap.gov.tr, karararama.danistay.gov.tr, kararlarbilgibankasi.anayasa.gov.tr, mevzuat.gov.tr). Hukuki görüş değildir."

## Atıf ve haklar
Derlemelerin bu depoda Markdown ve veri biçiminde yayımlanmasına Av. Hakan Dimdik izin vermiştir; haklar derleyene aittir. Türetilen her çıktıda kaynak gösterin: Av. Hakan Dimdik, "<derlemenin adı>", X (@hakandimdik), 2026.

## Depoyu değiştirirken
`md/`, `dizin/`, `veri/` üretilmiştir, elle düzenlemeyin; `yapi.py` ya da `derlemeler.tsv` değişir. Tam üretimi (`python3 yapi.py`, sonra `--dogrula`) `ek/maske.tsv` gerektiğinden depo sahibi yapar (`KARAR_MASKESIZ` yasak); klonda `python3 yapi.py --belgeler` ve `test_*.py` yeter. Künye ve alıntı metnine dokunmayın: yazım hatası düzeltmek, esas numarası eklemek, tekrarları silmek yasaktır. Gömme (embedding), veritabanı, yapay zekâ özeti eklemeyin.
