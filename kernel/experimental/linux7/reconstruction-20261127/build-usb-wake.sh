#!/usr/bin/env bash
# Isolated USB-wake candidate build; no device access or flash.
set -euo pipefail
[[ $# == 4 && ( $1 == --plan || $1 == --execute ) ]] || {
  echo 'Usage: bash build-usb-wake.sh --plan|--execute SOURCE NEW_WORK_DIR TESTED_DTB' >&2; exit 2;
}
mode=$1; src=$(realpath -e "$2"); work=$3; dtb=$(realpath -e "$4")
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
cross=${CROSS_COMPILE:-aarch64-linux-gnu-}
[[ -f "$src/Makefile" && ! -e "$work" ]] || { echo 'Source missing or work directory already exists' >&2; exit 2; }
for c in make python3 sha256sum patch cp "${cross}gcc"; do command -v "$c" >/dev/null; done
check() { printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
check d2254446726b12d6ad06b11dc324b73fa9bc34a52eb6bfd921511f929e0245ad "$src/drivers/power/supply/qcom_pm8150b_charger.c"
check 0e84300dd95e26cb1b32378c9802925efde86be286ecb2f3d5b9f40f21666c48 "$here/config-tested"
check 1fc0316ac94754dac33c34cb8ab57b76ba4dc10b074f64c93d03f99beeec310b "$dtb"
patch -d "$src" --dry-run --fuzz=0 -p1 < "$here/patches/qcom-charger-wakeup.patch"
echo 'PREFLIGHT_PASS: selected inputs only; complete source identity not proven'
[[ $mode == --execute ]] || exit 0
mkdir "$work"
work=$(realpath -e "$work")
cp -a --reflink=auto "$src" "$work/source"
mkdir "$work/build"
patch -d "$work/source" --fuzz=0 -p1 < "$here/patches/qcom-charger-wakeup.patch"
cp "$here/config-tested" "$work/build/.config"
make -C "$work/source" O="$work/build" ARCH=arm64 CROSS_COMPILE="$cross" olddefconfig
python3 "$work/source/scripts/diffconfig" "$here/config-tested" "$work/build/.config" > "$work/config-differences.txt"
[[ ! -s "$work/config-differences.txt" ]] || { cat "$work/config-differences.txt" >&2; exit 2; }
make -C "$work/source" O="$work/build" ARCH=arm64 CROSS_COMPILE="$cross" -j"${LMI_BUILD_JOBS:-4}" Image 2>&1 | tee "$work/build.log"
cp "$dtb" "$work/previously-tested.dtb"
sha256sum "$work/build/arch/arm64/boot/Image" "$work/build/.config" "$work/previously-tested.dtb"
if grep -nEi '(^|[[:space:]])(warning|error):' "$work/build.log"; then
  echo 'Compiler messages found; inspect before use' >&2; exit 2
fi
echo 'USB_WAKE_KERNEL_BUILT_NOT_FOR_FLASHING'
