# Karar Derlemeleri (Markdown)

**Derleyen: Av. Hakan Dimdik** ([@hakandimdik](https://x.com/hakandimdik))

Bu depodaki emsal karar derlemelerinin tamamını Av. Hakan Dimdik hazırlamış ve X hesabında herkesin yararlanması için paylaşmıştır. Kararların seçimi, konulara göre tasnifi ve başlıklandırılması onun emeğidir. Bu depo yalnızca biçim dönüştürür: PDF'leri, başlık hiyerarşisini koruyarak Markdown'a çevirir; arama, not alma (Obsidian) ve yapay zekâ araçlarına yükleme kolaylaşsın diye.

**218 derleme · 214.938 sayfa · yaklaşık 331 bin karar künyesi.** Son güncelleme 27.12.2026.

**Yapay zekâ araçları:** önce [AGENTS.md](AGENTS.md) dosyasını okuyun; konu dizini: [dizin/derlemeler.md](dizin/derlemeler.md).

## Nasıl kullanılır

| Ne | Nerede | Kime |
|---|---|---|
| Okuma ve arama | `md/<kod>/`: konu başlığına göre klasörler, en çok 52 KB'lık dosyalar; her derlemenin dizini `00-icindekiler.md`, hepsinin dizini [dizin/derlemeler.md](dizin/derlemeler.md) | GitHub'da ya da klonda okuyanlar, Obsidian, kod yardımcıları |
| Yükleme dosyaları | `python3 araclar/cilt.py <kod>` ile `yukle/<kod>/` altında üretilen, en çok 3 MB'lık ciltler; yanında konu dizini ve [TALIMAT.txt](TALIMAT.txt) | NotebookLM, ChatGPT, Claude Projects gibi dosya yüklenen ürünler |
| Veri | `veri/kararlar/<kod>.jsonl.gz`: karar başına bir kayıt; [veri/README.md](veri/README.md) | Geliştiriciler (RAG, analiz) |

Dosya yüklenen ürünlerde (NotebookLM, ChatGPT, Claude Projects) üç adım:

1. Depoyu indirin (aşağıda), `python3 araclar/cilt.py eser` çalıştırın (kod, aşağıdaki tabloların "dizin" sütunundadır; çok ciltli derlemede `kira-v8` bütün ciltleri seçer). Ciltler `yukle/eser/` altına yazılır; depoda tutulmaz. `--zip` eklerseniz 2. ve 3. adımın dosyaları da tek pakette toplanır (`yukle/eser-yukle.zip`).
2. Ciltleri ve yanlarındaki `<kod>.konular.tsv` dosyasını ürüne kaynak olarak yükleyin. Ürünlerin dosya boyutu ve sayısı sınırları değişir; yüklemeden önce ürünün güncel sınırına bakın, cilt sığmıyorsa `md/<kod>/` altındaki küçük dosyaları kullanın.
3. `TALIMAT.txt` içeriğini ürünün talimat kutusuna (Claude Projects'te proje talimatı, ChatGPT'de özel GPT ya da proje talimatı) yapıştırın; talimat kutusu yoksa (NotebookLM) dosyayı kaynak olarak ekleyin ve ilk iletide ona uyulmasını isteyin.

**İndirme.** Deponun tamamı açılınca yaklaşık 1,2 GB'tır (git geçmişiyle daha fazla). Yalnız istediğiniz derlemeyi almak için:

```bash
git clone --filter=blob:none --sparse --depth 1 https://github.com/hasanimer/karar-derlemeleri
cd karar-derlemeleri
git sparse-checkout set araclar dizin md/kira-v8-c8
```

Sonradan derleme eklemek için: `git sparse-checkout add md/<kod>`. `ara.py` yalnız indirilmiş `md/<kod>` klasörlerinde arar. ZIP indirirseniz Windows'ta kısa bir klasöre açın (ör. `C:\kd`); uzun yollar açılamayabilir. Windows'ta `python3` yerine `py` yazılır.

**Arama.** Klonda `python3 araclar/ara.py "icra inkar tazminati"` Türkçe harfe duyarsız arar, tekrar eden alıntıları birleştirir ve eski sürümleri ayırır; künye de yazılabilir (`python3 araclar/ara.py "3. HD 2018/6854 K."`). İndirmeden aramak için GitHub'a giriş yapıp [depoda kod araması](https://github.com/search?q=repo%3Ahasanimer%2Fkarar-derlemeleri+path%3Amd+%22tahliye+taahh%C3%BCd%C3%BC%22&type=code) kullanın; bu arama metni yazıldığı gibi arar.

**Claude'da kullanım.** Hazır beceri (skill) ve kurulumu: [claude/README.md](claude/README.md).

Dosyalarda `#` konu başlığı, `##` karar künyesidir (ör. `Yargıtay HGK 2021/164 K.`); künyenin altındaki paragraflar o karardan alıntıdır.

**Tam metne erişim** için künyenin altındaki “UYAP – Kararın tam metni” bağlantısını açın. ⚠ işareti, Bedesten künyesindeki tarih ile metindeki hüküm tarihinin uyuşmadığını gösterir. Bu durumda metin başka bir karara ait olabilir. [Ciltlere göre bağlantı sayıları](veri/bedesten/PROGRESS.md) ve [eşleştirme kuralları](veri/bedesten/README.md) ayrı dosyalarda yer alır.

## Borçlar ve sözleşmeler

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Borçlar Genel Hukukuna İlişkin Emsal Kararlar | 1.112 | 3.752 | 3,9 | [borclar-genel](md/borclar-genel/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Tds94HCnpZfAApwepPXlVd-jhQcg61t6/view) | [gönderi](https://x.com/hakandimdik/status/2124090681207472476) |
| Özel Hukukun Temel İlkelerine İlişkin Emsal Kararlar | 154 | 469 | 0,5 | [temel-ilkeler](md/temel-ilkeler/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1JfqwStlCxN7KCkayO96pGLF6THx_1aro/view) | [gönderi](https://x.com/hakandimdik/status/2121554873317814690) |
| Kira Hukuku Emsal Kararlar (V7) — ESKİ SÜRÜM (güncel hâli: `kira-v8-c1` … `kira-v8-c16`, 16 cilt) | 5.668 | 14.949 | 21,7 | [kira](md/kira/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1m2-_-6lDyG_3P3_cWJjBt7lU6FdOVm9W/view) | [gönderi](https://x.com/hakandimdik/status/2124454352404320562) |
| Kira Tespit Davasında Karşı Vekâlet Ücretine İlişkin Emsal Kararlar (V2) | 324 | 456 | 1,1 | [kira-tespit-vekalet](md/kira-tespit-vekalet/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1sFaDRWqPDYW5khZomVemFFdS6B76U-fy/view) | [gönderi](https://x.com/hakandimdik/status/2130741989939319276) |
| Adi Ortaklığa İlişkin Emsal Kararlar | 1.490 | 2.421 | 6,0 | [adi-ortaklik](md/adi-ortaklik/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1mxjfvWUORiih8Fi47levqi6phEZ4drVa/view) | [gönderi](https://x.com/hakandimdik/status/2125321992522150357) |
| Arsa Payı Karşılığı İnşaat Sözleşmesi ve Kentsel Dönüşüme İlişkin Emsal Kararlar | 6.051 | 7.955 | 22,0 | [arsa-payi](md/arsa-payi/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1LDO38F_FatbwhaymCt75ai9Oz0D_evMe/view) | [gönderi](https://x.com/hakandimdik/status/2125661687864774675) |
| Arsa Payı Karşılığı İnşaat Sözleşmesine İlişkin Emsal Kararlar — ESKİ SÜRÜM (güncel hâli: `arsa-payi`) | 29 | 72 | 0,1 | [arsa-payi-ilk](md/arsa-payi-ilk/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Ct0Zefa-jizzCc-QLa21l5aoyipKtjKG/view) | [gönderi](https://x.com/hakandimdik/status/2120883737848320342) |
| Yükleniciden Bağımsız Bölüm Satın Alanlara İlişkin Emsal Kararlar | 75 | 191 | 0,2 | [yukleniciden-satin-alan](md/yukleniciden-satin-alan/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1P06qvp9O6bmQShcZKs7KftUBJ9oizTYu/view) | [gönderi](https://x.com/hakandimdik/status/2123838189089763573) |
| FIDIC Sözleşmelerine İlişkin Emsal Kararlar — ESKİ SÜRÜM (güncel hâli: `fidic-c1` … `fidic-c3`, 3 cilt) | 97 | 103 | 0,3 | [fidic](md/fidic/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/18QEEL-K2Je-kVvYl0EcKTBAzQxHJxer-/view) | [gönderi](https://x.com/hakandimdik/status/2122564591293022527) |
| CISG'e (Milletlerarası Mal Satımı) İlişkin Emsal Kararlar (V1) — ESKİ SÜRÜM (güncel hâli: `cisg-c1` … `cisg-c3`, 3 cilt) | 14 | 22 | <0,1 | [cisg](md/cisg/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/11qXFVBAeykRHDVaQV-m0imZOUaLJ08Es/view) | [gönderi](https://x.com/hakandimdik/status/2121496753039966621) |
| Taşınır Satış Sözleşmesine İlişkin Emsal Kararlar | 3.152 | 3.260 | 12,0 | [tasinir-satis](md/tasinir-satis/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/15ha5G0B0nxyCQzWHazaFHGlJnImwbULF/view) | [gönderi](https://x.com/hakandimdik/status/2127313826223677458) |
| Eser Sözleşmesine İlişkin Emsal Kararlar | 4.257 | 4.947 | 16,0 | [eser](md/eser/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1AdjGy_4nSrFb9_RCZll9DD83jGJ22FqH/view) | [gönderi](https://x.com/hakandimdik/status/2127430492542960010) |
| Müspet ve Menfi Zarara İlişkin Emsal Kararlar | 811 | 1.175 | 2,8 | [muspet-menfi-zarar](md/muspet-menfi-zarar/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ArIVODf-BISkRwa2jNzmyOT3pbTd7pR7/view) | [gönderi](https://x.com/hakandimdik/status/2130325483376058721) |
| Faize İlişkin Emsal Kararlar — Cilt 1 | 1.772 | 3.072 | 5,9 | [faiz-c1](md/faiz-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1pzFNt79DSMO8QivCu7YbuFSyy8ssdQ_k/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 2 | 1.109 | 2.096 | 3,7 | [faiz-c2](md/faiz-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1h6aHgqTM2CriMn0i0mIngRpNeFLMSMRr/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 3 | 1.255 | 2.099 | 4,1 | [faiz-c3](md/faiz-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1F1jlVbDWdl_98L6NgkfYg_t3wPIbFUQk/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 4 | 768 | 1.239 | 2,6 | [faiz-c4](md/faiz-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1uSXlTJ6rvfW9lTKGxFPXh19sWVoJspwx/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 5 | 129 | 182 | 0,4 | [faiz-c5](md/faiz-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1fOzbm2v-w34WIiDgTAs2b90zNqZUZg95/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 6 | 767 | 1.129 | 2,6 | [faiz-c6](md/faiz-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1MgKuI8i_pWU_v7-PqQQ4Kyh1s5HsQNL_/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 7 | 740 | 1.281 | 2,2 | [faiz-c7](md/faiz-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Jl12d6f9nzyFVg_QIQU46sKr4jaOT0Nl/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 8 | 246 | 528 | 0,8 | [faiz-c8](md/faiz-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ruYE7YyJh7aurTP_oY-pUGPdx4i1AsBy/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 9 | 83 | 126 | 0,3 | [faiz-c9](md/faiz-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1yF55adMQ1FMXUtc1AH26mIdce9_IRHz1/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 10 | 229 | 413 | 0,7 | [faiz-c10](md/faiz-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1m8MJP7MhH3Tgtaew_VymJvIFf_vqBlEu/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 11 | 774 | 1.537 | 2,5 | [faiz-c11](md/faiz-c11/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1OuMJx7PyckkBWLvcnip2VfS1wcTiiCvO/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 12 | 767 | 1.617 | 2,5 | [faiz-c12](md/faiz-c12/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1EEcbs-wPHD6tqU06Vsry1Zcx8_3aSITf/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 13 | 772 | 1.235 | 2,5 | [faiz-c13](md/faiz-c13/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1dP1KcBBQF4a2g5yyvC7mMmq3r2v_iGoy/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| Faize İlişkin Emsal Kararlar — Cilt 14 | 268 | 374 | 0,9 | [faiz-c14](md/faiz-c14/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/15cyAH_QVqBJzSvlaB7b-BdxosFS0Ncxk/view) | [gönderi](https://x.com/hakandimdik/status/2129139910045020279) |
| İhtara İlişkin Emsal Kararlar — Cilt I | 576 | 967 | 2,0 | [ihtar-c1](md/ihtar-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1jf0zOCAe0NZpgxgI6FxEpbSYYQcA7wc4/view) | [gönderi](https://x.com/hakandimdik/status/2130321817789509682) |
| İhtara İlişkin Emsal Kararlar — Cilt II | 740 | 1.200 | 2,5 | [ihtar-c2](md/ihtar-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ieggVhg193ZGgioMiBYojm1tHThSc6rt/view) | [gönderi](https://x.com/hakandimdik/status/2130321817789509682) |
| İhtara İlişkin Emsal Kararlar — Cilt III | 417 | 664 | 1,4 | [ihtar-c3](md/ihtar-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/19qhQQ8g43nfyc_WNhv4o4Qihf2gbNdPa/view) | [gönderi](https://x.com/hakandimdik/status/2130321817789509682) |
| İhtara İlişkin Emsal Kararlar — Cilt IV | 1.107 | 1.681 | 3,9 | [ihtar-c4](md/ihtar-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1meswH225ugE2ujlnHtD9iX_GE39el3PL/view) | [gönderi](https://x.com/hakandimdik/status/2130321817789509682) |
| İhtara İlişkin Emsal Kararlar — Cilt V | 455 | 679 | 1,6 | [ihtar-c5](md/ihtar-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/19u-BcXClH_BpGolk4cDGo5WHNvdjobWV/view) | [gönderi](https://x.com/hakandimdik/status/2130321817789509682) |
| Kefalete İlişkin Emsal Kararlar — Cilt I | 657 | 706 | 2,5 | [kefalet-c1](md/kefalet-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1uXEUGkfD3dCg5UKm1qb6SbUWo23aREGj/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt II | 629 | 706 | 2,3 | [kefalet-c2](md/kefalet-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/17GtxmfVerijkW042_cPz5N1GGunV0-FF/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt III | 321 | 367 | 1,2 | [kefalet-c3](md/kefalet-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1fvbzR6xnct5iu2sfoTD8XIredk11g1Pb/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt IV | 521 | 591 | 1,9 | [kefalet-c4](md/kefalet-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1B4M7nlk97Jh6PnBLuJBRcpG0iSV4xx9L/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt V | 39 | 45 | 0,1 | [kefalet-c5](md/kefalet-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1LCiJQjYT6duoQCG87rBsmaKyDVla-i3r/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt VI | 224 | 248 | 0,8 | [kefalet-c6](md/kefalet-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1-RUEVFF-e-EsotKIi40XRNRY9IwxLWyp/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt VII | 200 | 280 | 0,7 | [kefalet-c7](md/kefalet-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1_TZOg0U8StUZUtTHDkx1n-gqOU-n39xa/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt VIII | 125 | 172 | 0,4 | [kefalet-c8](md/kefalet-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Aa8Y7wxCWyvv4OrrxDXNh-KxApf49F87/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt IX | 1.397 | 1.574 | 5,2 | [kefalet-c9](md/kefalet-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/12OL8ZhFW5xalZZ9u51kRGO1P7uNsjVK6/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt X | 572 | 673 | 2,1 | [kefalet-c10](md/kefalet-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/137hTgOsE3onDQkAcwpaa6D2Xd1lMAf02/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XI | 285 | 313 | 1,1 | [kefalet-c11](md/kefalet-c11/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1lDYFEKiflsM3Mz_8EmCmVqhvaN5Dq4fM/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XII | 121 | 141 | 0,4 | [kefalet-c12](md/kefalet-c12/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1k4FZSKHssYeLW04Q-ool7eBsY2w0rt3T/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XIII | 236 | 257 | 0,9 | [kefalet-c13](md/kefalet-c13/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1jjBzEfCQZPNShgaNyMuajK7plTyr2IE1/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XIV | 120 | 129 | 0,4 | [kefalet-c14](md/kefalet-c14/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Pq4cdctApAOZDgbfn0qdIpZcaWoXQW8i/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XV | 39 | 54 | 0,1 | [kefalet-c15](md/kefalet-c15/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1F99DSyy4BzHP4edYl_uUJVhwAwq6PwjX/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XVI | 170 | 205 | 0,6 | [kefalet-c16](md/kefalet-c16/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1LPw9p3NTDU22exYWCCAAKMkQz7ResuZW/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Kefalete İlişkin Emsal Kararlar — Cilt XVII | 4 | 4 | <0,1 | [kefalet-c17](md/kefalet-c17/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1fSWVZEP6mEsV_0QVC5mltb8ls2MtmMVR/view) | [gönderi](https://x.com/hakandimdik/status/2132382423023329595) |
| Denkleştirici Adalet İlkesine İlişkin Emsal Kararlar | 656 | 759 | 2,3 | [denklestirici-adalet](md/denklestirici-adalet/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/110D6xydiJ1p9mT2Eco7I40zph4NH-Iwo/view) | [gönderi](https://x.com/hakandimdik/status/2131655273559572651) |
| Kira Hukuku Emsal Kararlar V8 — Cilt I (V8 Cilt I) | 684 | 1.576 | 2,6 | [kira-v8-c1](md/kira-v8-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1p39y7FjusIuyDTA9yhzxvGOzna1l0ad6/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt II (V8 Cilt II) | 710 | 1.439 | 2,8 | [kira-v8-c2](md/kira-v8-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1JHDE2dwhVaFtVw888e_t84p5azxa-Yd_/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt III (V8 Cilt III) | 528 | 1.239 | 2,0 | [kira-v8-c3](md/kira-v8-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1547JPGjVLMPFnlkGL5b9DU7L77b8TZF8/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt IV (V8 Cilt IV) | 436 | 889 | 1,7 | [kira-v8-c4](md/kira-v8-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1iZlS1Y6KCCLMKKTVll08PlxLau-p2hvD/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt V (V8 Cilt V) | 193 | 376 | 0,7 | [kira-v8-c5](md/kira-v8-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1BVoWGBdPgCrBFm4X1xM-6aEYqrSVYEz-/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt VI (V8 Cilt VI) | 672 | 1.587 | 2,5 | [kira-v8-c6](md/kira-v8-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1yiUCMM9xRSRJqloPa-rVDIVBlOdsTzBT/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt VII (V8 Cilt VII) | 523 | 1.312 | 2,0 | [kira-v8-c7](md/kira-v8-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1AHgcYQDkVIzuKx8np70SSMmq-dy6CllT/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt VIII (V8 Cilt VIII) | 1.038 | 2.505 | 3,8 | [kira-v8-c8](md/kira-v8-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1THcNJdXHX4b8MCVFcJ9r1XI8fpdnOlBH/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt IX (V8 Cilt IX) | 629 | 1.634 | 2,3 | [kira-v8-c9](md/kira-v8-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/18XRxoKNoHkJ35STqf9NnspV8Y2Fqp1Bo/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt X (V8 Cilt X) | 682 | 1.576 | 2,5 | [kira-v8-c10](md/kira-v8-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1xSeCXKSMFRF5RH1yYfDHZnHPBReO8Yu7/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt XI (V8 Cilt XI) | 884 | 1.942 | 3,5 | [kira-v8-c11](md/kira-v8-c11/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1sXIUZ_NowKmvise5ed66XHnHDgwtHZ51/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt XII (V8 Cilt XII) | 413 | 929 | 1,6 | [kira-v8-c12](md/kira-v8-c12/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/12WDKtMsoyuZ-d7kOU_W-LPxT-BHDRPVx/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt XIII (V8 Cilt XIII) | 143 | 402 | 0,5 | [kira-v8-c13](md/kira-v8-c13/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1i0rePmVuw-pt2hoWE9g8gKyEGvyTYRxO/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt XIV (V8 Cilt XIV) | 297 | 736 | 1,2 | [kira-v8-c14](md/kira-v8-c14/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1TmdsyybdNgACoPT1XMHGlGumfeZewbqx/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt XV (V8 Cilt XV) | 284 | 654 | 1,1 | [kira-v8-c15](md/kira-v8-c15/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1WrxcAH1FF1yk69yUs5muG3-EPC0hL5fP/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| Kira Hukuku Emsal Kararlar V8 — Cilt XVI (V8 Cilt XVI) | 440 | 954 | 1,8 | [kira-v8-c16](md/kira-v8-c16/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1tRQRLqDybEyPA-HOCBh_cqeHsJzg929-/view) | [gönderi](https://x.com/hakandimdik/status/2135247645165646263) |
| FIDIC Sözleşmelerine İlişkin Emsal Kararlar (Güncel) — Cilt I (Güncel Cilt I) | 44 | 49 | 0,2 | [fidic-c1](md/fidic-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1cvJSVhoLstr65Ic9G8Z4Owaxch-e6Mzf/view) | [gönderi](https://x.com/hakandimdik/status/2135623671083589632) |
| FIDIC Sözleşmelerine İlişkin Emsal Kararlar (Güncel) — Cilt II (Güncel Cilt II) | 249 | 166 | 0,9 | [fidic-c2](md/fidic-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1YL4H9IXzqyXxN_usBVRtaHbA9B7YyAkK/view) | [gönderi](https://x.com/hakandimdik/status/2135623671083589632) |
| FIDIC Sözleşmelerine İlişkin Emsal Kararlar (Güncel) — Cilt III (Güncel Cilt III) | 444 | 366 | 1,4 | [fidic-c3](md/fidic-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1smQyXYoZqAu_WeK5OR7oVtJUHeOQy7E0/view) | [gönderi](https://x.com/hakandimdik/status/2135623671083589632) |
| CISG'e (Milletlerarası Mal Satımı) İlişkin Emsal Kararlar (Güncel) — Cilt I (Güncel Cilt I) | 138 | 144 | 0,5 | [cisg-c1](md/cisg-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Els8g2bgJpG9YadFX4_Bov5FEJ5MNVdk/view) | [gönderi](https://x.com/hakandimdik/status/2135623631602417807) |
| CISG'e (Milletlerarası Mal Satımı) İlişkin Emsal Kararlar (Güncel) — Cilt II (Güncel Cilt II) | 1.603 | 1.742 | 5,2 | [cisg-c2](md/cisg-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1NFrvG_dx4IBgDuJTRmfhVD-jHYWZk_aO/view) | [gönderi](https://x.com/hakandimdik/status/2135623631602417807) |
| CISG'e (Milletlerarası Mal Satımı) İlişkin Emsal Kararlar (Güncel) — Cilt III (Güncel Cilt III) | 209 | 264 | 0,7 | [cisg-c3](md/cisg-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1LiDTX21rQDr4eBeKexoLZKATh_p7gvsv/view) | [gönderi](https://x.com/hakandimdik/status/2135623631602417807) |

## Taşınmaz ve eşya hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Tapu Tescil Davalarına İlişkin Emsal Kararlar | 175 | 455 | 0,5 | [tapu-tescil](md/tapu-tescil/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1DO5gkMFqZIJOb7F7rhxzdfPfDuUaYiwy/view) | [gönderi](https://x.com/hakandimdik/status/2121733453393883152) |
| Muris Muvazaasına İlişkin Emsal Kararlar (V1) | 35 | 89 | 0,1 | [muris-muvazaasi](md/muris-muvazaasi/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1DfWIvBcGH35BqA-29AsyjwV6xPg_sv06/view) | [gönderi](https://x.com/hakandimdik/status/2120809451896926410) |
| Kadastro Hukukuna İlişkin Emsal Kararlar | 134 | 389 | 0,4 | [kadastro](md/kadastro/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1s8hjIRFYyTYKkJLCgKcLo742EsS_lOXi/view) | [gönderi](https://x.com/hakandimdik/status/2121733410905260202) |
| Kamulaştırma Hukukuna İlişkin Emsal Kararlar | 86 | 254 | 0,2 | [kamulastirma](md/kamulastirma/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Uhk-ZNNk4Xskj3k2lSl8PlQEBF4RxzIE/view) | [gönderi](https://x.com/hakandimdik/status/2121856528135213458) |
| Kat Mülkiyeti Hukukuna İlişkin Emsal Kararlar | 1.813 | 5.711 | 6,7 | [kat-mulkiyeti](md/kat-mulkiyeti/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1O-Gz70yLzErSGhzH2SV-ESziW1Z6zR1l/view) | [gönderi](https://x.com/hakandimdik/status/2124760185310724537) |
| El Atmanın Önlenmesine İlişkin Emsal Kararlar | 4.140 | 6.290 | 14,0 | [el-atma](md/el-atma/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1GHPDJqIk8VpBFaT41bxJtvhVlCTxoY0O/view) | [gönderi](https://x.com/hakandimdik/status/2125974297445327239) |
| Ecrimisile İlişkin Emsal Kararlar | 1.433 | 3.396 | 5,1 | [ecrimisil](md/ecrimisil/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1tpOUlhpvXjDguHOAZHFxcLp4EWlZPaiM/view) | [gönderi](https://x.com/hakandimdik/status/2125205873844768942) |
| Ortaklığın Giderilmesi Davasına İlişkin Emsal Kararlar | 1.341 | 3.166 | 4,7 | [ortakligin-giderilmesi](md/ortakligin-giderilmesi/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/16zY2S9V_TShKKIStfKX0IM7g4xaXqyh7/view) | [gönderi](https://x.com/hakandimdik/status/2124838622704607329) |
| Sınırlı Ayni Haklara İlişkin Emsal Kararlar | 3.746 | 5.661 | 12,8 | [sinirli-ayni-haklar](md/sinirli-ayni-haklar/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1HWLGun89fFpE3wSweHvxXye0oi9KHDr7/view) | [gönderi](https://x.com/hakandimdik/status/2126398973757796357) |
| Orman Kadastrosuna İlişkin Emsal Kararlar — Cilt I | 1.112 | 1.636 | 4,0 | [orman-kadastro-c1](md/orman-kadastro-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1HdMNYG_bIX7dViW-hZ8tQpPh63dN9L98/view) | [gönderi](https://x.com/hakandimdik/status/2131146378420093431) |
| Orman Kadastrosuna İlişkin Emsal Kararlar — Cilt II | 1.089 | 1.629 | 3,9 | [orman-kadastro-c2](md/orman-kadastro-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1lrZnH2aojvySGNG20jQsHoYMuBkQ1wYU/view) | [gönderi](https://x.com/hakandimdik/status/2131146378420093431) |
| Orman Kadastrosuna İlişkin Emsal Kararlar — Cilt III | 1.483 | 2.530 | 5,2 | [orman-kadastro-c3](md/orman-kadastro-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1qQUUX52ukp6XtTWrtGsN3etKd8tKRbCM/view) | [gönderi](https://x.com/hakandimdik/status/2131146378420093431) |
| Orman Kadastrosuna İlişkin Emsal Kararlar — Cilt IV | 1.398 | 2.012 | 5,1 | [orman-kadastro-c4](md/orman-kadastro-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1c3mqlcCb7cDM4dn9t_lcbuODU9l3fXIZ/view) | [gönderi](https://x.com/hakandimdik/status/2131146378420093431) |
| Orman Kadastrosuna İlişkin Emsal Kararlar — Cilt V | 581 | 900 | 2,0 | [orman-kadastro-c5](md/orman-kadastro-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1BIjTtUvpzRdYmRswt7oWlDXPDKhyJ3pi/view) | [gönderi](https://x.com/hakandimdik/status/2131146378420093431) |

## İmar hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| İmar Planı İptal Davalarına İlişkin Emsal Kararlar | 5.172 | 6.019 | 18,4 | [imar-plani](md/imar-plani/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1bO5gEhz4g4eoKPJhZbGExzr8LiAZCT42/view) | [gönderi](https://x.com/hakandimdik/status/2127035942120849886) |
| İmar Para Cezası ve Yıkıma İlişkin Emsal Kararlar | 3.060 | 4.198 | 10,9 | [imar-para-cezasi](md/imar-para-cezasi/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/172T-swMh1LBFHW8xGE8y7PDISq_2SkSH/view) | [gönderi](https://x.com/hakandimdik/status/2127155186107904039) |
| İmar İhya Davasına İlişkin Emsal Kararlar — Cilt I | 335 | 450 | 1,1 | [imar-ihya-c1](md/imar-ihya-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1DkAW-ebQZeePC2ewGAv0IJzftLvIpEyp/view) | [gönderi](https://x.com/hakandimdik/status/2130886019377414440) |
| İmar İhya Davasına İlişkin Emsal Kararlar — Cilt II | 934 | 1.244 | 3,3 | [imar-ihya-c2](md/imar-ihya-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1_S8QK4JdxFyR9XOUhtl1YVaYlO5J4_Dq/view) | [gönderi](https://x.com/hakandimdik/status/2130886019377414440) |
| İmar İhya Davasına İlişkin Emsal Kararlar — Cilt III | 1.047 | 1.241 | 3,8 | [imar-ihya-c3](md/imar-ihya-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/15adhPO_MdqCH3l5yYfZsyfMGBBs5UGhg/view) | [gönderi](https://x.com/hakandimdik/status/2130886019377414440) |
| İmar İhya Davasına İlişkin Emsal Kararlar — Cilt IV | 323 | 578 | 1,0 | [imar-ihya-c4](md/imar-ihya-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/15Rsj_kMk9RDPq0McL-a7njKdUZCIGQ-L/view) | [gönderi](https://x.com/hakandimdik/status/2130886019377414440) |
| İmar İhya Davasına İlişkin Emsal Kararlar — Cilt V | 2.041 | 3.008 | 7,3 | [imar-ihya-c5](md/imar-ihya-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1fh7b0oMHfc4c7NAHFLftzpcZX9zJLSuy/view) | [gönderi](https://x.com/hakandimdik/status/2130886019377414440) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt I | 79 | 89 | 0,3 | [kentsel-donusum-c1](md/kentsel-donusum-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1T15u0G8Van6wsLUqSdC9hN3ba8nXCFjb/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt II | 103 | 126 | 0,4 | [kentsel-donusum-c2](md/kentsel-donusum-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1GEcpisoc0ArCqlMDjMUBUeLM0NJXtf72/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt III | 131 | 126 | 0,5 | [kentsel-donusum-c3](md/kentsel-donusum-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1_hz4mr_JZtExBVlQ9ZDZdmiNucbxt0BU/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt IV | 103 | 119 | 0,4 | [kentsel-donusum-c4](md/kentsel-donusum-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1jf8UI1pwoUCERZ2ngBRaze_Dn13VbdWg/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt V | 164 | 188 | 0,6 | [kentsel-donusum-c5](md/kentsel-donusum-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/19S5wWddVjdC4PQws7aGoidksMtcx3GW8/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt VI | 165 | 151 | 0,6 | [kentsel-donusum-c6](md/kentsel-donusum-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1JVGe1-EAZdpkt1Cfj-E_q4lL9Mg9g8tv/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |
| Kentsel Dönüşüme İlişkin Emsal Kararlar — Cilt VII | 192 | 228 | 0,7 | [kentsel-donusum-c7](md/kentsel-donusum-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ZSQm_WM1hZh9yRkFPZ91-T6E3U-rcURh/view) | [gönderi](https://x.com/hakandimdik/status/2137122577768137182) |

## Aile ve miras hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Boşanma Davalarına İlişkin Emsal Kararlar | 7.566 | 27.137 | 27,4 | [bosanma](md/bosanma/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1wUKTzu-MpNYCjnKlOPSOzoHY3euhqBg1/view) | [gönderi](https://x.com/hakandimdik/status/2124110639895355572) |
| Mal Rejiminin Tasfiyesine İlişkin Emsal Kararlar (V2) | 1.945 | 2.570 | 6,8 | [mal-rejimi](md/mal-rejimi/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1hZqKdm3U7Es9saYituJdoA8EoQ2CKtsu/view) | [gönderi](https://x.com/hakandimdik/status/2127771325448233130) |
| Miras Hukukuna İlişkin Emsal Kararlar (V2) | 3.253 | 7.713 | 11,8 | [miras](md/miras/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1s4Uxu30tKzleDbePq996nvHd_TTgqDlP/view) | [gönderi](https://x.com/hakandimdik/status/2124817867946266977) |
| Nafakaya İlişkin Emsal Kararlar | 2.505 | 4.008 | 8,7 | [nafaka](md/nafaka/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1FInSYCAr8jSuVbHOLfqLtfu6lHlHIpaX/view) | [gönderi](https://x.com/hakandimdik/status/2126770060718989571) |
| Miras Hukukunda Tenkise İlişkin Emsal Kararlar — Cilt I | 948 | 1.613 | 3,0 | [tenkis-c1](md/tenkis-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1i51Ab0ReGj8SGFCqAicupTfIN86zke0B/view) | [gönderi](https://x.com/hakandimdik/status/2131146418869953003) |
| Miras Hukukunda Tenkise İlişkin Emsal Kararlar — Cilt II | 736 | 1.267 | 2,3 | [tenkis-c2](md/tenkis-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/149Bgy9wqyylcC-dqfNki7zxZQLg6SG-2/view) | [gönderi](https://x.com/hakandimdik/status/2131146418869953003) |

## İcra ve iflas hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Takibe İtiraz, İtirazın Kaldırılması ve İtirazın İptaline İlişkin Emsal Kararlar | 8.475 | 11.158 | 31,7 | [itiraz](md/itiraz/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ybv6rgW5rIIwyYYOJR9ctkwfLp1Ck2jJ/view) | [gönderi](https://x.com/hakandimdik/status/2126093665944649754) |
| İcra Hukukunda Şikâyete İlişkin Emsal Kararlar | 4.661 | 9.903 | 16,1 | [sikayet](md/sikayet/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/14tGrLA3RyIlJ8sOBsb74arght3QINNRR/view) | [gönderi](https://x.com/hakandimdik/status/2126061525886455833) |
| Menfi Tespit, İstirdat ve Borçtan Kurtulma Davalarına İlişkin Emsal Kararlar | 10.208 | 13.526 | 37,5 | [menfi-tespit](md/menfi-tespit/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1VoeNRqjbkW8i7Per2JmMZUWqU4Kc3PpY/view) | [gönderi](https://x.com/hakandimdik/status/2126192082326798830) |
| İstihkak Davalarına İlişkin Emsal Kararlar | 1.861 | 3.194 | 6,3 | [istihkak](md/istihkak/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1uF9GuBm87kx4m_0ps3oTAj81Aw2LTjO2/view) | [gönderi](https://x.com/hakandimdik/status/2126577092976615860) |
| Tasarrufun İptali Davasına İlişkin Emsal Kararlar | 6.103 | 9.071 | 20,6 | [tasarrufun-iptali](md/tasarrufun-iptali/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Fu67-M7s6Fao6kPol5FlhTUB6QrORmAB/view) | [gönderi](https://x.com/hakandimdik/status/2126216046868673018) |
| Kambiyo Senetlerine İlişkin Emsal Kararlar | 4.351 | 6.667 | 15,4 | [kambiyo](md/kambiyo/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1T01tthbwBrdbJkx0A5bdlaaTRamOO826/view) | [gönderi](https://x.com/hakandimdik/status/2127007023866978503) |

## Tazminat ve sorumluluk

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Malpraktis Davalarına İlişkin Emsal Kararlar | 5.230 | 6.750 | 18,6 | [malpraktis](md/malpraktis/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1wg_S8q2PblyejBOO-1W1ly27pJuBpCji/view) | [gönderi](https://x.com/hakandimdik/status/2126020087886856210) |
| Trafik Kazalarından Doğan Tazminat Davalarına İlişkin Emsal Kararlar | 84 | 263 | 0,2 | [trafik](md/trafik/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1toJugLsSwKfuN3dKEM1hJKEXWTFP03Ih/view) | [gönderi](https://x.com/hakandimdik/status/2121973692531917161) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt I | 523 | 644 | 1,8 | [trafik-c1](md/trafik-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1nCrletFdAClPIyyxQVicXNF0jvS0WBww/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt II | 520 | 607 | 1,8 | [trafik-c2](md/trafik-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1uichdZ0wQY7AWCBoTjl2MAswb80n8XPF/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt III | 497 | 486 | 1,8 | [trafik-c3](md/trafik-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1gjZJgLFk3XMXq6kHo2U6cidZRGlapmD-/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt IV | 495 | 521 | 1,8 | [trafik-c4](md/trafik-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/18W6m8KkMZnfcJ1rXUF4lQ1Fho9a1Pc77/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt V | 490 | 492 | 1,8 | [trafik-c5](md/trafik-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1amFN__QdLeqmQ-CHDog5vQ_fZPB-KCO1/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt VI | 491 | 517 | 1,8 | [trafik-c6](md/trafik-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1rUPTgGkZvijCWpxu8Pk4_JB-8-tixmyY/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt VII | 504 | 593 | 1,8 | [trafik-c7](md/trafik-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1WEBYw0GAue6Ai4F4Ax_iiW966-8yb69V/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt VIII | 505 | 550 | 1,8 | [trafik-c8](md/trafik-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1oWjYPuSN0sQU-GLCziqg6d2WXUcu8id6/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt IX | 514 | 642 | 1,8 | [trafik-c9](md/trafik-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1p2oMAz9eg2EWzpxKLm3yQaPG3lv4qLm1/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt X | 515 | 593 | 1,8 | [trafik-c10](md/trafik-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Z09wSR0LYywTTAPnNQsBt4A6NT85Zcsh/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XI | 508 | 577 | 1,8 | [trafik-c11](md/trafik-c11/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1IDZ6qoa9ADSy4Z4jVBODNK7bTHd5m574/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XII | 487 | 459 | 1,9 | [trafik-c12](md/trafik-c12/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1lToHLKitArzQq4NOQWuRfVxWA0-b_dbA/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XIII | 494 | 502 | 1,8 | [trafik-c13](md/trafik-c13/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1th3SQ1oPE9P4VJ2tcY6f39WKQRFfSRpM/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XIV | 493 | 484 | 1,9 | [trafik-c14](md/trafik-c14/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1rJYAvIznYMldxOa9PZlsugazksR_pgUt/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XV | 500 | 535 | 1,8 | [trafik-c15](md/trafik-c15/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1W33cAeJ0UVCbPLu6pe9z5tqXTRL_lzmN/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XVI | 496 | 532 | 1,8 | [trafik-c16](md/trafik-c16/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1D1_iRCm-fzHAggeZQx-ITH4rrGhg-lsz/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XVII | 489 | 487 | 1,9 | [trafik-c17](md/trafik-c17/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/14feQ57ldZfrjVUknoWSHP2vgiNk-cv8a/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XVIII | 497 | 573 | 1,8 | [trafik-c18](md/trafik-c18/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1AJEEkz2NoMBlef1s0kIxkwLZrsgVvIbi/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XIX | 519 | 659 | 1,8 | [trafik-c19](md/trafik-c19/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/14rl1MJh5DToQSgZbJiDzqd_Fihke8KID/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XX | 514 | 615 | 1,8 | [trafik-c20](md/trafik-c20/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ciXyfPbQ7nbdP7rb6A4NcutGNqdJUdBt/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXI | 501 | 532 | 1,8 | [trafik-c21](md/trafik-c21/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1pT2Ql0n4e5U-jXlQZbKe5Fc4g1-rONcu/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXII | 503 | 546 | 1,8 | [trafik-c22](md/trafik-c22/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1KVi1r-OLVhNvbzYvqN3shG6wDM2m-Y8Y/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXIII | 500 | 543 | 1,8 | [trafik-c23](md/trafik-c23/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1CCKEQBN13hXxNN5EAEmZ5rfmtWdzQqwT/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXIV | 508 | 616 | 1,8 | [trafik-c24](md/trafik-c24/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1z1372znbwpdVgyyJQHYK9Ny6qtUWktGJ/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXV | 495 | 577 | 1,8 | [trafik-c25](md/trafik-c25/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1IohL-UC-ejesBssSOfwR-Yty_Ij3xiRc/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXVI | 507 | 610 | 1,8 | [trafik-c26](md/trafik-c26/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1PCKjdrMfCuWbKiwyHmhmYuUxI7xAMoE9/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXVII | 497 | 592 | 1,8 | [trafik-c27](md/trafik-c27/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1DYonhNQYRYjQzpx4DVwtQ0yeNEzN001N/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXVIII | 505 | 589 | 1,8 | [trafik-c28](md/trafik-c28/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Bl1e_c647HRwZq7iifDnzfh6YgqVS53g/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXIX | 339 | 384 | 1,2 | [trafik-c29](md/trafik-c29/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/11h1Pm7kidlbE26R8SsYrGtrIaliHmM2l/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXX | 491 | 553 | 1,8 | [trafik-c30](md/trafik-c30/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1kfWYWqieL0vztYSHYe7hE1O3UapIEaT7/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXXI | 486 | 546 | 1,8 | [trafik-c31](md/trafik-c31/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1VJ9AHWs6xw4lznxOx6zm1v9FI2CBeICH/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |
| Trafik Kazalarına İlişkin Emsal Kararlar — Cilt XXXII | 473 | 512 | 1,8 | [trafik-c32](md/trafik-c32/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1vIm8K6mA78OArFK3-IXlCPFmd5xtvIJ6/view) | [gönderi](https://x.com/hakandimdik/status/2131733708701102264) |

## İş hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| İş Hukukuna İlişkin Emsal Kararlar | 135 | 315 | 0,4 | [is-hukuku](md/is-hukuku/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1zd8Q7Y-ZKIfdszdMQeXwxLRiKSl09v63/view) | [gönderi](https://x.com/hakandimdik/status/2122020463559733396) |

## Usul hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Medenî Usul Hukukunda İspata İlişkin Emsal Kararlar | 6.354 | 8.090 | 22,4 | [ispat](md/ispat/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1_-0bPXl51rzqX5jCgx-bkLBsYlHyAgYZ/view) | [gönderi](https://x.com/hakandimdik/status/2126747846158282902) |
| Yemin Deliline İlişkin Emsal Kararlar | 2.293 | 3.746 | 7,6 | [yemin-delili](md/yemin-delili/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1UoYuMrlJ1v_3UwdL4q-zgkEa9JgDLBue/view) | [gönderi](https://x.com/hakandimdik/status/2130612747872223394) |
| İsticvaba İlişkin Emsal Kararlar | 648 | 1.046 | 2,1 | [isticvap](md/isticvap/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1n5n6JyyJlE7zrzI3yHCc6R_3vZXlV6nE/view) | [gönderi](https://x.com/hakandimdik/status/2130573162257830168) |
| Tanıma ve Tenfize İlişkin Emsal Kararlar | 1.863 | 2.734 | 6,5 | [tanima-tenfiz](md/tanima-tenfiz/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Dz8kqcJNGo0cFsa6KOXcvqRoEZB8WFSd/view) | [gönderi](https://x.com/hakandimdik/status/2126550183219458194) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt I | 1.013 | 1.306 | 3,7 | [bilirkisilik-c1](md/bilirkisilik-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1j5HefH5XKEyf28jrAX_hp8m8GAKhrFnE/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt II | 517 | 654 | 1,9 | [bilirkisilik-c2](md/bilirkisilik-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1UdP8RsUKhm3ImRPxZJBIDu_oCk-mIPGZ/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt III | 207 | 205 | 0,8 | [bilirkisilik-c3](md/bilirkisilik-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1wz6PRVlMdCVpNZ4c7Kr8aeU4iCut8ghy/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt IV | 111 | 129 | 0,4 | [bilirkisilik-c4](md/bilirkisilik-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1yOpAMXEB6Sszqv8l235WjgTSzDZipyLi/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt V | 80 | 86 | 0,3 | [bilirkisilik-c5](md/bilirkisilik-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1msoUAKDHyFKV_RlsG2mA6gbvZoL8bqjS/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt VI | 1.201 | 1.397 | 4,4 | [bilirkisilik-c6](md/bilirkisilik-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1z_FHfB9VBDFpLS9Y2IZdRdEUdL_erwA2/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt VII | 208 | 229 | 0,8 | [bilirkisilik-c7](md/bilirkisilik-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/17YE1o2wHJuBoCYxXs32LxQUvjc9vrPJ2/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt VIII | 60 | 120 | 0,2 | [bilirkisilik-c8](md/bilirkisilik-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/12Sx2pmBUIwJBEWTgfD7g084SDzFYdp8s/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt IX | 495 | 208 | 1,9 | [bilirkisilik-c9](md/bilirkisilik-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1qIG6qBncX0D7vtUVHuDJl0Yz0KjGbKr4/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |
| Bilirkişilik Hukukuna İlişkin Emsal Kararlar — Cilt X | 88 | 213 | 0,3 | [bilirkisilik-c10](md/bilirkisilik-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Xy_yIA2_z0QOgDEluS9o4aUgwM8clOIF/view) | [gönderi](https://x.com/hakandimdik/status/2132177314566033777) |

## Arabuluculuk ve tahkim

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 1 | 58 | 120 | 0,2 | [arabuluculuk-c1](md/arabuluculuk-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1gRVphTadY4OpLETUFCx3Ie7k3xlmAvrB/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 2 | 674 | 2.382 | 2,4 | [arabuluculuk-c2](md/arabuluculuk-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1k57zv8-SoVeLawqmHJt_XTUrS0wc9f1l/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 3 | 600 | 978 | 2,3 | [arabuluculuk-c3](md/arabuluculuk-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1CUWA7H8phBWtGHVFImENdwgV4Mfx-Z6j/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 4 | 72 | 97 | 0,3 | [arabuluculuk-c4](md/arabuluculuk-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1xxmnoF3LjFrqiKB25XJt12wTiqBXw5KI/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 5 | 59 | 67 | 0,2 | [arabuluculuk-c5](md/arabuluculuk-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Yvyd4xp8pVVvrTx5L-fY4RQmHnhGv8d4/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 6 | 12 | 8 | <0,1 | [arabuluculuk-c6](md/arabuluculuk-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/11NGFVizha2aM60ZTO1xDJlzFdgmf-ESd/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 7 | 6 | 4 | <0,1 | [arabuluculuk-c7](md/arabuluculuk-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1DjSFdmeqPUbrb1VZcEyQcWKp2WuCeYGP/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| Dava Şartı Arabuluculuğa İlişkin Emsal Kararlar — Cilt 8 | 6 | 7 | <0,1 | [arabuluculuk-c8](md/arabuluculuk-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1UpTr7_4VWBng7n0-5oEeKECSuN0UZx0g/view) | [gönderi](https://x.com/hakandimdik/status/2122071734677389525) |
| İhtiyari Arabuluculuğa İlişkin Emsal Kararlar | 796 | 978 | 2,7 | [ihtiyari-arabuluculuk](md/ihtiyari-arabuluculuk/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1xNoifGnBD86KrSKJ4TOJM_al5p0CgLjE/view) | [gönderi](https://x.com/hakandimdik/status/2127458831198253240) |
| Tahkime İlişkin Emsal Kararlar (V3) | 4.882 | 6.536 | 17,3 | [tahkim](md/tahkim/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/10GP9NTdKF6QKnFl1o1VBSQwsADBhtday/view) | [gönderi](https://x.com/hakandimdik/status/2126326712367829160) |
| Arabuluculuk Süreci Sonunda Düzenlenen Anlaşma Belgesinin İptaline İlişkin Emsal Karar | 556 | 598 | 2,0 | [anlasma-belgesi-iptali](md/anlasma-belgesi-iptali/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/16ze6OigGIIVjHrffyhjWBRMlW5XQpwqM/view) | [gönderi](https://x.com/hakandimdik/status/2132393693604896924) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt I | 271 | 0 | 1,0 | [kurumsal-tahkim-c1](md/kurumsal-tahkim-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1zI034HiD51PYxiScR-21bZ0hTacabZHF/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt II | 1.746 | 2.050 | 6,3 | [kurumsal-tahkim-c2](md/kurumsal-tahkim-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1LWjilQXOEwquiGPmbNSaS-wbQ2ZqCc5x/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt III | 336 | 360 | 1,2 | [kurumsal-tahkim-c3](md/kurumsal-tahkim-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1NyZHUJGm3XuouBzJNZ-SmrePuaenoSy2/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt IV | 947 | 1.050 | 3,4 | [kurumsal-tahkim-c4](md/kurumsal-tahkim-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1bUitlb6Csvp2c8zaNDHFKU0zhEoY_4VU/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt V | 252 | 305 | 0,9 | [kurumsal-tahkim-c5](md/kurumsal-tahkim-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1VGDFTViv85z8cj5yM61725b3j9watCVX/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt VI | 3.193 | 3.939 | 11,5 | [kurumsal-tahkim-c6](md/kurumsal-tahkim-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1WOEFwWqJ_DUD58RPUPN-SQ_69IFOu2EU/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt VII | 714 | 751 | 2,6 | [kurumsal-tahkim-c7](md/kurumsal-tahkim-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/16VenEgZiL7j0esOrb0xnscSnankMLnIc/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Kurumsal Tahkim Kuralları ve Tahkim Karar Derlemesi — Cilt VIII | 611 | 725 | 2,2 | [kurumsal-tahkim-c8](md/kurumsal-tahkim-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1kxo3MzlvEggy4Y39RuiPXs1YiLME1Bcv/view) | [gönderi](https://x.com/hakandimdik/status/2134933118775599580) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt I | 602 | 587 | 2,2 | [yatirim-tahkimi-c1](md/yatirim-tahkimi-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1hHvLzE0zOpfCu3iBltAtdbHzATrCSiyU/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt II | 1.340 | 1.165 | 4,9 | [yatirim-tahkimi-c2](md/yatirim-tahkimi-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1YTPJTplrv2ppPVckxVdAjJNeo7XrTKye/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt III | 957 | 820 | 3,5 | [yatirim-tahkimi-c3](md/yatirim-tahkimi-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1IMFKAxjO0XFaQ8KuDUaV09ISVTRkttf1/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt IV | 2.731 | 2.039 | 10,0 | [yatirim-tahkimi-c4](md/yatirim-tahkimi-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1RY-syQ4PrUbLY1CKIo12gLqLicd7AiPJ/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt V | 341 | 277 | 1,2 | [yatirim-tahkimi-c5](md/yatirim-tahkimi-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1bb_hSdKXAqdOTI5S1gA4glPFd76Y_Xdw/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt VI | 1.177 | 1.000 | 4,2 | [yatirim-tahkimi-c6](md/yatirim-tahkimi-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/14luRcz8_zREYvYMzF30lFRHPfCTgnL1w/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt VII | 2.151 | 2.105 | 7,6 | [yatirim-tahkimi-c7](md/yatirim-tahkimi-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1_j0fj-rhvaYEoQ7etnp6afGwpO7neeal/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt VIII | 370 | 326 | 1,3 | [yatirim-tahkimi-c8](md/yatirim-tahkimi-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1wNqWCyfExAhLVaLBZferS2DbYS18aheu/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt IX | 548 | 599 | 1,9 | [yatirim-tahkimi-c9](md/yatirim-tahkimi-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Yve5hiUOpgbZfYx1-eW2S26ybmuP_kkZ/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt X | 230 | 290 | 0,8 | [yatirim-tahkimi-c10](md/yatirim-tahkimi-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Tesw6aGdYVvsp2RaoOMJgrvzq0lS_iT-/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Yatırım Tahkimine İlişkin Emsal Kararlar — Cilt XI | 33 | 27 | 0,1 | [yatirim-tahkimi-c11](md/yatirim-tahkimi-c11/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1FTlgl36ig0qjndLOcQ77WnUG-SDQL6oM/view) | [gönderi](https://x.com/hakandimdik/status/2134952077528871060) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt I | 523 | 483 | 1,9 | [enerji-tahkimi-c1](md/enerji-tahkimi-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1GQN5nRzR3aayqg41TAe46lI3SR47DMJ4/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt II | 645 | 491 | 2,4 | [enerji-tahkimi-c2](md/enerji-tahkimi-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/10UkCQ9IcIO65407a7PHeviYOQzNDpatk/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt III | 629 | 509 | 2,3 | [enerji-tahkimi-c3](md/enerji-tahkimi-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1UrOw89xAl86SX4sX3HoP15OJrgYXdcoc/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt IV | 153 | 146 | 0,5 | [enerji-tahkimi-c4](md/enerji-tahkimi-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1dMPDCZ-bT2Gm3kad6zeFSRPuckYdD5wC/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt V | 439 | 411 | 1,6 | [enerji-tahkimi-c5](md/enerji-tahkimi-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1deB09rTmyI4w6YPX0p3v8QmwemssYNQU/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt VI | 463 | 505 | 1,7 | [enerji-tahkimi-c6](md/enerji-tahkimi-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1EAQD31cgwb2nizJNA7-vbQzNTPpJcOny/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |
| Enerji Tahkimine İlişkin Emsal Kararlar — Cilt VII | 65 | 53 | 0,2 | [enerji-tahkimi-c7](md/enerji-tahkimi-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1raHQ3oA9jdcOJDPR5mkDjsZh2j8ar9fu/view) | [gönderi](https://x.com/hakandimdik/status/2135623588631756899) |

## Avukatlık hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt I: Avukatlık mesleği | 478 | 628 | 1,7 | [avukatlik-c1](md/avukatlik-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ZmBDADTYvYbmRx_X5OrnGG1Naoy0fMDj/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt II: Avukatlık sözleşmesi ve avukat-müvekkil ilişkisi | 1.049 | 964 | 3,7 | [avukatlik-c2](md/avukatlik-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1nu_gBos6RVG5IrNPjkj-O0UWvyaCAsOk/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt III: Avukatın vekâlet ücreti alacağı | 1.329 | 1.430 | 4,8 | [avukatlik-c3](md/avukatlik-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1jR0BI3kAVdvEF4JUi-Rr9V86QPZlaXaH/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt IV: Avukatın hapis hakkı | 176 | 202 | 0,6 | [avukatlik-c4](md/avukatlik-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1AG6CUO-PMkj36Bq0Uv18A9Wka_D7K39X/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt V: Avukatın cezaî sorumluluğu | 128 | 228 | 0,4 | [avukatlik-c5](md/avukatlik-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1lnbRAZ586hwjOhgOvJ7UNS7QhnSI716q/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt VI: Meslek kurallarına uymamanın yaptırımları | 2.029 | 1.695 | 7,1 | [avukatlik-c6](md/avukatlik-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1FgSRuq9ovEgCQ2P0JlVCMtm6k12sOzdh/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt VII: Yargılama usulü | 99 | 128 | 0,3 | [avukatlik-c7](md/avukatlik-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1tUIGyaQYOOCwGxMSUBVfRTaFpOMtMMYw/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |
| Avukatlık Hukukuna İlişkin Emsal Kararlar — Cilt VIII: Anayasa Mahkemesi Kararları | 10 | 14 | <0,1 | [avukatlik-c8](md/avukatlik-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1grSCFW5utPYFkv9tRqodtWdytLaT9HDM/view) | [gönderi](https://x.com/hakandimdik/status/2132112414170661069) |

## Ticaret hukuku

| Derleme | Sayfa | Karar | MB | Dizin | Özgün PDF | Paylaşım |
|---|--:|--:|--:|---|---|---|
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt I | 448 | 485 | 1,7 | [kooperatif-c1](md/kooperatif-c1/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/18yWjF2vbbX09v51XCIzJSzCmWvpQenT4/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt II | 453 | 513 | 1,6 | [kooperatif-c2](md/kooperatif-c2/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1UV7JNteZhU-GZPqsuWW2x4rnZzxT-NaI/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt III | 453 | 495 | 1,6 | [kooperatif-c3](md/kooperatif-c3/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1MU3ZufwhmnRmy7CbRCj6tvRcf-zSgFKr/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt IV | 448 | 469 | 1,6 | [kooperatif-c4](md/kooperatif-c4/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1A86jOmCO_nMJg05FI8nTARzCld_8ECH-/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt V | 446 | 475 | 1,7 | [kooperatif-c5](md/kooperatif-c5/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1ddOivrHG_Wve1wLssGjgzbuJc2mxqrTs/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt VI | 449 | 497 | 1,6 | [kooperatif-c6](md/kooperatif-c6/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1Rd7xbqK7w46hX5LMGkHWeNXn-c81UNGn/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt VII | 447 | 515 | 1,6 | [kooperatif-c7](md/kooperatif-c7/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1xLrtsuWYE7AVfG9oyiPkd02I2yEa8ZmM/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt VIII | 447 | 582 | 1,6 | [kooperatif-c8](md/kooperatif-c8/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/15lbE58MOUG5-grx6IOls3_aUfYpByUph/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt IX | 448 | 544 | 1,6 | [kooperatif-c9](md/kooperatif-c9/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1N1WakbtZIuDqBtUnWGe7LAu7ys04u6YD/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt X | 447 | 543 | 1,6 | [kooperatif-c10](md/kooperatif-c10/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1coVXbL97KEnHYWfC2GNdTMeat9xurRcb/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt XI | 448 | 579 | 1,6 | [kooperatif-c11](md/kooperatif-c11/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1CJBP0pY9eEc-wJfxDWsxigrU05s5hy2F/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |
| Kooperatif Hukukuna İlişkin Emsal Kararlar — Cilt XII | 281 | 292 | 1,0 | [kooperatif-c12](md/kooperatif-c12/00-icindekiler.md) | [PDF](https://drive.google.com/file/d/1oaMZHP3GaVk9mi5gmCj_WOdlHBUovrk_/view) | [gönderi](https://x.com/hakandimdik/status/2131761924899566043) |

## Dönüştürme ve doğrulama

Dönüştürme [pdf-md](https://github.com/hasanimer/pdf-md-skill) betiğiyle yapıldı. Her çıktı, PDF'ten ikinci bir motorla (`pdftotext`) çıkarılan metinle boşluklar atılarak karakter karakter karşılaştırıldı: 191 derleme tam eşleşti. Kalan 27 derlemedeki farkları araç “kabul edilebilir” saydı; farkların listesi ve oranı `log/<ad>.log` içindedir. Aşağıda yalnız ikisi açıklanmıştır.

- Kapak ve içindekiler sayfaları atlandı (ilk yer imine kadar), `Sayfa N / M` altbilgileri atıldı, karar künyelerinin sonundaki `:` silindi.
- *Arsa Payı Karşılığı İnşaat ve Kentsel Dönüşüm* derlemesindeki 3 fark kayıp değildir: başka yazı tipiyle basılmış `₺` ve `III` parçalarını başvuru metni satır sonuna atıyor, Markdown doğru yerde tutuyor.
- *Trafik Kazaları, Cilt XV* için tek fark, 499. sayfada “sorumlusuna” sözcüğünü satır sonunda bölen tiredir. Markdown’da sözcük bitişik yazılıdır.
- Yayımlanan konu başlığı sayısı ile PDF yer imi sayısı, Faiz Cilt 14 ve Kurumsal Tahkim Kuralları Cilt I dışındaki derlemelerde birebir aynıdır; bu ikisinde yer imi olmayan alt başlıklar da konu sayılmıştır.
- `yapi.py` dönüştürücü çıktısını konu başlıklarına göre parçalara böler; `python3 yapi.py --dogrula` parça dosyalarından yeniden kurulan başlık dizisini ve boşluksuz metni dönüştürücü çıktısıyla karşılaştırır, dizinlerle veri kümesinin tutarlılığını ve üretimin yinelenebilirliğini denetler (`log/yapi.log`).

Her dosyanın yoklama, dönüştürme ve doğrulama çıktısı `log/<ad>.log` içindedir.

## Bilinen sınırlar

- Paragraf sınırları sezgiseldir; doğrulama yalnız metnin eksiksizliğini ölçer.
- *Kira Hukuku V7*'de s. 1061 ve s. 4301 çevresinde 12 punto kalın olmayan bir bölüm var. Gövde metni başlık sanılmasın diye bu stil başlık sayılmadı. Bu yüzden düz satır olarak çıkan 4 kaynak satırı elle düzeltildi (`ek/Kira_Hukuku_Emsal_Kararlar_V7.satirlar.tsv`, `ek/Kira_Hukuku_Emsal_Kararlar_Cilt_II.satirlar.tsv`): `- Yargıtay 8. HD 2017/15084 K.:` → `#### Yargıtay 8. HD 2017/15084 K.`; `A. ARABULUCULUK ŞARTI SAĞLANMIŞ OLMAZ` → `### A. ARABULUCULUK ŞARTI SAĞLANMIŞ OLMAZ`; `B. ARABULUCULUK ŞARTI SAĞLANMIŞ OLUR` → `### B. ARABULUCULUK ŞARTI SAĞLANMIŞ OLUR`. Başlığa çevrilen satırlar konu başlığı ya da karar künyesi olarak işlenir; künyede baştaki liste tiresi ve sondaki iki nokta atılmıştır. Düzeltmeler `log/<ad>.log` içinde `=== yapi satirlar` altında, `log/yapi.log` içinde de yazılıdır. Sonunda dipnot numarası olduğu için başlık sayılmayan 256 künye de (`kentsel-donusum-c1`, `kentsel-donusum-c2`, `kentsel-donusum-c3`, `kentsel-donusum-c4`, `kentsel-donusum-c5`, `kentsel-donusum-c6`, `kentsel-donusum-c7`) `ek/<ad>.satirlar.tsv` ile karar başlığına çevrildi; dipnot numarası künyeden çıkarıldı, dipnotun metni gövdede durur.
- Metin Unicode NFC biçimine getirilir (dönüştürücü çıktısındaki birkaç ayrık harf+işaret çifti birleşik harf olur); doğrulama da NFC'den sonra karşılaştırır. Kaynaktaki küçük kusurlar olduğu gibi kalır (ör. Boşanma derlemesinde `#` ile başlayan iki gövde satırı).
- Başlıklar biçimine göre sınıflanır (konu, karar künyesi, yabancı mahkeme ve hakem kararlarında özgün metin/çeviri ara başlığı). Künye biçiminde olmayan 735 başlık satırı düz paragraf olarak yazıldı (653 tanesi Kurumsal Tahkim Cilt I derlemesinde). Sınıflayıcının kararsız kaldığı başlıklar `log/<ad>.log` içinde `=== yapi basliklar` altındadır; düzeltme `ek/<ad>.basliklar.tsv` (başlığın sınıfı) ya da `ek/<ad>.satirlar.tsv` (kaynak satırının kendisi) ile yapılır.
- Künyelerin yalnız %5,5'inde esas numarası vardır; 1.273 künyenin altında metin yoktur (çoğu art arda sıralanmış seri kararlardır; hangi komşu alıntıyı paylaştıklarını kaynak söylemez, metin kopyalanmamıştır). Kayıtların yaklaşık %22'si daha önce geçen bir alıntının yinelenmesidir; künye sayısı bağımsız karar sayısı değildir.
- Kişisel veriler (KVKK): 7.421 kayıtta 11.845 yer `...` olarak maskelendi (künye ve başlıklar hariç). Otomatik taramada gözden kaçan adlar olabilir. `id` ve `es` maskelemeden önceki metinden hesaplanır, kimlikler değişmez.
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
