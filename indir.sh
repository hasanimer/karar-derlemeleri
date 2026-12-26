#!/usr/bin/env bash
# kullanım: indir.sh  — indir.tsv içindeki (ad, Drive kimliği) çiftlerini pdf/ altına indirir; inmeyen varsa çıkış kodu 1
cd "$(dirname "$0")" || exit 1
mkdir -p pdf
hata=0
while IFS=$'\t' read -r n id || [[ -n "$n" ]]; do
  [[ -n "$n" ]] || continue
  out="pdf/$n.pdf"
  [[ -s "$out" ]] && head -c 5 "$out" | grep -q '%PDF-' && { echo "VAR  $n"; continue; }
  tmp="$out.tmp"   # yarım inen dosya sonraki çalıştırmada "VAR" sayılmasın
  if curl -sL --retry 3 -A "Mozilla/5.0" -o "$tmp" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" </dev/null \
     && head -c 5 "$tmp" | grep -q '%PDF-' && mv "$tmp" "$out"; then echo "OK   $n $(du -h "$out" | cut -f1)"
  else echo "HATA $n ($(head -c 80 "$tmp" 2>/dev/null | tr -d '\0\n'))"; rm -f "$tmp"; hata=$((hata + 1)); fi
done < indir.tsv
echo "BITTI ($hata hata)"
[[ $hata -eq 0 ]]
