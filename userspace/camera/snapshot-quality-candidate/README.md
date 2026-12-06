# Snapshot 48 experimental patches

These patches target the upstream `gnome-snapshot` 48.0.1 source. They are experimental, not installed or runtime-validated. They do not operate the pop-up motor and do not provide automatic motor lifecycle management.

- `snapshot48-camera-quality-experimental.patch` adds a resolution choice based on the active camera's advertised capabilities. The selected stream is shared, so the change can affect preview and photos as well as video.
- `snapshot-close-experiment.patch` asks the application to quit after an accepted window-close request. It is intended to address a supervised session where closing the window did not end the process before the timeout. The cause of that behavior is not yet established.

Both patches applied without fuzz to the 48.0.1 source archive and the generated GSettings schema passed strict validation. The first compilation failed on a GTK notify callback signature; that signature was corrected, but a successful complete rebuild and handset tests have not yet been established. Review dependencies and rollback before any installation. The local build recipe depends on machine-specific paths and is not yet a portable reproducible recipe.
