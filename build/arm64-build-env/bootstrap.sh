#!/bin/bash
# Création explicite d'un chroot Debian ; ne construit aucun projet.
set -euo pipefail
[[ $# == 2 && ( $1 == --plan || $1 == --execute ) ]] || { echo "Usage: $0 --plan|--execute /chemin/absolu/chroot-neuf" >&2; exit 2; }
mode=$1
root=$2
[[ $root == /* && $root != / && ! -e $root ]] || { echo 'La destination doit être absolue et inexistante.' >&2; exit 1; }
command -v debootstrap >/dev/null || { echo 'Installer debootstrap sur l’hôte.' >&2; exit 1; }
[[ -r /usr/share/keyrings/debian-archive-keyring.gpg ]] || { echo 'Installer debian-archive-keyring sur l’hôte.' >&2; exit 1; }
if [[ $(uname -m) != aarch64 ]]; then
    [[ -r /proc/sys/fs/binfmt_misc/qemu-aarch64 ]] && grep -q '^enabled$' /proc/sys/fs/binfmt_misc/qemu-aarch64 || {
        echo 'Activer un interpréteur binfmt ARM64 (qemu-user-binfmt) sur l’hôte.' >&2; exit 1; }
fi
echo "PLAN: Debian trixie ARM64 dans $root ; téléchargement des dépendances ; aucun build ni téléphone."
[[ $mode == --execute ]] || exit 0
[[ $EUID == 0 ]] || { echo 'Exécuter en root.' >&2; exit 1; }
debootstrap --arch=arm64 --foreign --keyring=/usr/share/keyrings/debian-archive-keyring.gpg trixie "$root" http://deb.debian.org/debian
exec unshare --mount --propagation private bash -s -- "$root" <<'INNER'
set -euo pipefail
root=$1
mount --bind /dev "$root/dev"
mount --bind /dev/pts "$root/dev/pts"
mount -t proc proc "$root/proc"
chroot "$root" /debootstrap/debootstrap --second-stage
# debootstrap peut démonter /proc pendant son second passage.
mountpoint -q "$root/proc" || mount -t proc -o nosuid,nodev,noexec proc "$root/proc"
mountpoint -q "$root/sys" || mount -t sysfs -o ro,nosuid,nodev,noexec sysfs "$root/sys"
if [[ ! -e "$root/etc/resolv.conf" && ! -L "$root/etc/resolv.conf" ]]; then cp /etc/resolv.conf "$root/etc/resolv.conf"; fi
cat > "$root/etc/apt/sources.list.d/lmi-build-sources.list" <<'SOURCES'
deb-src http://deb.debian.org/debian trixie main
deb-src http://deb.debian.org/debian trixie-updates main
deb-src http://security.debian.org/debian-security trixie-security main
SOURCES
chroot "$root" /usr/bin/env DEBIAN_FRONTEND=noninteractive /bin/bash -s <<'SETUP'
set -euo pipefail
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl git build-essential devscripts debhelper fakeroot meson ninja-build pkgconf cargo rustc rust-clippy gettext libxml2-utils desktop-file-utils python3 debian-keyring
apt-get build-dep -y --no-install-recommends gnome-snapshot libcamera
mkdir -p /work /mnt/lmi-project
printf '%s\n' 'debian-trixie-arm64' > /etc/lmi-build-environment
SETUP
echo ARM64_ENV_READY_NO_PROJECT_BUILT
INNER
