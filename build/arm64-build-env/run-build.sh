#!/bin/bash
# Lance un build demandé par l'opérateur dans un chroot existant.
set -euo pipefail
[[ $# == 3 && ( $2 == snapshot || $2 == libcamera ) && $3 =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]] || {
    echo "Usage: $0 /chemin/chroot snapshot|libcamera identifiant-neuf" >&2; exit 2; }
[[ $EUID == 0 ]] || { echo 'Exécuter en root.' >&2; exit 1; }
root=$(realpath "$1")
kind=$2
id=$3
project=$(realpath "$(dirname "$0")/../..")
[[ -f "$root/etc/lmi-build-environment" && $(cat "$root/etc/lmi-build-environment") == debian-trixie-arm64 ]] || {
    echo 'Chroot de build non reconnu ou incomplet.' >&2; exit 1; }
[[ ! -e "$root/work/$id" ]] || { echo 'Identifiant déjà utilisé ; choisir un nouvel identifiant.' >&2; exit 1; }
exec unshare --mount --propagation private bash -s -- "$root" "$kind" "$id" "$project" <<'INNER'
set -euo pipefail
root=$1; kind=$2; id=$3; project=$4
mkdir "$root/work/$id"
mount --bind /dev "$root/dev"
mount --bind /dev/pts "$root/dev/pts"
mount -t proc proc "$root/proc"
mount -t sysfs -o ro,nosuid,nodev,noexec sysfs "$root/sys"
mount --bind "$project" "$root/mnt/lmi-project"
mount -o remount,bind,ro "$root/mnt/lmi-project"
if [[ $kind == libcamera ]]; then
    mkdir "$root/work/$id/dpkg-upper" "$root/work/$id/dpkg-work"
    mount -t overlay overlay -o "lowerdir=$root/var/lib/dpkg,upperdir=$root/work/$id/dpkg-upper,workdir=$root/work/$id/dpkg-work" "$root/var/lib/dpkg"
    chroot "$root" /usr/bin/env LC_ALL=C /bin/bash -c 'set -eu
      test ! -e /lib/ld-linux-aarch64.so.1.usr-is-merged
      test -e /lib/ld-linux-aarch64.so.1
      dpkg-query -S /usr/lib/ld-linux-aarch64.so.1 | grep -Fx "libc6:arm64: /usr/lib/ld-linux-aarch64.so.1"
      dpkg-divert --list /lib/ld-linux-aarch64.so.1 | grep -Fx "diversion of /lib/ld-linux-aarch64.so.1 to /lib/ld-linux-aarch64.so.1.usr-is-merged by libc6"
      dpkg-divert --package libc6 --no-rename --remove /lib/ld-linux-aarch64.so.1'
fi
chroot "$root" /usr/bin/env -i PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 /bin/bash -s -- "$kind" "$id" <<'BUILD'
set -euo pipefail
kind=$1; id=$2
work=/work/$id
cd "$work"
if [[ $kind == snapshot ]]; then
    kit=/mnt/lmi-project/userspace/camera/snapshot-lmi-20261222
    curl -fL https://download.gnome.org/sources/snapshot/48/snapshot-48.0.1.tar.xz -o snapshot-48.0.1.tar.xz
    sh "$kit/prepare-source.sh" snapshot-48.0.1.tar.xz "$work/source"
    cd "$work/source"
    cargo vendor --locked vendor > "$work/cargo-vendor-config.txt"
    bash "$kit/build-source-arm64.sh" "$work/source" "$work/output"
else
    kit=/mnt/lmi-project/userspace/camera/libcamera-stop-candidate
    apt-get source libcamera=0.4.0-7
    printf '%s  %s\n' \
      4bea748710fdc0dec694e19e0a838f4329da5f8fc851725a8820848cbda46279 libcamera_0.4.0-7.dsc \
      32a0a2b91f03f16a191b8fbe48fdcf886e8153c367569301bfd1bf70ebb4dcc0 libcamera_0.4.0.orig.tar.bz2 \
      e1e1a9a0726cf7e446926ac849018a02f9b497951062e1982be761a039ce6271 libcamera_0.4.0-7.debian.tar.xz | sha256sum -c -
    sh "$kit/prepare-source.sh" "$work/libcamera-0.4.0" "$work/source"
    bash "$kit/build-source-arm64.sh" "$work/source" "$work/output"
fi
echo "RESULT_IN_CHROOT=$work/output"
BUILD
INNER
