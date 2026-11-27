#!/bin/sh
# Scout writes every place in tools/places.tsv that has no content yet. Re-running continues where it stopped.
cd "$(dirname "$0")/.." || exit 1
while IFS='|' read -r id name note; do
  [ -f "content/$id.json" ] && continue
  echo "=== $id"
  python3 tools/write_with_scout.py "$id" "$name" "$note" 2>&1 < /dev/null | grep -E "^attempt|WRITTEN|written by|Error|Traceback" 
done < tools/places.tsv
echo "=== finished; missing:"; while IFS='|' read -r id name note; do [ -f "content/$id.json" ] || echo "$id"; done < tools/places.tsv
