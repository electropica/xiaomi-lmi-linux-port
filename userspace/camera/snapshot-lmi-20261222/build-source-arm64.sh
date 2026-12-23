#!/usr/bin/env bash
# Build expérimental en environnement ARM64 isolé, pas sur le téléphone.
# Aucun sudo, paquet installé ni service redémarré.
set -euo pipefail
export LC_ALL=C
export CARGO_NET_OFFLINE=true
[[ -z ${CARGO_ENCODED_RUSTFLAGS:-} ]] || { echo 'CARGO_ENCODED_RUSTFLAGS masquerait RUSTFLAGS; vérifier cet environnement.' >&2; exit 2; }
export RUSTFLAGS="${RUSTFLAGS:-} -D warnings"
if [[ $# != 2 ]]; then
  printf 'Usage: %s source-préparée dossier-neuf-de-build\n' "$0" >&2
  exit 2
fi
src=$(realpath -- "$1")
[[ -f "$src/meson.build" && -f "$src/Cargo.lock" && -d "$src/vendor" ]] || exit 2
mkdir -- "$2"
work=$(realpath -- "$2")
cd -- "$src"
# Modifier --cross-file dans une recette distincte, pas à l'aveugle.
[[ $(uname -m) == aarch64 ]] || { echo 'Utiliser un environnement de build aarch64 natif/émulé.' >&2; exit 2; }
meson setup "$work/build" "$src" --prefix=/usr -Dprofile=development -Dportal=true -Dx11=disabled 2>&1 | tee "$work/01-meson.log"
# Meson lance Cargo depuis son propre dossier de build avec un CARGO_HOME
# dédié : la configuration .cargo de la source ne sera pas recherchée.
mkdir -p "$work/build/cargo-home"
printf '[source.crates-io]\nreplace-with = "vendored-sources"\n\n[source.vendored-sources]\ndirectory = "%s/vendor"\n' "$src" > "$work/build/cargo-home/config.toml"
meson compile -C "$work/build" -j 2 2>&1 | tee "$work/02-construction.log"
meson test -C "$work/build" --verbose --print-errorlogs --no-rebuild --num-processes 1 --timeout-multiplier 6 2>&1 | tee "$work/03-meson-tests.log"
cargo test --workspace --locked --offline --features portal --target-dir "$work/build/src" 2>&1 | tee "$work/04-cargo-tests.log"
grep -Eq 'test result: ok\. [1-9][0-9]* passed' "$work/04-cargo-tests.log" ||
  { echo 'Aucun test Rust exécuté et réussi : ne pas qualifier.' >&2; exit 1; }
if grep -Ein '(^|[[:space:]])(warning|error)(\[[^]]+\])?:|(^|[[:space:]])[1-9][0-9]* ignored' "$work/"0[1-4]-*.log; then
  echo 'Diagnostic ou test ignoré : ne pas qualifier.' >&2; exit 1
fi
DESTDIR="$work/staging" meson install -C "$work/build" --no-rebuild 2>&1 | tee "$work/05-staging.log"
if grep -Ein '(^|[[:space:]])(warning|error)(\[[^]]+\])?:' "$work/05-staging.log"; then
  echo 'Diagnostic à l’installation isolée : ne pas qualifier.' >&2; exit 1
fi
printf 'Résultat isolé dans %s/staging (pas d’installation sur le système).\n' "$work"
