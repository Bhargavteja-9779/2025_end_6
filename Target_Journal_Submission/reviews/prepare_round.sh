#!/usr/bin/env bash
# Usage: bash reviews/prepare_round.sh NN  — export the current manuscript for reviewer NN and back up its sources.
set -euo pipefail
NN=$1; R=$(cd "$(dirname "$0")" && pwd); M=$R/../manuscript
mkdir -p "$R/exports" "$R/backups/v$NN"
{ echo "<!-- Manuscript export for internal review round $NN; generated $(date -u +%F) from manuscript.md and supplementary_material.md -->"
  cat "$M/manuscript.md"; echo; echo; echo "# ===== SUPPLEMENTARY MATERIAL ====="; cat "$M/supplementary_material.md"; } > "$R/exports/manuscript_v$NN.md"
cp "$M"/manuscript_template.md "$M"/supplement_notes_template.md "$M"/highlights_template.md "$M"/manuscript.md "$M"/supplementary_material.md "$M"/highlights.md "$R/backups/v$NN/"
cp "$M"/manuscript.pdf "$R/backups/v$NN/" 2>/dev/null || true
echo "exported $(wc -w < "$R/exports/manuscript_v$NN.md") words; backup $(ls "$R/backups/v$NN" | wc -l) files"
