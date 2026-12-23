#!/bin/sh
# Fetch the upstream corpora at the commits this repo was checked against.
# Needs git and git-lfs. Nothing fetched here is redistributed by this repo: see docs/sources.md.
# The Linear A repositories contain the locked documents, so they live outside the working tree
# (docs/protocol.md). Controls and reading material stay in sources/ (gitignored).
set -eu
root="$(cd "$(dirname "$0")/.." && pwd)/sources"
upstream="${DECIPHER_UPSTREAM:-$HOME/.local/share/decipher/upstream}"
mkdir -p "$upstream" "$root/controls/damos" "$root/controls/neurodecipher"

fetch() { # name url commit
  dir="$upstream/$1"
  [ -d "$dir/.git" ] || git clone --quiet "$2" "$dir"
  git -C "$dir" fetch --quiet origin "$3"
  git -C "$dir" checkout --quiet "$3"
}
fetch kaphtor https://github.com/plasma-ai/kaphtor.git 0989ae954fce9b8008ed6d0428943d53c4df04af
fetch lineara.xyz https://github.com/mwenge/lineara.xyz.git 9c81beba669a4ffec3f5b29d4e7748d02c060eff
fetch pyaegean https://github.com/ryanpavlicek/pyaegean.git 6152f90b16e4abbc591566fe3a6474dfed3ce59b

damos="$root/controls/damos/damos-corpus.json"
[ -f "$damos" ] || curl -sSL -o "$damos" \
  https://github.com/ryanpavlicek/pyaegean/releases/download/damos-corpus-v2/damos-corpus.json
echo "eab9ccdfc4324b62f015bccd5e3f917f256cab8c058840842127eadecfbca2d2  $damos" | shasum -a 256 -c -

for f in uga-heb.no_spe.cog linear_b-greek.cog linear_b-greek.names.cog; do
  [ -f "$root/controls/neurodecipher/$f" ] || curl -sSL -o "$root/controls/neurodecipher/$f" \
    "https://raw.githubusercontent.com/j-luo93/NeuroDecipher/480bad2487820e3737fecfdd108214efa769e34b/data/$f"
done
