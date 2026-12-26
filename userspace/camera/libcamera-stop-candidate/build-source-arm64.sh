#!/bin/bash
# Build expérimental isolé ; n'installe ni paquet ni fichier sur le téléphone.
set -euo pipefail
[[ $# == 2 ]] || { echo "Usage: $0 source-préparée dossier-neuf" >&2; exit 2; }
[[ $(uname -m) == aarch64 ]] || { echo 'Environnement aarch64 requis' >&2; exit 1; }
src=$(realpath "$1")
dest=$2
kit=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
[[ -f "$src/debian/control" && ! -e "$dest" ]] || { echo 'Source absente ou destination existante' >&2; exit 1; }
mkdir -p "$dest/source"
dest=$(realpath "$dest")
cp -a "$src/." "$dest/source/"
python3 - "$dest/source" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
p = root/'debian/changelog'
s = p.read_text()
assert s.startswith('libcamera (0.4.0-7)')
p.write_text('libcamera (0.4.0-7+lmi4stop1~exp1) trixie; urgency=medium\n\n'
             '  * Experimental lmi camera stop handling.\n\n'
             ' -- Local build <local@localhost>  Mon, 21 Dec 2026 12:00:00 +0000\n\n' + s)
p = root/'debian/rules'
s = p.read_text()
old = 'export DEB_CXXFLAGS_MAINT_APPEND = -Wno-error'
assert s.count(old) == 1
p.write_text(s.replace(old, 'export DEB_CXXFLAGS_MAINT_APPEND = -Werror', 1))
p = root/'debian/rules'
s = p.read_text()
old = '\t\t-Dgstreamer=enabled \\\n'
new = '\t\t-Ddocumentation=disabled \\\n' + old
assert s.count(old) == 1
p.write_text(s.replace(old, new, 1))
p = root/'debian/control'
s = p.read_text()
old = 'Depends: libcamera0.4 (= ${binary:Version}),\n         ${misc:Depends},\n         ${shlibs:Depends}'
new = 'Depends: libcamera0.4 (= ${binary:Version}),\n         ${misc:Depends}'
assert s.count(old) == 1
p.write_text(s.replace(old, new, 1))
PY
export DEB_BUILD_OPTIONS='parallel=2 nodoc'
export DEB_BUILD_PROFILES='nodoc pkg.libcamera.nosdl pkg.libcamera.notrace'
cd "$dest/source"
dpkg-checkbuilddeps
dpkg-buildpackage -B -uc -us -j2 2>&1 | tee "$dest/build.log"
meson test -C obj-aarch64-linux-gnu --no-rebuild --print-errorlogs message 2>&1 | tee "$dest/message-test.log"
grep -Eq '(^|[[:space:]])(libcamera:)?message[[:space:]].*OK' "$dest/message-test.log"
if grep -Ein '(^|[[:space:]])(warning|error)(\[[^]]+\])?:|(^|: )warning:' "$dest/build.log" "$dest/message-test.log"; then
    echo WARNING_OR_ERROR_DETECTED >&2
    exit 1
fi
for name in libcamera0.4 libcamera-ipa gstreamer1.0-libcamera libcamera-v4l2 libcamera-tools python3-libcamera; do
    file="$dest/${name}_0.4.0-7+lmi4stop1~exp1_arm64.deb"
    test -f "$file"
    printf '%s: ' "$name"
    dpkg-deb -f "$file" Depends
done | tee "$dest/dependencies.txt"
diff -u "$kit/reference-dependencies.txt" "$dest/dependencies.txt" || { echo DEPENDENCIES_DIFFER_FROM_REFERENCE >&2; exit 1; }
echo PACKAGE_DEPENDENCIES_MATCH_REFERENCE
sha256sum "$dest/libcamera0.4_0.4.0-7+lmi4stop1~exp1_arm64.deb" "$dest/libcamera-ipa_0.4.0-7+lmi4stop1~exp1_arm64.deb"
echo LIBCAMERA_BUILT_NOT_INSTALLED_NOT_RUNTIME_TESTED
