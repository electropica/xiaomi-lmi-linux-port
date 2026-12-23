#!/bin/sh
# Prépare une copie de la source Debian ; ne construit ni n'installe.
set -eu
[ "$#" -eq 2 ] || { echo "Usage: $0 source-debian-0.4.0-7 destination" >&2; exit 2; }
base=$(realpath "$1")
dest=$2
kit=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
[ ! -e "$dest" ] || { echo "Destination déjà présente : $dest" >&2; exit 1; }
(cd "$base" && sha256sum -c "$kit/source-sha256.txt")
patch --dry-run --batch --fuzz=0 -p1 -d "$base" < "$kit/libcamera-0.4.0-7-lmi-stop.patch"
cp -a "$base" "$dest"
patch --batch --fuzz=0 -p1 -d "$dest" < "$kit/libcamera-0.4.0-7-lmi-stop.patch"
echo LIBCAMERA_SOURCE_PREPARED_NOT_BUILT_NOT_INSTALLED
