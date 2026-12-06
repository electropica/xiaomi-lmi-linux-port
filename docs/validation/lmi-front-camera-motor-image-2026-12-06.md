# Front camera: supervised motor and image checkpoint

An experimental, temporarily booted Linux 7.3.7 candidate brought up the S5K3T2 front sensor, the AKM09970 Hall sensor and the DRV8846 pop-up motor. The kernel image SHA-256 was `605696752a39ddd21c811de4f0d460fd3909c14bf40f0717e59c193e86576787`; its device tree SHA-256 was `ed8ba480e491c93a8959f5799525ca5a04c42e0eacae5bc42ba8ef64122b991d`. This experiment does not qualify either image for flashing.

A supervised extension and retraction completed with fresh Hall readings at the endpoints. The operator confirmed that the mechanism moved normally. Subsequent supervised captures produced a recognizable image of the scene, also confirmed by the operator. The image was dark and greenish; exposure and color calibration remain open. After the cycles, motor GPIOs were low and PWM was reported disabled. This is not proof of safe behavior during system failure or repeated use.

PipeWire exposed the front and rear sensors. One attempted capture timed out; an explicit RGBA 640×480 format and a directly selected front node produced frames. Missing S5K3T2 libcamera tuning and sensor-helper warnings were observed, but their contribution to the image quality or the failed capture is not established.

During a temporary supervised launch of Snapshot 48, the operator reported seeing the front-camera choice and preview. Closing the window did not stop the supervised process before its 45-second limit; the supervisor then terminated it and retracted the module. Automatic motor control on camera selection or immediate retraction on application closure is not yet established. The experimental RTC loader did not recognize this kernel and was stopped for the session.

Experimental Snapshot source patches for resolution selection and application closure are available in [the candidate directory](../../userspace/camera/snapshot-quality-candidate/README.md). The initial build exposed a Rust callback signature error; the patch was corrected and the build was still in progress at this checkpoint. The patches are not installed or validated on the handset. No personal image, calibration, firmware, or private capture log is included here.
