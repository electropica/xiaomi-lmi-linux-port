# Linux 7.4: Bluetooth and modem

## Bluetooth

The QCA6390 UART driver initially found no firmware in the early boot environment. Firmware extracted read-only from the phone's manufacturer partition was placed in the private boot environment and in the root filesystem. The kernel then reported that UART setup completed. BlueZ still did not expose an adapter because the controller required a public address.

The existing Bluetooth identity was obtained from the phone's LineageOS settings. Its last two octets matched the masked address reported by LineageOS while Bluetooth was enabled; this does not establish the full address's factory provenance. A host service supplied that identity to the Linux management interface. BlueZ then exposed an adapter whose complete address matched the LineageOS setting. A short scan produced discovery events; after a Mobian reboot the service and adapter returned, and a Bluetooth off/on cycle succeeded. Pairing and audio have not been verified.

The [address service and offline tests](../../../userspace/bluetooth/lmi-address/README.md) are available for inspection. Firmware, device identities, backups and private logs are not included. The QCA vendor command's effect on persistent controller storage was not established; do not assume it is volatile.

## Modem

The `17cb:0306` PCIe device binds to the generic MHI driver. On this 7.4 configuration its selected Foxconn profile does not specify an SBL image: the driver reports a firmware download error while the modem is in the primary bootloader. ModemManager reports no modem. The manufacturer's SBL was found read-only, but providing it alone does not establish a complete modem boot.

The [historical 4.19 ESOC validation](../../validation/mobian-m1-sdx55-esoc-b1-validation-2026-09-06.md) records a Sahara transfer reaching mission mode and ESOC ONLINE. It did not establish calls, SMS, data or network registration. The 4.19 firmware differed from the current phone's SBL and its downstream ESOC stack is not the 7.4 MHI implementation.

An external [Black Shark 3 SDX55M port](https://github.com/CaullenOmdahl/postmarketos-blackshark-klein/tree/ff7e8cba285816d9f2001e82fbaecabb6f6c3471) reports reaching modem firmware and SIM detection, but not an online modem. Its firmware mapping and recovery paths cannot be transferred blindly. On this phone the first 40 bytes of the 40-byte `mdmddr.mbn` differ from those of the separate 1 MiB `mdmddr` partition; this read-only comparison does not validate any image mapping. EFS contents are device-specific and are not published.

An offline 7.4 study combines a disabled-by-default PCI profile, narrowly scoped MHI core changes and a disabled Sahara module. Individual objects compile and host simulations pass, but image mappings, reset handling, DMA concurrency and device behavior remain unresolved. The first complete kernel build stopped in ARM64 syscall-table compilation after an extra `W=1` warning mode was enabled; its recipe was adjusted to use standard kernel warnings with `-Werror`, and the affected object compiled. A resumed complete build has not yet been verified. No experimental modem driver has been installed or tested on the phone.
