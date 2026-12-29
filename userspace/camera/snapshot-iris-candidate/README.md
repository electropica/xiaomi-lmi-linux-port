# Snapshot H.264 hardware-encoding candidate

This is an experimental application patch for the existing Snapshot 48 candidate; it is not a standalone build recipe. The patch expects the rendering and front-camera selection changes described in [the selection candidate](../snapshot-selection-cadence-candidate/README.md), **without** its `videorate` patch. It also changes the recording extension to `.mp4` when hardware mode is selected.

With `LMI_IRIS_H264=1` and a visible `v4l2h264enc` factory, the candidate requests H.264/AAC in MP4; otherwise it retains the existing VP8/Vorbis WebM profile. A fresh, application-specific GStreamer registry may be necessary when the hardware encoder was unavailable during an earlier registry scan. The chosen factory and actual file must be checked: requesting H.264 does not prove that the hardware encoder was used. The existing camera supervisor and its motor safety checks are separate prerequisites.

## Evidence and limits

- The handset's Iris encoder initially failed to find its firmware. Firmware from the handset's own stock partition was checked and installed locally; neither the firmware nor a boot image is distributed here. After staging those files in the kernel's configured firmware search path, `/dev/video15` opened and advertised H.264 and HEVC output. The preparation service was enabled and ran successfully; its next-boot behavior has not been verified.
- On the handset, `test-iris-audio-video.py` encoded a synthetic 1080p colour pattern and synthetic audio into H.264/AAC. `test-iris-encodebin.py` used the automatic GStreamer encoder selection with variable frame rate and selected `v4l2h264enc` and `voaacenc`. These tests do not activate a camera or microphone and do not validate camera recording.
- An offline comparison encoded the same captured preview image with both codecs. The VP8 result was nearly monochrome at the default low bitrate, while hardware H.264 retained more chroma. This static-image comparison supports a compression hypothesis, but does not establish the entire cause of the front-camera colour or exposure problems.
- The application build and its reported tests succeeded; the built candidate was installed on the handset. **The installed H.264 path has not yet been tested with a real camera.** No claim is made about colour fidelity, sustained frame rate, audio/video synchronization, motor behavior, long sessions, or sleep and battery effects.

The former 30-fps `videorate` patch was removed after a 720p camera recording aborted on an invalid buffer-duration assertion. A separate 4-Mbit/s software VP8 experiment showed substantial frame gaps and was also removed; different conditions prevent attributing the gaps solely to bitrate.

Before enabling this path elsewhere, verify source and build provenance, firmware licensing and compatibility, the active kernel and DTB, the supervisor's motor preconditions, registry detection and fallback behavior. Test recorded file format, colour, frame timestamps and sound with both cameras, without automatically restarting PipeWire. Never distribute device firmware without the appropriate rights.
