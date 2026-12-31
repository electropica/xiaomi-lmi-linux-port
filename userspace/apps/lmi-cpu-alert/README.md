# CPU watchdog: continuous process alerts

The phone uses a variant of the MiniMax watchdog that logs sustained load
without stopping the application. The old executable remains in place on
the device; a systemd override launches `lmi-cpu-alert.py` instead.

The local recipe v4 was adapted to install this behaviour under its original
watchdog name. The complete v4 recipe is not present in this repository.
This alert is not a consumption measurement and does not demonstrate that an
application is faulty. The threshold and the events are in the systemd log. The Python syntax and the absence of a call to `stop_process` in the loop have been verified; an override test on the device still needs to be done.