# Supervised front camera launcher: experimental reference

This repository publishes the logic and main dependencies of the experimental launcher used for supervised pop-up trials: `essai_supervise.py`, the Hall/motor backend, application confinement and the visibility checks. The launcher is intended for a specific experimental kernel and DTB, an isolated application and helpers at determined paths; it is **not** an installed service nor a ready-to-use launcher.

The calibration data and phone-specific configuration are not published. Their fingerprints have been replaced by `REDACTED_…` in both files concerned: these checks fail deliberately. The binaries, personal data and calibration files are absent. Do not remove or bypass these checks to make the motor move: a real integration requires a qualification procedure, device-appropriate data and a hardware review.

```sh
python3 -B essai_supervise.py --plan
python3 -m unittest discover -s . -p 'test_*.py'
```

Plane mode does not command the hardware; the 39 tests run in simulation. Real supervised cycles were observed on one candidate unit, but simulations and observations do not prove safety in the event of failure, jamming or power loss. The camera must not be installed on the sole basis of this repository. The code is kept as a reference, with its historical paths and constraints, in order to prepare a reviewed and reproducible integration.