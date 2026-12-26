#!/bin/bash
# Reprise des objets existants dans une couche dpkg privée ; aucun téléphone.
set -euo pipefail
[[ $# == 2 && $2 =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]] || { echo "Usage: $0 /chemin/chroot identifiant-libcamera" >&2; exit 2; }
[[ $EUID == 0 ]] || { echo 'Exécuter en root.' >&2; exit 1; }
root=$(realpath "$1")
id=$2
project=$(realpath "$(dirname "$0")/../..")
work="$root/work/$id"
source="$work/output/source"
[[ -f "$root/etc/lmi-build-environment" && $(cat "$root/etc/lmi-build-environment") == debian-trixie-arm64 ]] || { echo 'Chroot non reconnu.' >&2; exit 1; }
[[ -f "$source/obj-aarch64-linux-gnu/build.ninja" && -f "$source/debian/rules" ]] || { echo 'Cache de build non trouvé.' >&2; exit 1; }
[[ ! -e "$work/reprise-doc-dpkg-upper" && ! -e "$work/output/reprise-doc-build.log" ]] || { echo 'Une reprise existe déjà ; diagnostic nécessaire.' >&2; exit 1; }
mkdir "$work/reprise-doc-dpkg-upper" "$work/reprise-doc-dpkg-work"
exec unshare --mount --propagation private bash -s -- "$root" "$id" "$project" <<'INNER'
set -euo pipefail
root=$1; id=$2; project=$3
mount --bind /dev "$root/dev"
mount --bind /dev/pts "$root/dev/pts"
mount -t proc proc "$root/proc"
mount -t sysfs -o ro,nosuid,nodev,noexec sysfs "$root/sys"
mount --bind "$project" "$root/mnt/lmi-project"
mount -o remount,bind,ro "$root/mnt/lmi-project"
mount -t overlay overlay -o "lowerdir=$root/var/lib/dpkg,upperdir=$root/work/$id/reprise-doc-dpkg-upper,workdir=$root/work/$id/reprise-doc-dpkg-work" "$root/var/lib/dpkg"
chroot "$root" /usr/bin/env -i PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 DEB_BUILD_OPTIONS='parallel=2 nodoc' DEB_BUILD_PROFILES='nodoc pkg.libcamera.nosdl pkg.libcamera.notrace' /bin/bash -s -- "$id" <<'BUILD'
set -euo pipefail
id=$1
dest=/work/$id/output
cd "$dest/source"
# Le fichier déplacé n'existe plus et le chargeur est déjà détenu par libc6
# sous /usr. La modification ne touche que la couche dpkg temporaire.
test ! -e /lib/ld-linux-aarch64.so.1.usr-is-merged
test -e /lib/ld-linux-aarch64.so.1
dpkg-query -S /usr/lib/ld-linux-aarch64.so.1 | grep -Fx 'libc6:arm64: /usr/lib/ld-linux-aarch64.so.1'
dpkg-divert --list /lib/ld-linux-aarch64.so.1 | grep -Fx 'diversion of /lib/ld-linux-aarch64.so.1 to /lib/ld-linux-aarch64.so.1.usr-is-merged by libc6'
dpkg-divert --package libc6 --no-rename --remove /lib/ld-linux-aarch64.so.1
python3 - "$dest/source/obj-aarch64-linux-gnu/Documentation" <<'PY'
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
expected = Path('/work') / sys.argv[1].split('/')[2] / 'output/source/obj-aarch64-linux-gnu/Documentation'
if root != expected or root.resolve() != expected or root.is_symlink() or not root.is_dir():
    raise SystemExit('Répertoire de documentation inattendu')
rules = Path('debian/rules').read_text()
assert rules.count('-Ddocumentation=disabled') == 1
assert 'export DEB_CXXFLAGS_MAINT_APPEND = -Werror' in rules
for name in ('html', 'api-html', 'internal-api-html'):
    child = root / name
    if child.is_symlink():
        raise SystemExit('Lien symbolique refusé : ' + str(child))
    if child.is_dir():
        shutil.rmtree(child)
    elif child.exists():
        raise SystemExit('Type de fichier inattendu : ' + str(child))
print('RESIDUAL_DOCUMENTATION_REMOVED')
PY
meson configure -Ddocumentation=disabled obj-aarch64-linux-gnu 2>&1 | tee "$dest/reprise-doc-configure.log"
dpkg-checkbuilddeps
dpkg-buildpackage -nc -B -uc -us -j2 2>&1 | tee "$dest/reprise-doc-build.log"
meson test -C obj-aarch64-linux-gnu --no-rebuild --print-errorlogs message 2>&1 | tee "$dest/reprise-doc-message-test.log"
grep -Eq '(^|[[:space:]])(libcamera:)?message[[:space:]].*OK' "$dest/reprise-doc-message-test.log"
if grep -Ein '(^|[[:space:]])(warning|error)(\[[^]]+\])?:|(^|: )warning:' "$dest/reprise-doc-configure.log" "$dest/reprise-doc-build.log" "$dest/reprise-doc-message-test.log"; then
    echo WARNING_OR_ERROR_DETECTED >&2; exit 1
fi
for name in libcamera0.4 libcamera-ipa gstreamer1.0-libcamera libcamera-v4l2 libcamera-tools python3-libcamera; do
    file="$dest/${name}_0.4.0-7+lmi4stop1~exp1_arm64.deb"
    test -f "$file"
    printf '%s: ' "$name"
    dpkg-deb -f "$file" Depends
done | tee "$dest/reprise-doc-dependencies.txt"
cat > "$dest/reprise-doc-reference-dependencies.txt" <<'REFERENCE'
libcamera0.4: libc6 (>= 2.38), libdw1t64 (>= 0.158), libgcc-s1 (>= 3.0), libgnutls30t64 (>= 3.7.3), liblttng-ust1t64 (>= 2.13.0), libstdc++6 (>= 14), libudev1 (>= 183), libyaml-0-2, libyuv0 (>= 0.0.1904)
libcamera-ipa: libc6 (>= 2.38), libcamera0.4 (>= 0.4.0), libgcc-s1 (>= 4.2), libstdc++6 (>= 14)
gstreamer1.0-libcamera: libc6 (>= 2.32), libcamera0.4 (>= 0.4.0), libgcc-s1 (>= 3.0), libglib2.0-0t64 (>= 2.80.0), libgstreamer-plugins-base1.0-0 (>= 1.12.0), libgstreamer1.0-0 (>= 1.18.0), libstdc++6 (>= 13.1)
libcamera-v4l2: libc6 (>= 2.34), libcamera0.4 (>= 0.4.0), libgcc-s1 (>= 4.2), libstdc++6 (>= 13.1)
libcamera-tools: libc6 (>= 2.38), libcamera0.4 (>= 0.4.0), libdrm2 (>= 2.4.62), libevent-2.1-7t64 (>= 2.1.8-stable), libevent-pthreads-2.1-7t64 (>= 2.1.8-stable), libgcc-s1 (>= 3.0), libqt6core6t64 (>= 6.8.2), libqt6gui6 (>= 6.1.2), libqt6opengl6 (>= 6.1.2), libqt6openglwidgets6 (>= 6.1.2), libqt6widgets6 (>= 6.3.0), libstdc++6 (>= 14), libtiff6 (>= 4.5.0~rc1), libyaml-0-2, libcamera-v4l2 (= 0.4.0-7+lmi4stop1~exp1)
python3-libcamera: python3 (<< 3.14), python3 (>= 3.13~), python3:any, libc6 (>= 2.32), libcamera0.4 (>= 0.4.0), libgcc-s1 (>= 3.0), libstdc++6 (>= 14)
REFERENCE
python3 /mnt/lmi-project/userspace/camera/libcamera-stop-candidate/verify-dependencies.py "$dest" "$dest/reprise-doc-reference-dependencies.txt"
sha256sum "$dest/libcamera0.4_0.4.0-7+lmi4stop1~exp1_arm64.deb" "$dest/libcamera-ipa_0.4.0-7+lmi4stop1~exp1_arm64.deb"
echo LIBCAMERA_DOC_RESUMED_NOT_INSTALLED_NOT_RUNTIME_TESTED
BUILD
INNER
