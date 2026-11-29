# Bedesten eşleştirme ilerlemesi

Makine okunur hâli: `ilerleme.json`. **Kesin bağlantı** (`mrfg_id` yöntemi): künyenin mahkemesi, dairesi ve karar yılı/numarası yerel aday dizininde tek bir kararla birebir tuttu, künyede yazıyorsa esas/tarih de tuttu, alıntı tam metinde geçti; bağlantının kimliği veri setinin `document_id` değeridir ve tek tek Bedesten'de kontrol edilmemiştir. Diğer yöntemlerde kimlik resmî Bedesten araması, YargıPro ya da teyitli malpraktis deposundan gelir (`match_method`, `source_dataset`). **Bedesten'de kontrol edilen**: her partiden rastgele 20 bağlantının Bedesten `getDocumentContent` ile canlı kontrolü (`verified_at` yalnız bunlarda doludur).

| | sayı |
|---|---:|
| Toplam künye | 173,163 |
| İşlenen | 173,163 (%100.0) |
| Toplam Bedesten bağlantısı (`kesin`) | 156,417 (%90.33) |
| — `mrfg_id` (HF Bedesten eşleşmesi) | 149,503 |
| — `malpraktis_repo_sync` (teyitli malpraktis reposu) | 6,395 |
| — `bedesten_arama` (resmî arama) | 372 |
| — `bedesten_arama` (YargıPro `ictihat_ara`, 2024 ve öncesi) | 147 |
| Bedesten'de kontrol edilen (örnek) | 6,722 (tutar 6722) |
| Olası (bağlantı yok) | 4,743 |
| Eşleşmeyen | 10,933 |
| Birden çok aday | 152 |
| Hatalı/eksik künye | 49 |
| Kapsam dışı (AYM, yabancı, Uyuşmazlık, ilk derece) | 869 |

## Nedenler

| neden | sayı |
|---|---:|
| 2_aday | 152 |
| alinti_kismen_uyuyor | 7 |
| alinti_yok | 1,171 |
| esas_veya_tarih_uyusmuyor | 399 |
| hatali_kunye | 49 |
| kapsam_disi | 869 |
| kisa_alinti | 16 |
| metin_numarasi_farkli | 194 |
| metinde_karar_no_yok | 3,355 |
| veri_setinde_anahtar_yok | 10,534 |

## Mahkeme türüne göre (bağlantılı / işlenen)

| tür | bağlantılı |
|---|---:|
| aym | 0 / 690 (%0.0) |
| bam | 24,315 / 33,600 (%72.4) |
| danistay | 3,253 / 3,464 (%93.9) |
| ilk-derece | 0 / 4 (%0.0) |
| uyusmazlik | 0 / 30 (%0.0) |
| yabanci | 0 / 145 (%0.0) |
| yargitay | 128,849 / 135,230 (%95.3) |

## Derlemeye göre (bağlantılı / işlenen)

| derleme | bağlantılı |
|---|---:|
| adi-ortaklik | 2,265 / 2,421 (%93.6) |
| arabuluculuk-c1 | 91 / 120 (%75.8) |
| arabuluculuk-c2 | 1,086 / 2,382 (%45.6) |
| arabuluculuk-c3 | 439 / 978 (%44.9) |
| arabuluculuk-c4 | 81 / 97 (%83.5) |
| arabuluculuk-c5 | 34 / 67 (%50.7) |
| arabuluculuk-c6 | 1 / 8 (%12.5) |
| arabuluculuk-c7 | 2 / 4 (%50.0) |
| arabuluculuk-c8 | 5 / 7 (%71.4) |
| arsa-payi | 7,284 / 7,955 (%91.6) |
| arsa-payi-ilk | 39 / 72 (%54.2) |
| borclar-genel | 3,453 / 3,752 (%92.0) |
| bosanma | 26,574 / 27,137 (%97.9) |
| cisg | 20 / 22 (%90.9) |
| ecrimisil | 3,302 / 3,396 (%97.2) |
| el-atma | 6,038 / 6,290 (%96.0) |
| fidic | 15 / 103 (%14.6) |
| is-hukuku | 207 / 315 (%65.7) |
| ispat | 6,497 / 8,090 (%80.3) |
| istihkak | 3,054 / 3,194 (%95.6) |
| itiraz | 9,109 / 11,158 (%81.6) |
| kadastro | 316 / 389 (%81.2) |
| kamulastirma | 194 / 254 (%76.4) |
| kat-mulkiyeti | 5,617 / 5,711 (%98.4) |
| kira | 13,971 / 14,949 (%93.5) |
| mal-rejimi | 3,694 / 3,757 (%98.3) |
| malpraktis | 6,395 / 6,750 (%94.7) |
| menfi-tespit | 10,429 / 13,526 (%77.1) |
| miras | 7,289 / 7,713 (%94.5) |
| muris-muvazaasi | 45 / 89 (%50.6) |
| nafaka | 3,850 / 4,008 (%96.1) |
| ortakligin-giderilmesi | 3,135 / 3,166 (%99.0) |
| sikayet | 9,214 / 9,903 (%93.0) |
| sinirli-ayni-haklar | 5,231 / 5,661 (%92.4) |
| tahkim | 5,490 / 6,536 (%84.0) |
| tanima-tenfiz | 2,476 / 2,734 (%90.6) |
| tapu-tescil | 352 / 455 (%77.4) |
| tasarrufun-iptali | 8,478 / 9,071 (%93.5) |
| temel-ilkeler | 328 / 469 (%69.9) |
| trafik | 180 / 263 (%68.4) |
| yukleniciden-satin-alan | 137 / 191 (%71.7) |

Son checkpoint: 41 derleme tamamlandı (2026-11-29T08:13:30); 156,270 kesin Bedesten bağlantısı uygulandı  
Son commit: -  
Son push: -
