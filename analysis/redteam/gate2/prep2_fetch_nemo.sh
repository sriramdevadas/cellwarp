#!/bin/bash
# Gate 2, ruling 1: fetch the NeMO Great_Ape_MTG_Analysis publication release (all five Jorstad species'
# matrices and metadata, the authors' ortholog table, UMAP coordinates) into data/redteam_gate2/nemo/
# (gitignored), resumably, keeping each response's HTTP headers, then record md5s.
# Usage (repo root):  bash analysis/redteam/gate2/prep2_fetch_nemo.sh
set -u
BASE=https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis
DEST=data/redteam_gate2/nemo
mkdir -p "$DEST" && cd "$DEST" || exit 1
FILES="human_mat.RDS gorilla_mat.RDS chimp_mat.RDS rhesus_mat.RDS marmoset_mat.RDS human_meta.RDS chimp_meta.RDS
gorilla_meta.RDS rhesus_meta.RDS marmoset_meta.RDS orthologous_genes.RDS README NHP_MTG.csv Human_Donors_By_Dataset.csv
human_all_umap_coords_2d.RDS chimp_all_umap_coords_2d.RDS gorilla_all_umap_coords_2d.RDS rhesus_all_umap_coords_2d.RDS
marmoset_all_umap_coords_2d.RDS"
curl -sS -m 60 "$BASE/" -o listing.html
for f in $FILES; do
  curl -fsSL --retry 8 --retry-delay 10 -C - -D "$f.headers" -o "$f" "$BASE/$f" && echo "done $f $(stat -f %z "$f")" || echo "FAILED $f"
done
md5 -r $FILES > md5.txt
