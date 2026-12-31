# Bluetooth address service: LMI Linux 7.4

This is the service observed on one POCO F2 Pro after its QCA6390 firmware was made available both in the early boot environment and in the root filesystem. BlueZ exposed the adapter, discovery started, the adapter returned after reboot, and an off/on cycle succeeded. Pairing and audio are still untested. This is not a general installer or a validated recipe for other phones.

The service expects `/etc/bluetooth/lmi-public-address` to contain the device's own previously recorded public address, readable only by root. The address itself is not provided. It selects `hci0`, rejects common placeholders, uses the Linux Bluetooth management interface, checks the returned status and compares the resulting adapter address. It makes no attempt to identify a different controller dynamically. Supplying another device's address or assuming `hci0` identifies the same controller on another system is inappropriate.

`lmi-bt-address.service` is ordered before `bluetooth.service`; the deployed unit is enabled as a dependency of Bluetooth. The service and the two manufacturer firmware files were installed persistently on the test device. Firmware and address are device-supplied and absent from this repository. The QCA vendor command used by the kernel was not proven to be volatile or persistent on this controller. Review the specific device and firmware before use.

The five management-protocol tests use synthetic messages and require no Bluetooth device:

```sh
python3 test-mgmt.py
```

To roll back the host configuration on the test device, disable the service, remove its unit, executable and private address file, then reload systemd. The early-boot firmware and boot image are separate from this service. A device-specific boot backup is required for a boot-image rollback.
