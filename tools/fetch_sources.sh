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

# Word lists of living languages (decoys) and a second solved accounting corpus (control).
get() { # file url sha256
  mkdir -p "$(dirname "$1")"
  [ -f "$1" ] || curl -sSL -o "$1" "$2"
  echo "$3  $1" | shasum -a 256 -c -
}
nelex=https://raw.githubusercontent.com/lexibank/northeuralex/e9a8119f25cf6078299132d8c4e7db338d46ff23/cldf
get "$root/lexica/northeuralex/forms.csv" "$nelex/forms.csv" 30601828761662c5bf8a3f1e4d8f07aa7de485a48ce2e165dd5e8f4017f21565
get "$root/lexica/northeuralex/languages.csv" "$nelex/languages.csv" 47f2b7190b3ebe5d978805474a65c7b63707190eb1a2ac400234a64cb7c20df0
get "$root/lexica/northeuralex/parameters.csv" "$nelex/parameters.csv" b32bacf932a08b511e762d0fb14093314cb43d791626737a53a90f8a7213206b
asjp=https://raw.githubusercontent.com/lexibank/asjp/cf4bf0d13c95256b1b48f440d07c5c098500a770/cldf
get "$root/lexica/asjp/forms.csv" "$asjp/forms.csv" 4ee30b771a2cba59e7e904587f7f60dc3d823824a7b9aae9dd6f73a960139321
get "$root/lexica/asjp/languages.csv" "$asjp/languages.csv" 647174df2eb812eff370355b02b6843d76bfb2b082147bc263e5ccd4cc628be5
get "$root/lexica/asjp/parameters.csv" "$asjp/parameters.csv" 2ed306c24552ea61e48ad6dc067859d8b70029abfc1d36668246214a5a1183ec
# stored with git-lfs upstream, so the media host and not the raw host
get "$root/controls/cdli/cdliatf_unblocked.atf" \
  https://media.githubusercontent.com/media/cdli-gh/data/d66b12b065af39a57d640576b4c7e098db5dac7f/cdliatf_unblocked.atf \
  2896ec253767fa07fcaa5424af6fc25d6a047dc30b99c95f99d57ce75384d836
