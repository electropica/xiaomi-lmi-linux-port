#!/bin/sh
# Prépare une source expérimentale uniquement ; ne compile ni n'installe.
set -eu
[ "$#" -eq 2 ] || { echo "Usage: $0 snapshot-48.0.1.tar.xz destination" >&2; exit 2; }
archive=$(realpath "$1")
dest=$2
kit=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
printf '%s  %s\n' 393176859a20b7d235dfc303031ba20c686441106988dc911dd91b7b6d66e1fd "$archive" | sha256sum -c -
[ ! -e "$dest" ] || { echo "Destination déjà présente : $dest" >&2; exit 1; }
mkdir -p "$dest"
tar -xJf "$archive" -C "$dest" --strip-components=1
patch --dry-run --batch --fuzz=0 -p1 -d "$dest" < "$kit/snapshot-48.0.1-lmi-candidate.patch"
patch --batch --fuzz=0 -p1 -d "$dest" < "$kit/snapshot-48.0.1-lmi-candidate.patch"
echo SNAPSHOT_LMI_SOURCE_PREPARED_NOT_BUILT_NOT_INSTALLED
