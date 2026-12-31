# Photos (Koko) on Xiaomi lmi

## State validated on 3 October 2026

The operator confirms opening the test image, returning to the gallery
and the absence of a keyboard after the corrections. A remote capture shows the
thumbnail visible without selection. The helpers are installed on the phone
and added to the applications' recipe; no new build was launched.

The launcher enables Kirigami mobile mode, the Breeze theme and QT_IM_MODULE=compose
only for Photos. The virtual search/entry keyboard still remains to be tested:
this choice avoids undesirable Wayland activation and does not fix the keyboard
of other applications. With the lmi GPU runtime present, it uses Zink/RHI,
tested at about 67 MB of scope memory. Without this runtime, it falls back to
software Qt Quick rendering, whose navigation icons remain imperfect.

## Thumbnails: diagnosis and workaround

Koko uses KIO previews. On this kernel, shmget fails with ENOSYS. In
KIO 6.13.0, reading the stream's dimensions/format header only takes place
if shared memory is available. The kio-extras producer 25.04.3 writes
this header as well in shared-memory-less mode: the sources reveal
an incompatibility in this fallback path. A trace also revealed an off-screen worker crash
with « Could not initialize GLX »; QT_QPA_OFFSCREEN_NO_GLX=1
removes this need for Photos' workers.

The lmi-photos-thumbnails helper prepares PNGs of 256 pixels in the standard user cache,
with URI, date and size of the original image. KIO reads
these previews: display confirmed by capture. The gdk-pixbuf generator is
memory-limited, and the batch is three seconds/256 entries examined per
launch. The original images are not modified. Valid previews
are reused; unsupported files are ignored without blocking
the launch. The XDG-defined Pictures directory and the paths passed to the
launcher are concerned. A large gallery or images added during
the session may require a restart. Videos are not covered
by this workaround.

The Qt/QML, SQLite, SVG, Breeze, KIO and gdk-pixbuf dependencies are explicit
in scripts/install.sh. The local launcher keeps the translations from the
system desktop file. The helpers and the user override on the phone are
userspace repairs, not the validation of a new image.

## Open limits

The « Pictures » folder banner placed above the bottom tabs, the
truncated labels and certain icons still need improvement. Koko's zoom is
capped at ×100, with no new phone-specific limit. Deletion,
editing, search, large galleries and videos have not been validated. Photos
is a viewer, not a validation of the camera.

Sources: [KIO Debian 6.13.0-6](https://sources.debian.org/src/kf6-kio/6.13.0-6/src/gui/previewjob.cpp/),
[kio-extras Debian 25.04.3](https://sources.debian.org/src/kio-extras/4%3A25.04.3-1/thumbnail/thumbnail.cpp/),
[Kirigami mobile mode](https://develop.kde.org/hig/layout_and_nav/).
See the [checklist](../../docs/validation/lmi-app-checklist-2026-10-03.md).