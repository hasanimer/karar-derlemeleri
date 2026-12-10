# Bedesten eşleştirme ilerlemesi

Makine okunur hâli: `ilerleme.json`. **Bağlantılı (mrfg_id)**: künyenin mahkemesi, dairesi ve karar yılı/numarası yerel aday dizininde tek bir kararla birebir tuttu, künyede yazıyorsa esas/tarih de tuttu, alıntı tam metinde geçti; bağlantının kimliği veri setinin `document_id` değeridir ve tek tek Bedesten'de kontrol edilmemiştir. **Bedesten'de kontrol edilen**: her partiden rastgele 20 bağlantının Bedesten `getDocumentContent` ile canlı kontrolü (`verified_at` yalnız bunlarda doludur).

| | sayı |
|---|---:|
| Toplam künye | 233,108 |
| İşlenen | 233,108 (%100.0) |
| Bağlantılı (mrfg_id) | 208,303 |
| Bedesten'de kontrol edilen (örnek) | 6,853 (tutar 6853) |
| Olası (bağlantı yok) | 7,167 |
| Eşleşmeyen | 15,911 |
| Birden çok aday | 180 |
| Hatalı/eksik künye | 60 |
| Kapsam dışı (AYM, yabancı, Uyuşmazlık, ilk derece) | 1,487 |

## Nedenler

| neden | sayı |
|---|---:|
| 2_aday | 180 |
| alinti_kismen_uyuyor | 7 |
| alinti_yok | 1,171 |
| esas_veya_tarih_uyusmuyor | 1,441 |
| hatali_kunye | 60 |
| kapsam_disi | 1,487 |
| kisa_alinti | 17 |
| metin_numarasi_farkli | 310 |
| metinde_karar_no_yok | 5,662 |
| veri_setinde_anahtar_yok | 14,470 |

## Mahkeme türüne göre (bağlantılı / işlenen)

| tür | bağlantılı |
|---|---:|
| aym | 0 / 1,166 (%0.0) |
| bam | 33,796 / 48,197 (%70.1) |
| danistay | 11,105 / 12,329 (%90.1) |
| ilk-derece | 0 / 4 (%0.0) |
| uyusmazlik | 0 / 64 (%0.0) |
| yabanci | 0 / 253 (%0.0) |
| yargitay | 163,402 / 171,095 (%95.5) |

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
| eser | 4,295 / 4,947 (%86.8) |
| faiz-c1 | 2,698 / 3,072 (%87.8) |
| faiz-c10 | 377 / 413 (%91.3) |
| faiz-c11 | 1,175 / 1,537 (%76.4) |
| faiz-c12 | 1,455 / 1,617 (%90.0) |
| faiz-c13 | 1,108 / 1,235 (%89.7) |
| faiz-c14 | 256 / 374 (%68.4) |
| faiz-c2 | 1,882 / 2,096 (%89.8) |
| faiz-c3 | 1,811 / 2,099 (%86.3) |
| faiz-c4 | 1,105 / 1,239 (%89.2) |
| faiz-c5 | 159 / 182 (%87.4) |
| faiz-c6 | 876 / 1,129 (%77.6) |
| faiz-c7 | 1,212 / 1,281 (%94.6) |
| faiz-c8 | 523 / 528 (%99.1) |
| faiz-c9 | 119 / 126 (%94.4) |
| fidic | 15 / 103 (%14.6) |
| ihtar-c1 | 839 / 967 (%86.8) |
| ihtar-c2 | 1,076 / 1,200 (%89.7) |
| ihtar-c3 | 623 / 664 (%93.8) |
| ihtar-c4 | 1,406 / 1,681 (%83.6) |
| ihtar-c5 | 539 / 679 (%79.4) |
| ihtiyari-arabuluculuk | 732 / 978 (%74.8) |
| imar-ihya-c1 | 418 / 450 (%92.9) |
| imar-ihya-c2 | 1,175 / 1,244 (%94.5) |
| imar-ihya-c3 | 1,152 / 1,241 (%92.8) |
| imar-ihya-c4 | 556 / 578 (%96.2) |
| imar-ihya-c5 | 2,833 / 3,008 (%94.2) |
| imar-para-cezasi | 3,643 / 4,198 (%86.8) |
| imar-plani | 5,311 / 6,019 (%88.2) |
| is-hukuku | 207 / 315 (%65.7) |
| ispat | 6,497 / 8,090 (%80.3) |
| isticvap | 945 / 1,046 (%90.3) |
| istihkak | 3,054 / 3,194 (%95.6) |
| itiraz | 9,109 / 11,158 (%81.6) |
| kadastro | 316 / 389 (%81.2) |
| kambiyo | 5,420 / 6,667 (%81.3) |
| kamulastirma | 194 / 254 (%76.4) |
| kat-mulkiyeti | 5,617 / 5,711 (%98.4) |
| kira | 13,971 / 14,949 (%93.5) |
| kira-tespit-vekalet | 392 / 456 (%86.0) |
| mal-rejimi | 2,487 / 2,570 (%96.8) |
| malpraktis | 6,395 / 6,750 (%94.7) |
| menfi-tespit | 10,429 / 13,526 (%77.1) |
| miras | 7,289 / 7,713 (%94.5) |
| muris-muvazaasi | 45 / 89 (%50.6) |
| muspet-menfi-zarar | 1,008 / 1,175 (%85.8) |
| nafaka | 3,850 / 4,008 (%96.1) |
| ortakligin-giderilmesi | 3,135 / 3,166 (%99.0) |
| sikayet | 9,214 / 9,903 (%93.0) |
| sinirli-ayni-haklar | 5,231 / 5,661 (%92.4) |
| tahkim | 5,490 / 6,536 (%84.0) |
| tanima-tenfiz | 2,476 / 2,734 (%90.6) |
| tapu-tescil | 352 / 455 (%77.4) |
| tasarrufun-iptali | 8,478 / 9,071 (%93.5) |
| tasinir-satis | 2,739 / 3,260 (%84.0) |
| temel-ilkeler | 328 / 469 (%69.9) |
| trafik | 180 / 263 (%68.4) |
| yemin-delili | 3,235 / 3,746 (%86.4) |
| yukleniciden-satin-alan | 137 / 191 (%71.7) |

Son checkpoint: parti 25 (240001-250000) 2026-12-10T18:56:44  
Son commit: 243a9a67 Bedesten: batch 24 — 6,809 processed, 5,916 linked (mrfg_id), 20 Bedesten-checked  
Son push: -
