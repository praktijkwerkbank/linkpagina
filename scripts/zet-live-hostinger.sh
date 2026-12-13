#!/bin/bash
# Linkpagina van Praktijkwerkbank: zet de gebouwde linkpagina live bij Hostinger (TUS-upload).
# De drie waarden komen uit de Hostinger-tool hosting_generateUploadURLV1 (zes uur geldig).
# Gebruik:  UPLOAD_URL=... AUTH=... REST=... bash zet-live-hostinger.sh pad/naar/projectmap
# Uploadt alleen de map van de linkpagina (de naam uit het adres in links.json). De rest van de site blijft zoals hij is.
set -u
PROJECT="${1:?Geef de projectmap mee (de map met links.json)}"
: "${UPLOAD_URL:?}" "${AUTH:?}" "${REST:?}"
# Bron (de uitvoermap) en de mapnaam op de server komen uit links.json.
UIT=$(python3 - "$PROJECT" <<'PY'
import json, sys
from pathlib import Path
from urllib.parse import urlparse
basis = Path(sys.argv[1]).resolve()
c = json.loads((basis / "links.json").read_text(encoding="utf-8"))
naam = urlparse(c["adres"]).path.strip("/").split("/")[-1]
bron = (basis / c["uitvoer"]).resolve() if c.get("uitvoer") else basis / "site" / (naam or "links")
print(naam or ".")
print(bron)
PY
) || exit 1
NAAM=$(printf '%s\n' "$UIT" | sed -n 1p)
BRON=$(printf '%s\n' "$UIT" | sed -n 2p)
[ -f "$BRON/index.html" ] || { echo "Geen gebouwde pagina in $BRON. Draai eerst bouw.py."; exit 1; }
cd "$BRON" || exit 1
fout=0
while IFS= read -r f; do
  f="${f#./}"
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
done < <(find . -type f ! -name ".DS_Store" | sort)
[ "$fout" = "0" ] && echo "Alles geupload." || { echo "Niet alles is gelukt, zie de regels hierboven."; exit 1; }
