# Snapshot: pre-selection and video cadence — experimental candidates

**Later result:** the `videorate` candidate aborted during a real 720p recording because a buffer duration was invalid. It was removed from the installed application; do not treat the synthetic pass as qualification. See the [H.264 candidate](../snapshot-iris-candidate/README.md).

These patches are kept for review, not as a recipe for a standalone installation. They concern the Snapshot candidate 48 used on the POCO F2 Pro under Mobian.

- `selection-avant-candidat.patch` adds coordination of the pre-selection and of visibility with an external supervisor. The patch alone does not provide this supervisor nor the hardware protections; do not use it to drive the mechanism without full integration.
- `limite-cadence-video-candidate.patch` adds a limit of 30 images/s on the recording branch, without deliberately altering the preview or the photo. A synthetic test of `videorate` and the build of the application succeeded. The actual effect on the phone's videos still has to be verified; the patch does not claim to fix the colours.

The observed preparation order is: sources of the indicated Snapshot candidate given in [the previous folder](../snapshot-lmi-20261222/), `rendu-sans-offload-candidate.patch` patch, selection patch, then cadence patch. The exact dependencies and the durable integration have not yet been published as a complete recipe; a dry-run application replaces neither the tests nor the version verification.

For the current state and the limits of the hardware trials, see the [camera checklist](../../../docs/status/CAMERA-CHECKLIST.md).