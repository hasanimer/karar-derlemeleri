#!/usr/bin/env bash
# kullanım: cevir.sh <pdf>  — bir derlemeyi yoklar, dönüştürür, doğrular; çıktı ara/<ad>/, günlük log/<ad>.log (ardından: python3 yapi.py)
# ek/<ad>.args varsa içindeki seçenekler probe ve convert'e eklenir
# gerekenler: bash, uv, pdftotext (poppler) ve pdf2md.py (yolu PDF2MD ile verilebilir)
cd "$(dirname "$0")" || exit 1
P="${PDF2MD:-$HOME/.claude/skills/pdf-md/scripts/pdf2md.py}"
f="$1"
[[ -n "$f" ]] || { echo "kullanım: ./cevir.sh pdf/<ad>.pdf" >&2; exit 2; }
[[ -s "$f" ]] || { echo "HATA: PDF yok: $f" >&2; exit 1; }
[[ -f "$P" ]] || { echo "HATA: pdf2md.py yok: $P (PDF2MD değişkeniyle verin)" >&2; exit 1; }
command -v uv >/dev/null || { echo "HATA: uv kurulu değil" >&2; exit 1; }
n="$(basename "$f")"; n="${n%.*}"; mkdir -p log ara
extra=(); [[ -f "ek/$n.args" ]] && read -r -d '' -a extra < "ek/$n.args"
{
  first=$(uv run -q "$P" probe "$f" | sed -nE 's/^Yer imi.*ilki s\. ([0-9]+):.*/\1/p'); first=${first:-1}
  uv run -q "$P" probe "$f" --start-page "$first" ${extra[@]+"${extra[@]}"}
  echo "=== convert (start-page $first ${extra[*]})"
  uv run -q "$P" convert "$f" "ara/$n" --start-page "$first" --strip-colon ${extra[@]+"${extra[@]}"}
  durum=$?
  if [[ $durum -eq 0 ]]; then   # dönüştürme bittiyse doğrula; bitmediyse eski çıktı doğrulanmış sayılmasın
    echo "=== verify"
    uv run -q "$P" verify "ara/$n/$n.md" "$f" --show 12
    durum=$?
  fi
  echo "=== exit $durum"
} > "log/$n.log" 2>&1
sonuc="$(grep -E '^Sonuç:' "log/$n.log" | cut -c1-80)"
[[ -n "$sonuc" ]] || { echo "HATA $n: dönüştürme bitmedi; ayrıntı log/$n.log" >&2; exit 1; }
echo "$n: $sonuc"
[[ $durum -eq 0 ]] || { echo "HATA $n: doğrulama geçmedi (çıkış $durum); ayrıntı log/$n.log" >&2; exit 1; }
