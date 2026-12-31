# Snapshot 48 experimental patches

## Current status

A first experimental version of Snapshot 48 with resolution selection has been built and installed on the phone. The resolution choice was seen in the settings, but the effective resolution of a recorded video still remains to be verified. The front camera and its preview were seen during a separate, supervised trial.

A later version, `48.0.1-1+lmiqualityclose2`, has been compiled and packaged on the PC. It is **not installed or tested on the phone**. Its additional fix and its local recipe are not yet integrated into this folder; the compilation does not prove the behavior of the mechanism or the quality of the recording.

The supervisor used for the trial commands the module's extension and retraction itself. It does not read the new position key proposed in the later version: do not consider automatic motor management as established.

## Historical fixes present here

These patches target the upstream `gnome-snapshot` 48.0.1 source. They do not operate the pop-up motor and do not provide automatic motor lifecycle management.

- `snapshot48-camera-quality-experimental.patch` adds a resolution choice based on the active camera's advertised capabilities. The selected stream is shared, so the change can affect preview and photos as well as video.
- `snapshot-close-experiment.patch` asks the application to quit after an accepted window-close request. It is intended to address a supervised session where closing the window did not end the process before the timeout. The cause of that behavior is not yet established.

Both patches applied without fuzz to the 48.0.1 source archive and the generated GSettings schema passed strict validation. The initial GTK notify callback error was corrected before the first experimental package was built. The local build recipe depends on machine-specific paths and is not yet a portable reproducible recipe.