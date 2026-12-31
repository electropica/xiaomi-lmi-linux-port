# Linux 7: first frame from the rear camera — 28 October 2026

On the Poco F2 Pro, with the community camera and torch kernel, the OV13B10 rear camera is detected. The media pipeline formats were verified in TRY mode, then a single frame was acquired via `/dev/video0` with temporary links, after which the initial formats and links were restored and read back.

- Observed path: OV13B10 → CSIPHY1 → CSID0 → VFE0 RDI0 → video0.
- Accepted and captured format: SGRBG10P, 1364 × 768, one plane, 1712 bytes per line, 1 314 816 bytes. A scene image is visible after strong amplification; the frame is very dark and noisy.
- The existing PipeWire producer requires an NV12 single-plane capture and therefore cannot use this multiplanar Bayer stream. The preview in Snapshot, the quality, the exposure and the performance still remain to be developed and qualified.
- The diagnostic decoder must respect the RAW10 layout described by the V4L2 documentation (four most-significant-weight bytes followed by one byte containing the two least significant bits of each pixel), the GRBG order and the line padding.
- This is not a validation of the full camera device or of the front camera. No kernel modification or additional installation was performed for this capture.

The first diagnostic tool that was proposed had ABI discrepancies and an enumeration that could loop; one read preceded a black screen and a forced restart. The causal link with the freeze or with sleep remains unknown. A corrected copy was checked by sizes, offsets and ioctl numbers, including ARM64 compilation and execution under emulation; its settings were restored after the acquisition. The logs and the image remain private.