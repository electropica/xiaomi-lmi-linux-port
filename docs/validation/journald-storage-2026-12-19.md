# Persistent journal and writes: observations from 19 December 2026

On the POCO F2 Pro under Mobian 7.3.7, three windows of 30 minutes recorded the sectors written on `sda` (accounting sector: 512 bytes). These are block-level writes, not a measurement of power consumption nor writes internal to the flash memory.

| Window | Journal | `sda` Writes | journald `write_bytes` |
| --- | --- | ---: | ---: |
| A1 | persistent | 254,18 Mio | 278,82 Mio |
| B | temporarily in RAM | 4,38 Mio | 0 Mio |
| A2 | persistent | 174,00 Mio | 169,42 Mio |

The process counters and the block counters describe different layers: they do not add up. A2 comprises six cycles and about 1 min 38 s awake; the awake time of A1 and B was not recorded. The journald restart, its age and the variations in activity limit the comparison. The result designates the path of the persistent journal as a lead, without establishing the gain on the battery or the precise mechanism.

On another persistent window, the same journal files were present at the snapshots, with no visible change in size or allocation; their modification date changed. Rotations between the snapshots remain possible. An experimental trace, interrupted after the first cycle, recorded `ext4_writepages_result` operations on the ext4 file system for the inodes of the system and user journals: respectively 7 168 and 1 024 indicated pages written, with no loss reported in this short trace. These events do not prove the number of bytes physically written on `sda` nor their energy cost. The private trace has been removed.

A following trial was abandoned before its first sleep: an inactivity condition was not met within the allotted time. The launcher was then adapted to log the conditions and wait longer; this adaptation has not yet been validated on hardware.

Do not degrade the journals or permanently change their storage on the basis of these observations. The next step is to validate the bounded trace and identify the mechanism before choosing a reversible reduction. The RTC alarm and the battery threshold do not protect against a complete hang during sleep.