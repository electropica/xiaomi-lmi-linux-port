# Cameras: known state and remaining tests

> **Historically mainly Linux 7.3.7**: the results below do not validate the cameras under 7.4. See [the 7.4 observations](../kernels/linux-7.4/README.md).

**Latest update:** the camera-compatible boot menu is installed persistently. A Snapshot candidate requesting hardware H.264/AAC was built and installed; its real-camera recording path remains untested. Rear preview reopened and recorded with the black-level candidate, but long-term reliability and the cause of the earlier black image remain unproven. See [the Iris candidate](../../userspace/camera/snapshot-iris-candidate/README.md).

## Current situation: candidate installed for testing

- The Camera icon launches a Snapshot candidate with a supervisor and a separate guard for the front module. The user confirmed that launching no longer asks for a password. The version installed by the original Debian package remains separate from this candidate; a rollback of the libraries and of the icon has been prepared.
- On the experimental kernel and DTB currently in use, an extension and then a retraction were observed and visually confirmed. The supervised closing was tried; a supervisor failure was also simulated on the phone while the module was retracted. These tests do not demonstrate mechanical recovery after a failure with the module extended or after a power loss.
- A libcamera candidate with experimental colour-processing changes is installed. A correction of the black-level order reduced the purple cast during one test; colour fidelity and exposure still have to be validated across several scenes. The user judged the preview brightness acceptable in one scene.
- Front recording produces a video file with audio, but its colour and smoothness remain insufficiently validated. A test with a coloured object showed a darker and less colourful video than the preview; the scene and the stream negotiation still have to be examined.
- A Snapshot candidate limiting the frame rate on the recording branch only was built and installed after synthetic tests. **Its real-world trial has not yet produced any video**: another application was in the foreground. The limit at 30 frames/s and its effect on smoothness therefore still have to be checked on the device; it does not constitute a demonstrated correction of the colours.
- The candidate identifier was declared to the portal; the registration error did not reappear during an observed relaunch. The rear camera then produced a short video file; this does not validate the whole capture chain.

The historical sections below describe earlier states and do not necessarily reflect the current installations.

## Recent point: front camera and experimental application

- **Most recent tests under 7.3.7:** in an isolated application, the front camera was selected; its preview rotated by 90° was corrected in a candidate, and Julien confirmed the preview orientation. A test VP8 video of 5,08 s in 1 080 × 1 920 was produced and decoded, but the recorded scene was very dark: its quality and the orientation of an identifiable scene still have to be checked.
- Three switches were requested with a candidate libcamera library, without a new PipeWire shutdown in this test; the previews were very dark and Julien reported stuttering. The application log contained 2 347 errors `gdk_subsurface_attach` during the cycle: one rendering lead, not a demonstrated cause. Smoothness, image quality and long-term stability remain open.
- The libcamera candidate handles possible races when stopping software processing after two previous PipeWire interruptions. The build and the `message` test succeeded; the exported symbols and the dependencies examined are kept, without complete proof of ABI compatibility. It was loaded temporarily, then the usual services were restored; it was not installed. A comparison of GTK rendering without subsurface is prepared but has not yet been built or tested.
- The isolated application was built with a rotation targeted at the front sensor. Spot checks do not validate the safety of the motor after a failure and **the application has not been permanently installed**. Resolution selection and handling of the return from the background still require validation on the latest candidate.

## History of previous steps

- A supervised cycle of the front module was observed: full extension and retraction. In the test application, the choice of the front lens and its preview were seen. The retraction after closing first took about ten seconds, then was observed to be faster after changing the PipeWire suspension configuration. These observations do not validate protection in case of failure or power loss.
- An isolated version of Snapshot grouping per-camera resolution selection and an attempt at background handling was compiled. Its software tests passed; it did not replace the installed application. A video produced during the test measures 1 920 × 1 080 pixels and lasts about 3,6 seconds; the resolution selection requested was not established, so this does not validate the selector.
- The retraction when moving to the background **failed**: no request was recorded by the supervisor. Manually stopping the session also revealed a defect in its handling of a vanished systemd unit. A controlled retraction was then commanded and visually confirmed. The exact cause of the first failure still has to be confirmed.
- A new candidate also uses the overview state of Phosh and fixes the handling of the unit shutdown. The preliminary checks of its recipe pass; **it has not yet been compiled or tested on the phone**. These are experimental fixes, not a validated solution for day-to-day operation.

## What has already been observed

- On 20 December, a menu **temporarily booted** with the experimental kernel `605696…` and a DTB in which the motor and the Hall are disabled exposed both sensors: `s5k3t2` linked to `21-0056` and `ov13b10` to `21-0010`, with two distinct PipeWire nodes. No motor command nor capture was performed during this check. A DTB read after boot confirms the node statuses; this does not prove the electrical state of the motor.
- A later experimental kernel containing motor and Hall candidates was compiled with no warning detected in the full log. Syntax tests and targeted simulations pass, but real races, physical freshness of the Hall and electrical shutdown are not validated. A Hall-only test menu was built; its boot and the hardware test are not yet confirmed. Do not use this result to declare the pop-up ready for use.
- On the **rear camera only**, a trial RGB preview in system memory displayed a scene without the bands observed on a GL baseline; it does not validate all scenes nor closing/reopening. An experimental black level made a scene lighter and less green; this setting is not a calibration and has not been validated for the front sensor. It was not installed durably.
- The experimental Snapshot candidate 48 was compiled and its five Meson checks as well as ten Rust tests passed. The application was run in isolation on the rear camera; front selection and recorded resolutions were not validated with this candidate.
- Rear camera: preview and photos possible; preview sometimes black after closing or deletion, some images distorted. Causes not established.
- Experimental front camera under 7.3.7: a supervised extension/retraction cycle was confirmed normal; a recognisable scene was captured. The image was dark and greenish; one capture timed out. The choice of lens and the preview were seen in Snapshot.
- Closing the application did not immediately stop a supervisor during one test; it stopped the application and retracted the module at its 45 second limit. This is not proof of immediate retraction nor of safety in case of failure.
- On a local copy of the experimental supervisor, simulations reproduce two risky situations: recovery may declare the module retracted on the sole Hall reading without verifying that the motor has stopped, or request a descent without a previously confirmed stop. The possibility that the real hardware exhibits these states is not established; do not use these simulations as justification for a real movement. A driver stop verification would also not suffice to prove the physical position.
- The resolution choice was seen in a version of Snapshot. The revised native package `48.0.1-1+lmiqualityclose2` was found installed; the characteristics of a saved file still have to be checked. The previously noted capabilities did not contain a frame-rate field: do not invent a number of frames per second.
- In a local copy of the Snapshot candidate 48, the `video-quality` setting feeds a pipeline capability filter; the interface states that it also affects the preview and the photos. If the requested capabilities do not match, the code falls back to those published by the camera and writes a warning. This reading proves neither the identity of the installed package nor the resolution actually recorded.

Details and limits: [front test, motor and image](../validation/lmi-front-camera-motor-image-2026-12-06.md). Spot observations do not guarantee the behaviour of the build currently booted.

Dot also prepared Snapshot candidates and synthetic benches for video and preview: [summary and limits](../validation/dot-snapshot-camera-2026-12-17.md). The candidate described above was tried on the rear; its full validation remains open.

## Next tests and criteria

| State | Subject | Verification and criterion | Build for testing | To redo after |
|---|---|---|---|---|
| [ ] | Version actually in use | Identify the installed kernel, DTB and Snapshot package, as well as the launched application; distinguish the package built and installed | No | New build or update |
| [ ] | Rear: preview and photos | Open, take several photos, close and reopen; examine the files, orientation and distortion | No | Driver, DTB, libcamera, Snapshot |
| [ ] | Rear: deletion | After deleting a photo, check that the preview and the next photo work; record a black screen if it returns | No | Application, gallery, PipeWire |
| [ ] | Lens selection | When the front stack is present, verify rear/front selection, matching preview and return to the rear | According to installed candidate | Sensor, mechanism, Snapshot |
| [ ] | Retraction on closing | Under supervision, check when the module retracts after closing; compare with the existing maximum delay, without assuming immediate retraction | According to installed candidate | Supervisor or application |
| [ ] | Background and return | A candidate was built and a retraction/extension cycle was observed; repeat with the latest version, notably during a recording | Experimental candidate | Application, Phosh or supervisor |
| [ ] | Supervisor failures | First simulate off-phone: shutdown, exceeded delay, Hall error and simultaneous requests; unknown state and shutdown must be explicit | No for simulation; according to fix | Drivers or supervisor |
| [ ] | Standby and reboot with camera | First define resume behaviour and the rollback plan, then verify under supervision the position and the state after closing/standby/reboot | According to fix | Any change to the mechanism |
| [ ] | Front fidelity | Identifiable scene, exposure and colour under several lightings; compare preview and file, without attributing it to tuning straight away | No if camera available | Sensor, libcamera, tuning |
| [ ] | Video resolution choice | Each choice actually offered must correspond to a usable capture; distinguish requested choice, negotiated format and final file | According to installed package | Snapshot, GStreamer, PipeWire |
| [ ] | Frame rate and video codec | Measure duration, dimensions, codec and average frame rate from the file with a suitable tool; do not announce a fixed FPS that is not exposed | No if tools present | Encoder or pipeline |
| [ ] | Recording and storage | Short then longer recording, audio/video playback, remaining space and error behaviour; do not erase personal data | No | Encoder, storage, application |
| [ ] | Stability and protection of the rear camera | Check that both cameras remain accessible after switching; record errors and the state of the shared rails without forcing them | According to installed candidate | DTB, regulators, drivers |
| [ ] | Smoothness and GTK rendering | Compare with and without subsurface, under identical conditions; record stuttering, GTK errors and impact on the CPU | Experimental application to build | Snapshot, GTK, PipeWire |

Tests of mechanical errors start in simulation; do not obstruct the mechanism to provoke a failure. A state reading or a short test alone does not demonstrate safety in the event of a hardware blockage, a power loss or a sensor error.