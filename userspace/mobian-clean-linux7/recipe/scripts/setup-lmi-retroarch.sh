#!/bin/sh
set -eu
user=${1:-mobian}
[ "$user" = mobian ] || { echo 'RetroArch paths currently require user mobian' >&2; exit 1; }
home=$(getent passwd "$user" | cut -d: -f6)
[ -n "$home" ] && [ -d "$home" ] || { echo "Missing home for $user" >&2; exit 1; }
source_dir=/var/lib/lmi-image-staging/lmi-retroarch
private_dir=/var/lib/lmi-image-staging/lmi-private-games
target="$home/.local/share/retroarch/lmi-retropad-20261220"
test -f "$source_dir/retropad/retropad.cfg"
install -d -m 0755 "$target" "$home/.local/share/applications"
cp -R "$source_dir/retropad" "$target/"
install -m 0644 "$source_dir/touch.cfg" "$target/touch.cfg"
install -m 0644 "$source_dir/doom-snes-tactile.desktop" "$home/.local/share/applications/doom-snes-tactile.desktop"
if [ -f "$private_dir/Doom-USA.sfc" ]; then
    install -d -m 0755 "$home/Jeux/SNES"
    install -m 0644 "$private_dir/Doom-USA.sfc" "$home/Jeux/SNES/Doom-USA.sfc"
    chown "$user:$user" "$home/Jeux" "$home/Jeux/SNES" "$home/Jeux/SNES/Doom-USA.sfc"
else
    echo 'No private Doom ROM supplied; launcher will require a local ROM.'
fi
chown -R "$user:$user" "$target"
chown "$user:$user" "$home/.local/share/applications/doom-snes-tactile.desktop"

# Only remove the named games; refuse if APT would remove anything else.
set --
for pkg in supertuxkart supertuxkart-data gnome-chess; do
    if dpkg-query -W -f='${db:Status-Status}' "$pkg" 2>/dev/null | grep -qx installed; then
        set -- "$@" "$pkg"
    fi
done
if [ "$#" -gt 0 ]; then
    simulation=$(LC_ALL=C apt-get -s remove "$@")
    unexpected=$(printf '%s\n' "$simulation" | awk '$1 == "Remv" && $2 !~ /^(supertuxkart|supertuxkart-data|gnome-chess)(:[^ ]+)?$/ {print $2}')
    [ -z "$unexpected" ] || { echo "Refusing unexpected removals: $unexpected" >&2; exit 1; }
    DEBIAN_FRONTEND=noninteractive apt-get remove -y "$@"
fi
echo 'LMI_RETROARCH_CONFIGURED'
