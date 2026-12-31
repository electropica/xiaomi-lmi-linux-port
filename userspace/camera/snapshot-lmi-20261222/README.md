# Snapshot 48: experimental lmi candidate

This patch brings together the source of the application used during isolated trials: per-camera quality selection, preview adaptation, communication with the external supervisor and rotation of 90° targeted at the sensor before lmi. It is based on Snapshot 48.0.1; it includes neither the supervisor nor the drivers, the kernel or libcamera. It **is not a ready-to-use installation**.

The compiled build displayed both previews and Julien confirmed the direction of the front preview. A short portrait video was recorded; the image is dark, the preview is jerky and GTK errors remain. Behaviour after a fault or power loss has not been validated. No day-to-day operation or engine safety is guaranteed.

## Reconstructing the source

Download the official `snapshot-48.0.1.tar.xz` archive from <https://download.gnome.org/sources/snapshot/48/> then run:

```sh
sh prepare-source.sh /chemin/snapshot-48.0.1.tar.xz /chemin/source-lmi
```

The recipe checks the SHA-256 of the archive and applies the patch without fuzz. The reconstructed extraction was compared with the compiled source, apart from the generated `src/config.rs` and the `.orig` file. The preparation builds nothing. Snapshot is distributed under GPL-3.0-or-later; consult the licence of the official archive.

## Building in an isolated ARM64 environment

The `build-source-arm64.sh` recipe does not depend on the project's WSL paths. It requires in particular Meson, Ninja, Git, Rust/Cargo with Clippy, gettext, the GLib tools, `desktop-file-validate`, `xmllint`, and the development packages GLib ≥ 2.75, GTK ≥ 4.16, libadwaita ≥ 1.7 and GStreamer (core, video and plugins-bad ≥ 1.20). The versions actually installed must satisfy the constraints of Meson and of the `Cargo.lock` file.

In the prepared source, first create the Cargo dependencies directory with network access: `cargo vendor --locked vendor`. Then, from this scripts directory, launch `bash build-source-arm64.sh /chemin/source-lmi /chemin/build-neuf`. Compilation and tests then run offline with `-D warnings` and the result is placed in a staging directory, without system installation. See the [Cargo documentation](https://doc.rust-lang.org/cargo/commands/cargo-vendor.html) for how `cargo vendor` works and is configured.

This recipe was successfully run in the new isolated ARM64 environment; the planned tests passed. It does not pin the versions of the system dependencies and does not guarantee a byte-for-byte reproduction. The result still has to be validated on the device before any deployment.

The `rendu-sans-offload-candidate.patch` patch is an **additional diagnostic option**, to be applied after the main patch. It adds `LMI_DISABLE_OFFLOAD=1` to compare the GTK rendering without sub-surface. This variant was compiled and its software tests passed, but its hardware result is not yet established. No option alone validates video quality or performance.