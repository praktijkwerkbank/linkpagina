#!/bin/bash
# Linkpagina van Praktijkwerkbank: zet de gebouwde linkpagina live bij Hostinger (TUS-upload).
# De drie waarden komen uit de Hostinger-tool hosting_generateUploadURLV1 (zes uur geldig).
# Gebruik:  UPLOAD_URL=... AUTH=... REST=... bash zet-live-hostinger.sh pad/naar/projectmap
# Uploadt alleen de bestanden die bouw.py maakte, naar de map uit het adres in links.json.
# Staat er in het adres geen map, dan stopt het script: dan zou het de homepage overschrijven.
# Alleen voor een eigen, leeg subdomein (links.jouwpraktijk.nl) mag --subdomein achter de projectmap,
# na een ja van de gebruiker en met een uploadadres dat voor dat subdomein zelf is opgevraagd.
set -u
PROJECT="${1:?Geef de projectmap mee (de map met links.json)}"
VLAG="${2:-}"
[ -z "$VLAG" ] || [ "$VLAG" = "--subdomein" ] || { echo "Onbekende optie: $VLAG"; exit 1; }
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 1
: "${UPLOAD_URL:?}" "${AUTH:?}" "${REST:?}"
# Soort domein, map op de server en bron (de uitvoermap) komen uit links.json, via bouw.py.
UIT=$(python3 -B "$HIER/bouw.py" --waarheen "$PROJECT") || exit 1
SOORT=$(printf '%s\n' "$UIT" | sed -n 1p | tr -d '\r')
NAAM=$(printf '%s\n' "$UIT" | sed -n 2p | tr -d '\r')
BRON=$(printf '%s\n' "$UIT" | sed -n 3p | tr -d '\r')
if [ -z "$SOORT" ] || [ -z "$NAAM" ] || [ -z "$BRON" ]; then echo "Ik kan links.json niet goed lezen. Er is niets geupload."; exit 1; fi
if [ "$NAAM" = "." ]; then
  if [ "$SOORT" != "subdomein" ]; then
    echo "STOP, er is niets geupload. Het adres in links.json heeft geen map, dus dit zou de homepage van de site overschrijven."
    echo "Zet er een map achter, bijvoorbeeld /links/, en bouw opnieuw."
    exit 1
  fi
  if [ "$VLAG" != "--subdomein" ]; then
    echo "STOP, er is niets geupload. Het adres is een subdomein zonder map: de pagina komt dan in de hoofdmap en vervangt wat daar staat."
    echo "Vraag de gebruiker of dit subdomein leeg is en alleen voor de linkpagina is. Pas na een ja: zelfde opdracht met --subdomein erachter."
    exit 1
  fi
elif [ -n "$VLAG" ]; then
  echo "STOP, er is niets geupload. --subdomein hoort alleen bij een adres zonder map; dit adres gaat naar $NAAM."
  exit 1
fi
LIJST="$BRON/.linkpagina-uitvoer"
if [ ! -f "$BRON/index.html" ] || [ ! -f "$LIJST" ]; then echo "Geen pagina van bouw.py in $BRON. Draai eerst bouw.py (opnieuw)."; exit 1; fi
cd "$BRON" || exit 1
fout=0
while IFS= read -r f; do
  case "$f" in ""|"#"*) continue;; esac
  [ -f "$f" ] || { echo "Ontbreekt: $f"; fout=1; continue; }
  doel="$f"; [ "$NAAM" = "." ] || doel="$NAAM/$f"
  grootte=$(stat -f%z "$f" 2>/dev/null || stat -c%s "$f")
  a=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$UPLOAD_URL/$doel?override=true" \
    -H "X-Auth: $AUTH" -H "X-Auth-Rest: $REST" -H "Tus-Resumable: 1.0.0" \
    -H "Upload-Length: $grootte" -H "Upload-Offset: 0")
  b=$(curl -s -o /dev/null -w "%{http_code}" -X PATCH "$UPLOAD_URL/$doel?override=true" \
    -H "X-Auth: $AUTH" -H "X-Auth-Rest: $REST" -H "Tus-Resumable: 1.0.0" \
    -H "Content-Type: application/offset+octet-stream" -H "Upload-Offset: 0" --data-binary "@$f")
  echo "$a $b  $doel ($grootte bytes)"
  [ "$a" = "201" ] && [ "$b" = "204" ] || fout=1
done < "$LIJST"
[ "$fout" = "0" ] && echo "Alles geupload." || { echo "Niet alles is gelukt, zie de regels hierboven."; exit 1; }
