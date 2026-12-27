# Karar Derlemeleri: kayıt veri kümesi

**English abstract.** 330,789 records from 218 Turkish case-law compilations prepared and shared by attorney Hakan Dimdik (x.com/hakandimdik): one JSON object per cited decision (court heading as written, parsed court / chamber / decision number where present, topic path, and the excerpt chosen by the compiler). The texts are selected excerpts, not full decisions; most headings carry no docket number or date. Publication in this repository is with the compiler's permission. Rights in the compilations belong to the compiler; attribution is required. Verify every decision in the official sources before relying on it.

## Toplamlar

Sürüm `2026.12.27`, şema `1`. 218 derleme · 330.789 kayıt (330.531 karar künyesi, 258 konu notu) · metinli 329.516 · farklı metin 257.674 · metinsiz künye 1.273. Sıkıştırılmış toplam 206,3 MB. Dosya başına sayılar ve SHA-256 özetleri `manifest.json` içindedir; `ornek.jsonl` biçimi görmek için küçük bir örnektir.

## Yükleme

Taban adres: `https://raw.githubusercontent.com/hasanimer/karar-derlemeleri/main/veri/`. `main` dalı güncellendikçe içerik değişir; sonucu yinelenebilir kılmak için adresteki `main` yerine bir [sürüm etiketi](https://github.com/hasanimer/karar-derlemeleri/tags) ya da commit kimliği yazın.

```bash
pip install pandas "datasets>=4" aiohttp requests duckdb   # yalnız kullanacağınız örneğin paketleri yeter
```

```python
import pandas as pd
taban = "https://raw.githubusercontent.com/hasanimer/karar-derlemeleri/main/veri/"
# dtype verilmezse bir dosyada hep null olan metin sütunu ve null içeren yil sütunu float64 olur
tur = {"surum": "string", "kunye": "string", "mahkeme": "string", "daire": "string", "esas": "string", "karar": "string", "basvuru": "string", "tarih": "string", "yil": "Int64", "not": "string", "anahtar": "string"}
df = pd.read_json(taban + "kararlar/eser.jsonl.gz", lines=True, compression="gzip", dtype=tur)
```

```python
import json, urllib.request
from datasets import Features, List, Value, load_dataset   # datasets >= 4; eskisinde List yerine Sequence
taban = "https://raw.githubusercontent.com/hasanimer/karar-derlemeleri/main/veri/"
m = json.load(urllib.request.urlopen(taban + "manifest.json"))
# Şema açık verilmelidir: ilk satırlarda null olan sütunun türü kendiliğinden çıkarılamaz.
S, I, B, L = Value("string"), Value("int64"), Value("bool"), List(Value("string"))
features = Features({
    "id": S, "kod": S, "derleme": S, "surum": S, "alan": S, "bolum": S, "konu": L, "konu_yolu": S,
    "sira": I, "tur": S, "kunye": S, "mahkeme": S, "daire": S, "esas": S, "karar": S,
    "kararlar": L, "basvuru": S, "tarih": S, "yil": I, "not": S, "anahtar": S, "bayrak": L,
    "metin": S, "metin_var": B, "kisaltma_var": B, "es": S, "tekrar_sira": I, "tekrar_sayisi": I,
    "tekrar_konular": L, "dosya": S, "satir": I, "atif": S, "paylasim": S,
})
ds = load_dataset("json", data_files=[taban + x["dosya"] for x in m["derlemeler"]], features=features,
                  split="train")
```

```sql
-- duckdb
INSTALL httpfs; LOAD httpfs;
SELECT kunye, konu_yolu FROM read_json_auto('https://raw.githubusercontent.com/hasanimer/karar-derlemeleri/main/veri/kararlar/eser.jsonl.gz') WHERE yil >= 2024 LIMIT 10;
```

## Alanlar

Her satır bir JSON nesnesidir; anahtarlar bu sıradadır. Bir anahtarın adı ya da türü değişirse `sema` artar.

| Alan | Tür | Açıklama |
|---|---|---|
| `id` | str | `<kod>:<16 hex>`; kod + künye + metnin özeti. Künye ve metin değişmedikçe sürümler arasında sabittir. Aynı (künye, metin) çifti yinelenirse `-2`, `-3` eklenir. |
| `kod` | str | Derlemenin kısa kodu (`itiraz`, `kira-v8-c1`). |
| `derleme` | str | Derlemenin tam adı. |
| `surum` | str\|null | Derleyenin sürüm adı (`V7`, `Cilt 2`) ya da null. |
| `alan` | str | Hukuk alanı (README'deki gruplardan biri). |
| `bolum` | str | Konu ağacındaki yer (`01-03`). Sürüme özgüdür. |
| `konu` | [str] | Kökten yaprağa konu başlıkları, derleyenin yazdığı gibi. |
| `konu_yolu` | str | `konu` alanının ` > ` ile birleştirilmişi. |
| `sira` | int | Derleme içinde 1'den başlayan karar sırası (belge sırası). `konu-notu` kaydı karar değildir, sırası 0'dır. Sürüme özgüdür. |
| `tur` | str | `yargitay`, `bam`, `danistay`, `aym`, `uyusmazlik`, `ilk-derece`, `kurul`, `yabanci`, `konu-notu`. |
| `kunye` | str\|null | Başlık, kaynakta yazdığı gibi. Hiç değiştirilmez. Konu notunda null. |
| `mahkeme` | str\|null | `Yargıtay`, `<Şehir> BAM`, `Danıştay`, `AYM`, `Uyuşmazlık Mahkemesi`, ilk derece mahkemesinin adı; yabancı kararlarda parantez dışındaki ilk virgüle kadarki metin. |
| `daire` | str\|null | `3. HD`, `HGK`, `İBK`, `13. D.`, `İDDK`, `Birinci Bölüm` vb.; künyede yoksa null. |
| `esas` | str\|null | Künyede yazıyorsa esas numarası. |
| `karar` | str\|null | İlk karar numarası. Yılı yazılmamışsa `?/N`. |
| `kararlar` | [str] | Künyedeki bütün karar numaraları. |
| `basvuru` | str\|null | AYM bireysel başvuru numarası. |
| `tarih` | str\|null | Künyede yazıyorsa karar tarihi (ISO). |
| `yil` | int\|null | Tarihin, yoksa karar, başvuru ya da esas numarasının yılı. Yaklaşıktır. 1900'den küçük ya da sürüm yılından büyük çıkarsa (yazım hatası) null olur ve `yil_supheli` bayrağı konur. |
| `not` | str\|null | Künyenin sonundaki parantez içi derleyen notu. |
| `anahtar` | str\|null | ASCII arama anahtarı: `<tur>\|<birim>\|<no>`, ör. `yargitay\|3hd\|k2018/6854`. |
| `bayrak` | [str] | Ayrıştırma uyarıları: `cok_karar`, `k_eki_yok`, `yil_yok`, `karar_no_yok`, `dipnot`, `yazim`, `mahkeme_cikarim`, `yil_supheli`, `kurum_belirsiz`. |
| `metin` | str | Alıntı. Paragraflar `\n\n` ile ayrılır; Markdown işaretleri (`**kalın**`) korunur; `### …` ile başlayan paragraf yabancı mahkeme ve hakem kararlarındaki özgün metin/çeviri ara başlığıdır. Metinsiz künyede boş dizgi. |
| `metin_var` | bool | Metin boş değilse true. |
| `kisaltma_var` | bool | Yalnız `…` olan bir paragraf (atlanmış metin) varsa true. |
| `es` | str | Metnin özeti (boşlukları sadeleştirilmiş metnin SHA-1'inin ilk 16 hanesi); metinsizde boş. |
| `tekrar_sira` | int | Aynı `es` değerini taşıyan kayıtlar içinde 0'dan başlayan sıra (derleme sırası, sonra karar sırası; eski sürümler sonda). |
| `tekrar_sayisi` | int | Aynı metni taşıyan kayıt sayısı; metinsizde 0. |
| `tekrar_konular` | [str] | Aynı metnin geçtiği `<kod>/<bolum>` değerleri. |
| `dosya` | str | Depodaki parça dosyasının yolu. Sürüme özgüdür. |
| `satir` | int | O dosyada `## künye` satırının numarası. Sürüme özgüdür. |
| `atif` | str | Önerilen atıf metni. |
| `paylasim` | str | Derlemenin paylaşıldığı gönderi. |

## Önerilen süzgeç

`tur != 'konu-notu' and metin_var and tekrar_sira == 0` → 257.431 satır: her farklı alıntı bir kez. Aynı metin başka künyelerin ya da konuların altında da geçiyorsa `tekrar_sayisi` ve `tekrar_konular` bunu gösterir; hiçbir kayıt silinmemiştir.

Eski sürümler: `kira` (güncel hâli: `kira-v8-c1` … `kira-v8-c16`, 16 cilt), `arsa-payi-ilk` (güncel hâli: `arsa-payi`), `fidic` (güncel hâli: `fidic-c1` … `fidic-c3`, 3 cilt), `cisg` (güncel hâli: `cisg-c1` … `cisg-c3`, 3 cilt). Bunlardaki kararların neredeyse tamamı güncel derlemelerde de vardır, ancak alıntılar aynı olmayabilir (özellikle `cisg`); çıkarırsanız yalnız eski sürümde bulunan bazı alıntılar da düşer. Dışarıda bırakmak için önce bu kodları çıkarın, sonra her `es` değerinin ilk kaydını alın. Durum bilgisi `derlemeler.tsv` dosyasının `durum` ve `yerine` sütunlarındadır.

```python
eski = {"kira", "arsa-payi-ilk", "fidic", "cisg"}
df = df[(df.tur != "konu-notu") & df.metin_var & ~df.kod.isin(eski)].drop_duplicates("es")
```

## Gömme (embedding) önerisi

- Gömülecek metin: `derleme + ' — ' + konu_yolu + '\n' + kunye + '\n' + metin`.
- Kayıtlar doğal parçalardır: metin ortancası 1,8 KB, %99'u 7,2 KB'ın altındadır, en büyüğü 62,5 KB'tır.
- 512 belirteçlik modellerde `\n\n` üzerinden bölün ve bağlam satırını (derleme, konu yolu, künye) her parçada yineleyin.
- Yalnız `…` olan paragrafları atmayın; derleyenin metin atladığını gösterir.

## Bilinen sınırlar

- Metinler seçme alıntıdır; kararın sonucu (onama, bozma) çoğu zaman alıntıdan anlaşılmaz.
- Esas numarası yazan künye oranı %5,5, tarih yazan künye oranı %5,1; çoğunda ikisi de yoktur. `yil` çoğunlukla karar numarasından türetilir, yaklaşıktır.
- `mahkeme`, `daire`, `karar` gibi alanlar künyeden düzenli ifadeyle çıkarılmıştır; eksik olan tahmin edilmez, şüpheli durumlar `bayrak` alanındadır. Asıl olan `kunye` alanıdır.
- 1.273 künyenin altında metin yoktur (`metin_var` false); kaynak o künyenin altına metin koymamıştır. En çok *Dava Şartı Arabuluculuk Cilt 2* derlemesindedir (1.105 künye); orada bunların 992 tanesi, art arda gelen 2 ile 46 künyelik 157 dizi hâlindedir (seri kararlar), yalnız 113 tanesi tek başınadır. Dizideki kararların hangi komşu alıntıyı paylaştığını kaynak söylemez; bu yüzden hiçbir metin kopyalanmamış, hiçbir grup çıkarılmamıştır. Önceki ya da sonraki kaydın metnini onlara mal etmeyin.
- `konu-notu` türündeki kayıt karar değildir: bir konu başlığı ile ilk künye arasındaki metindir, `sira` değeri 0'dır, `kunye` null'dır. Bu sürümde 258 tane vardır.
- Sıra: bir derlemenin belge sırası `sira` alanıdır (JSONL satırları da bu sıradadır). Dosya yolundan sıralarken bir başlığın kendi dosyaları alt dizinlerinden önce gelir; düz alfabetik yol sıralaması bu sırayı vermez.
- Metin Unicode NFC biçimine getirilmiştir (dönüştürücü çıktısındaki birkaç ayrık harf+işaret çifti birleşik harfe çevrilir); bunun dışında künye ve metin kaynaktaki gibidir. İstisna: dönüştürücünün düz satır olarak çıkardığı 4 başlık satırı elle düzeltilmiştir (`- Yargıtay 8. HD 2017/15084 K.:` → `#### Yargıtay 8. HD 2017/15084 K.`; `A. ARABULUCULUK ŞARTI SAĞLANMIŞ OLMAZ` → `### A. ARABULUCULUK ŞARTI SAĞLANMIŞ OLMAZ`; `B. ARABULUCULUK ŞARTI SAĞLANMIŞ OLUR` → `### B. ARABULUCULUK ŞARTI SAĞLANMIŞ OLUR`). Sonunda dipnot numarası olduğu için başlık sayılmayan 256 künye de (`kentsel-donusum-c1`, `kentsel-donusum-c2`, `kentsel-donusum-c3`, `kentsel-donusum-c4`, `kentsel-donusum-c5`, `kentsel-donusum-c6`, `kentsel-donusum-c7`) `ek/<ad>.satirlar.tsv` ile karar başlığına çevrildi; dipnot numarası künyeden çıkarıldı, dipnotun metni gövdede durur.
- Kayıtların yaklaşık %22'si daha önce geçen bir alıntının yinelenmesidir; alıntısını en az bir başka kayıtla paylaşan kayıtların oranı %37. Künye sayısı bağımsız karar sayısı değildir.
- Paragraf sınırları PDF dönüştürmesinden gelir, sezgiseldir. PDF sayfa numarası tutulmaz.
- `ESKİ SÜRÜM` durumundaki derlemelerin kararları güncel hâllerinde yinelenir (yukarıdaki süzgece bakın).

## Hukuki doğruluk (sistem istemine yapıştırmak için)

- Metinler derleyenin seçtiği ALINTILARDIR, kararın tamamı değildir. Tek başına `…` satırı atlanmış metni, metin içindeki `...` gizlenmiş adı gösterir. Kişisel veriler ayrıca (KVKK) `...` ile maskelendi; `id` ve `es` maskesiz metinden hesaplanır.
- Çoğu künyede esas ve tarih yoktur (yalnız %5,5'inde E. vardır). Olmayan esas numarasını, tarihi, daireyi eklemeyin, künyeyi düzeltmeyin; bu depoda bulamadığınız bir kararı bu depoya dayandırmayın.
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

Bu derlemelerden yararlanırken kaynak olarak Av. Hakan Dimdik'i gösterin. Bu depoda yayımlanmak üzere derlemelerin Markdown ve yapılandırılmış veri biçimlerine dönüştürülmesi ve paylaşılması için Av. Hakan Dimdik'ten izin alınmıştır. Derlemeler üzerindeki haklar derleyene aittir; bu depo içerik üzerinde hak iddia etmez. Derleyenin talebi hâlinde içerik kaldırılır. Önerilen atıf biçimi her kaydın `atif` alanındadır: *Av. Hakan Dimdik, "<derlemenin adı>", X (@hakandimdik), 2026.*

## Sürüm ve etiket

Sürüm `manifest.json` içindeki `surum` değeridir; yayımlanan sürümler `vYYYY.AA.GG` biçiminde [etiketlenir](https://github.com/hasanimer/karar-derlemeleri/tags), her sürümün etiketi olmayabilir. `id`, aynı kod altında künye ve metin değişmedikçe aynı kalır; yeni bir kodla yayımlanan sürümün (ör. `kira` → `kira-v8-c1`) kayıtları yeni `id` alır. `sira`, `bolum`, `dosya` ve `satir` sürüme özgüdür; kalıcı kimlik olarak kullanmayın.
