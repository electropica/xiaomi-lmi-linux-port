# Deposit guide

This guide helps you find information without reading the entire history. For a quick overview of the phone's features, start with [the home page](../README.md).

## I want to know…

| Question | Where to look |
|---|---|
| What is the phone doing today? | [Home](../README.md), then [Linux 7.4 status](kernels/linux-7.4/README.md). |
| Which work concerns each kernel? | [Index by kernel](kernels/README.md). |
| What remains to be validated on the current phone? | [Linux 7.4 checklist](kernels/linux-7.4/CHECKLIST.md). |
| Which battery tests were done previously? | [Historical battery checklist](status/BATTERIE-CHECKLIST-2026-12-03.md). |
| How far along is the front camera? | [Sensor and motor test](validation/lmi-front-camera-motor-image-2026-12-06.md). |
| Can I rebuild and install the image? | [7.4 port status](status/LINUX-7.4-PORT.md). The full chain has not yet been confirmed as reproducible. |
| How are the files organized? | [Technical architecture](architecture/ARCHITECTURE.md). |

## How to read the results

- **Observed**: a behavior or an event was noted under the stated conditions.
- **Estimated**: a value is calculated from a gauge or a model; it is not necessarily an independent electrical measurement.
- **Candidate** or **experimental**: work that is prepared or partially tested, with no guarantee of installation or general operation.
- **Historical**: result kept in order to understand previous tests. A test under Linux 7.3, 7.2 or 4.19 does not validate Linux 7.4.

A success under a temporary image does not prove that it is permanently installed. Likewise, an old failure does not prove that the problem persists on the current kernel.

## The main folders

| Folder | Contents |
|---|---|
| [`docs/status/`](status/) | Statuses and summaries; some detailed files also contain historical milestones. |
| [`docs/validation/`](validation/) | Dated test reports, with their conditions and limits. |
| [`kernel/`](../kernel/) | Kernel patches, configurations and diagnostics. |
| [`userspace/`](../userspace/README.md) | Interface, applications, camera, audio, network and power management. |
| [`build/`](../build/README.md) | Build recipes and boot notes; check the target kernel before use. |
| [`historical/`](../historical/) | Older work kept for reference. |

The logs, recipes and detailed validations often describe a specific moment in the project. In case of contradiction, check the date, the kernel and the image concerned, then go back to the home page and the checklist.