# Background management: logic and simulations

These experimental modules contain the visibility-tracking, transport and logging logic used in a candidate supervisor. They are published for review and simulated testing; **the actual launcher, its hardware backend and the phone-specific settings are not included**. This folder therefore does not make it possible to drive the engine or install the camera.

```sh
python3 -m unittest discover -s . -p 'test_*.py'
```

The 28 tests run off-device. A cycle of returning to the background and then resuming on return was observed on one candidate; this demonstrates neither the absence of race conditions nor safety in the event of a failure, hang-up or power loss. See the [camera checklist](../../../docs/status/CAMERA-CHECKLIST.md).