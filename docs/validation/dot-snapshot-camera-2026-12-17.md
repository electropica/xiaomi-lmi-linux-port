# Snapshot and camera: Dot's cloud research

These results are reported by Dot after tests in a cloud environment, without a phone. The archives have been inventoried and the main summaries read; their scripts and patches have not yet been reviewed or independently reproduced. The Rust candidates are neither compiled nor installed. They do not constitute a validated fix on the device.

## Snapshot candidates

Dot has prepared four experimental patches concerning:

1. closing the application after an recording has been finalized;
2. resolution selection and explicit handling of missing, empty or incompatible capabilities;
3. deferred application of a resolution change after capture;
4. refreshing the list of resolutions when the lens changes.

The reports describe patch application and syntax checks, and synthetic source rigs using GTK, Adwaita and GStreamer in particular. Some rigs reproduce the candidate's logic in Python: they do not demonstrate the behavior of Snapshot's Rust code, of PipeWire or of the phone's hardware. The patches and their order of application must be reviewed together before any build requested from the operator. None validates the management of the pop-up motor.

## Rear preview and photos

Dot has prepared a collector and experimental probes to distinguish missing frames, black frames and frozen frames; the results described concern synthetic streams. For the black preview after deletion, one distinction to verify on the actual application is the deletion of the last photo, which may trigger automatic return from the gallery, as compared with the deletion of a photo among several.

Separate experiments illustrate the possible effects of an erroneous RAW10 line stride and of a global JPEG orientation. These are **synthetic signatures**, not proof of the cause of the phone's distorted photos. The JPEG sorting report indicates that the Glycin test did not succeed in the cloud: no Glycin conclusion should be drawn from it.

## Next steps

Review the sources and the patches on an isolated copy, identify the Snapshot package currently in use, then choose a targeted trial with a success criterion and a rollback. Do not publish personal photos, calibration, private logs or images generated with this summary.