# Rebuilding the Xiaomi lmi / Mobian build — recipe, evidence and limits

**Consolidated status: 15 September 2026.**

> Historical snapshot frozen on 15 September. Its recommendations and paths
> describe the organisation and state known as of that date; they do not replace
> the current layout of [`../status/CURRENT-BUILD.md`](../status/CURRENT-BUILD.md)
> nor the [`ARCHITECTURE.md`](ARCHITECTURE.md) guide, updated after the
> later validations.

This document must remain usable if the ChatGPT/Codex conversations disappear. It strictly separates:

1. **PROCEDURE RECOMMENDED AS OF 15 SEPTEMBER 2026** — what the repository could then do and what was actually executable as of that date;
2. **RECONSTRUCTION WITH PRESERVED HISTORICAL ARTEFACTS** — what makes it possible to rebuild M0 without redoing the entire closure;
3. **ZERO-BASED RECONSTRUCTION** — what still requires missing historical inputs;
4. **HISTORY / ARCHAEOLOGY** — useful evidence, but not the current method.

The words **PROVEN / VERY LIKELY / UNKNOWN** are normative. A path marked as not validated must not be presented as the reference build.

---

## Short answer to the question "can we rebuild the validated build tomorrow without the conversations?"

**NOT YET 100%.**

**PROVEN** — The current repository contains the M1 builder and the historical M0 DISPLAY tree survives. The exact golden D-repro-01 also survives. The 4K geometry, the M0 assembly, the M1 fabrication, the host validations and the identities of the `archi-validation-01` build are sufficiently documented.

**CURRENT STATE** — The historical safeguard based on the global SHA of the `b12eeb3c...` preflight has been replaced locally by a check of the size of BASE_RAW and of the SHA-256 of the whole prefix actually inherited before `pmOS_root` (255 852 544 bytes). The golden D-repro-01 passes this check. After enlargement and passing through `expand-gpt-4k.py`, this prefix becomes bit-for-bit identical to that of the validated M1 `archi-validation-01`. **The safeguard is validated outside of the build; the complete build and then the phone validation still have to be performed.**

So today there exists:
- an **old historically validated path** whose exact preflight BASE_RAW is missing;
- a **current path using the golden D-repro-01 as envelope**, whose M1 admission is prepared and validated outside of the build, but whose complete build and phone test still remain to be validated.

---

# A. PROCEDURE THEN RECOMMENDED

## A1. Inputs that must absolutely be preserved

### Active repository

`/home/linuxagent/ProjetMobian`

Logical inputs of the builder:
- `build.sh`
- `phosh/scripts/build-m1-phosh.sh`
- `phosh/scripts/expand-gpt-4k.py`
- `apps/scripts/install.sh`
- `debug/scripts/install.sh` — **prepared but not yet validated by a build**
- `gpu/`, `wifi/`, `bluetooth/`, `display/` layers used by the builder.

### M0_TREE currently available

`/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/rootfs-m0-display-work`

**PROVEN** — The installed package-set of the tree corresponds exactly to the 330 package/version/architecture triplets of the historical manifest. The historical `dpkg-audit` checks, non-installed states and package-set diff are clean. The critical network USB, SSH, `authorized_keys` and `kernel.release` files match the preserved references.

### Recovered golden

`/home/linuxagent/D-repro-01-userdata-rootfs-ssh-key-weston-post-clear-v2.img`

- size: `1490026496`
- SHA-256: `4ec785b85d48494847b81e6a02a74486725affe7707bd3de2dd466d91206be11`

**PROVEN** — It provides the historical disk envelope: GPT 4K, `pmOS_boot` and bytes outside `pmOS_root`.

### BASE_RAW historically accepted by M1 — MISSING

Name: `Mobian-M0-userdata-rootfs-330-display-preflight.img`

- size: `1490026496`
- SHA-256: `b12eeb3c561a37e84f2a99037587fdf833979a3b6f4610a03d4e820a51ae6399`

**PROVEN** — This is the input used by the `archi-validation-01` build.

**PROVEN** — This image is no longer present in the local locations searched, and its deletion from the old location is documented.

## A2. Contract of the current builder

`build.sh` receives:

`BASE_RAW M0_TREE [NAME]`

then launches the M1 builder in the expected user/mount namespace.

**PROVEN** — `BASE_RAW` and `M0_TREE` are independent:
- BASE_RAW provides the inherited disk envelope;
- M0_TREE is copied as the starting point of the new M1 system;
- the old `pmOS_root` of BASE_RAW is never used as a source of M1 files.

**PROVEN** — The builder:
- requires BASE_RAW of size `1490026496` and SHA-256 `efac0433da55eef42a0b990128744db6499e92f4292206ad56c3ec1e84d472f4` over the 255 852 544 bytes preceding `pmOS_root`;
- copies `M0_TREE` into its working tree;
- prepares the arm64 chroot;
- installs/configures M1;
- fabricates a new ext4 `pmOS_root` of 4 Gio;
- copies BASE_RAW;
- enlarges the raw to `4551868416` bytes;
- extends the GPT 4K;
- entirely replaces `pmOS_root` from LBA `62464`;
- produces the Android sparse image;
- reconverts sparse → raw and requires bit-for-bit identity.

## A3. Command for the reference build

The golden D-repro-01 is now the candidate BASE_RAW envelope admitted by the prepared local safeguard. The complete chain still has to be run to validate this new build path.

Historically validated command, transposed to the repository's current input:

```sh
clear
cd /home/linuxagent/ProjetMobian && INSTALL_OPTIONAL_APPS=1 ./build.sh /chemin/vers/Mobian-M0-userdata-rootfs-330-display-preflight.img /home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/rootfs-m0-display-work archi-validation-02
```

**HISTORY** — The placeholder above represents the exact preflight used by `archi-validation-01`, missing today. For the current path, the local guardrail has been adapted so as to allow the golden D-repro-01 on the identity of its inherited prefix. This new path has not yet been validated by a full build or by the phone.

## A4. Optional applications

`INSTALL_OPTIONAL_APPS=1` enables `apps/scripts/install.sh`.

List accepted at 15 September 2026:

`epiphany-browser, gnome-console, gnome-calculator, gnome-text-editor, papers, showtime, gnome-clocks, gnome-weather, gnome-contacts, gnome-calls, chatty, megapixels, gnome-calendar, gnome-maps, geary, amberol, krecorder, koko`

Loupe and Lollypop are removed; Showtime is the only video player; Papers replaces Evince.

## A5. Debug profile prepared, NOT VALIDATED

`INSTALL_DEBUG_TOOLS=1` enables `debug/scripts/install.sh`.

Prepared profile:

`gdb systemd-coredump strace ltrace gstreamer1.0-tools powertop linux-perf valgrind`

**PROVEN** — The modification is prepared in the working tree.

**NOT VALIDATED** — No real build has yet validated this option. It therefore does not form part of the last validated reference build.

For the next validation build, decide explicitly whether `INSTALL_DEBUG_TOOLS=1` should be enabled. Do not assign to `archi-validation-01` debug tools that were not validated there.

---

# B. M0 RECONSTRUCTION WITH THE PRESERVED ARTIFACTS

This path does not rebuild the 330 packages from the Internet. It uses the surviving M0 DISPLAY tree.

## B1. Proven geometry

Logical sector: `4096`.

| Element | Value |
| --- | --- |
| raw size of M0 | `1490026496` |
| sectors | `363776` |
| disk GUID | `20f69d00-01ef-4f28-98d5-152e69f32ddf` |
| `pmOS_boot` | LBA `2048–62463` |
| `pmOS_root` | LBA `62464–363519` |
| root size | `301056 × 4096 = 1233125376` |
| root offset | `255852544` |
| root UUID | `dba94dfe-0fb9-4f95-970e-22949f4e69dc` |

`fdisk -l -b 4096` must be used to read this GPT correctly. An implicit read in 512 sectors may wrongly give the impression that the table is absent.

## B2. ext4 recipe actually re-run on 15 September

Input:

`/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/rootfs-m0-display-work`

Test output:

`/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-pmOS_root-rebuild-test.ext4`

Re-run command:

```sh
clear
truncate -s 1233125376 /home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-pmOS_root-rebuild-test.ext4 && mke2fs -t ext4 -F -b 4096 -I 256 -N 75360 -m 5 -L pmOS_root -U dba94dfe-0fb9-4f95-970e-22949f4e69dc -O '^metadata_csum,^metadata_csum_seed,has_journal,ext_attr,resize_inode,dir_index,orphan_file,filetype,extent,64bit,flex_bg,sparse_super,large_file,huge_file,dir_nlink,extra_isize' -E lazy_itable_init=0,lazy_journal_init=0 -d /home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/rootfs-m0-display-work /home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-pmOS_root-rebuild-test.ext4 301056
```

Result:
- size: `1233125376`
- SHA-256: `12384dd5c42b4fd28bdf4892694029fa8324b2331a5c725c39194931698fb490`
- `e2fsck -fn`: clean.

**PROVEN** — The current `mke2fs` version is the same as the one in the historical log: `1.47.2 (1-Jan-2025)`.

**PROVEN** — This new ext4 is not bit-identical to the historical DISPLAY ext4 SHA `5377e414...`. At least some generated metadata differs: creation timestamps and `Directory Hash Seed`. A mere SHA difference therefore does not prove a functional divergence of the tree.

## B3. Raw assembly re-run on 15 September

Output:

`/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-userdata-rebuild-test.img`

```sh
clear
cp --reflink=auto --sparse=always /home/linuxagent/D-repro-01-userdata-rootfs-ssh-key-weston-post-clear-v2.img /home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-userdata-rebuild-test.img && dd if=/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-pmOS_root-rebuild-test.ext4 of=/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-userdata-rebuild-test.img bs=4096 seek=62464 count=301056 conv=notrunc,fsync status=progress
```

Raw result:
- size: `1490026496`
- SHA-256: `956bdf486262d578ffc6c196eb05bbdc730fe97c51656261610f042ccf850a5e`.

**PROVEN** — The `255852544` bytes preceding `pmOS_root` are bit-for-bit identical to the golden.

**PROVEN** — The embedded `pmOS_root` is bit-for-bit identical to the newly injected ext4.

**PROVEN** — `fdisk -l -b 4096` finds both partitions at the historical boundaries.

## B4. Historical proof of the bit-for-bit M0 DISPLAY

The previous local test must be distinguished from the historical proof.

**Historically PROVEN**:
- historical DISPLAY ext4: SHA `5377e414237b6c3f4de4d3f8b6574f56605bcf1222382a059598d5ee6e0b4119`
- historical DISPLAY M0 raw: SHA `9f933e38966139bbb76bf96d2728e9620058dcb84028122d9b8974e333b966be`
- golden + complete replacement of `pmOS_root` by this ext4 reproduced the DISPLAY raw bit-for-bit.

The exact historical ext4 file is not currently available in the inspected local locations; the surviving tree allows a new build that is functionally consistent, but not the same ext4 SHA.

---

# C. `rootfs-final-330 → rootfs-m0-display-work` TRANSITION

The old document said that the entire transition was unknown. That was too pessimistic.

## C1. What has now been found again

**PROVEN** — The Codex journal of September 1 preserves the chain:
- `rootfs-final-330`
- copy to `rootfs-m0-dv43-work`
- controlled addition of the `usr/share/kernel/xiaomi-lmi/kernel.release` marker
- copy to `rootfs-m0-display-work`
- successive DISPLAY modifications in this last tree.

**PROVEN** — The copy to DISPLAY was verified at the time with `15728` paths on both sides and identity of types/UID/GID before the DISPLAY modifications.

**PROVEN** — The DISPLAY steps are documented as successive milestones:
- splash/KMS release script;
- `lmi-splash-release.service` unit;
- non-VT seatd configuration;
- Weston M0 configuration;
- creation/activation of `weston-m0.service`.

The log also preserves the static validation `systemd-analyze --root=... verify` and the activation of `weston-m0.service`.

## C2. What is still missing

**UNKNOWN / INCOMPLETE** — We do not yet have, in a single canonical source, **the totality of the exact commands and exact contents** that transform a freshly rebuilt `rootfs-final-330` into the DISPLAY tree.

The intermediate sources `Mobian-M0/weston-m0/` survive, but their mere presence does not prove that each file corresponds exactly to the last state installed in the tree. The comparisons already performed have shown that certain basenames are not found unchanged and that `weston-m0.service` / `weston.ini` differ from the intermediate copies kept.

Conclusion: the transition is no longer "unknown"; **its structure and several operations are proven, but its exhaustive standalone recipe remains incomplete**.

This does not block path B as long as `rootfs-m0-display-work` is preserved. It blocks a genuine A → Z reconstruction from the `.deb`.

---

# D. RECONSTRUCTION FROM ACTUAL SCRATCH OF `rootfs-final-330`

## D1. Known recipe

**PROVEN** — `base/scripts/build-unshare-330-inner.sh`:
- verifies the SHA of the archives;
- populates `local-repo-330`;
- creates the APT metadata;
- invokes `mmdebstrap --mode=unshare` with the exact 330 `package=version`;
- produces a `rootfs-final-330` directory.

The historical build ended with:

`I: success in 281.2702 seconds`

## D2. Missing inputs

**PROVEN** — `m0-minimal-closure.tsv` preserves 330 entries with identity, version, architecture, size and SHA-256.

**PROVEN** — `m0-minimal-debs.sha256` describes 332 physical archives; two of them are older OpenSSL versions not retained by the final closure.

**PROVEN** — The surviving workspace does not contain the exact 330 archives. `local-repo-330` is empty and only a small fraction of the `.deb` survives elsewhere.

**BLOCKER FOR "HISTORICAL FROM SCRATCH"** — It is necessary to recover **the exact `.deb` objects** and verify each one against the historical SHAs. Name/version alone are not sufficient to prove binary identity.

The old absolute paths of `m0-minimal-closure.tsv` point to `/home/linuxagent/pmos-d-repro-01/...`, which has been deleted; the consumer must therefore be adapted or the manifest rewritten without changing the expected identities/SHAs.

## D3. New acquisition prepared — not to be confused with the historical closure

Files not yet validated have been prepared:
- `base/files/m0-direct-packages.txt`
- `base/files/M0-ACQUISITION.md`
- `base/scripts/acquire-m0-closure.sh`
- `base/scripts/acquire-m0-closure.py`

They define functional 16 roots and a new acquisition from public repositories.

**NOT VALIDATED / NEW REFERENCE** — This acquisition is not proof that it will reproduce the historical 330 archives. It may produce a new closure with different versions/dependencies. It must not be used to claim a bit-for-bit reconstruction of the historical M0.

---

# E. THE BASE_RAW M1 PROBLEM

## E1. What the builder actually consumes

**PROVEN** — BASE_RAW is used only for:
- existence/size/SHA check;
- copying to the output raw.

After this copy, the builder enlarges the disk, rewrites the required GPT and injects a new ext4 of 4 Gio starting at LBA `62464`.

**PROVEN** — The old `pmOS_root` is entirely overwritten. No file from that old root feeds the M1.

**PROVEN** — `pmOS_boot` is preserved and becomes the one for the M1. Its validated slice has the SHA:
`6e2a1555a629126907c452a455ba12e78ee7e3862bbc39e376215569d9e7e03b`.

Filesystem:
- ext2
- label `pmOS_boot`
- UUID `7bd723c2-51d6-4015-b28b-2b38191bf765`
- blocks 4K.

## E2. Must `b12eeb3c...` absolutely be reproduced?

**NO.**

**PROVEN** — Bit-for-bit reproduction of the overall preflight `b12eeb3c...` is not necessary for the final M1 content: the entire old `pmOS_root` is overwritten.

**PROVEN** — The golden D-repro-01 provides the inherited envelope that is needed. Its first 255 852 544 bytes have the SHA-256 `efac0433da55eef42a0b990128744db6499e92f4292206ad56c3ec1e84d472f4`. After copying, enlargement to 4 551 868 416 bytes and application of `expand-gpt-4k.py` with `root_start=62464` and `root_blocks=1048576`, this prefix is bit-for-bit identical to that of `output/archi-validation-01.img`.

**NOT VALIDATED** — The complete M1 build with this new admission and its trial on the phone remain to be done.

## E3. Adapted admission prepared

The SHA check was not blindly removed. The global historical safeguard has been replaced locally by:
- exact BASE_RAW size: `1490026496`;
- exact SHA-256 of the 255 852 544 bytes actually inherited before `pmOS_root`: `efac0433da55eef42a0b990128744db6499e92f4292206ad56c3ec1e84d472f4`.

**PROVEN outside the build** — The golden D-repro-01 satisfies this contract and its transformed envelope reproduces exactly the prefix of the validated M1.

**NOT VALIDATED** — No complete M1 build nor phone test has yet been performed with this new safeguard.

**TO BE EXPERIMENTALLY VALIDATED** — No corresponding patch has yet been declared validated.

---

# F. HOST PREREQUISITES ESTABLISHED BY THE SCRIPTS / LOGS

Do not turn this section into a list of packages to install: only the capabilities/tools actually observed are listed.

## For current M1

**PROVEN by the builder**:
- Bash;
- `unshare` with subordinate UID/GID mapping used by the project;
- mount namespace;
- `binfmt_misc`;
- `/usr/lib/binfmt.d/qemu-aarch64.conf`;
- arm64 chroot via QEMU/binfmt;
- `mount` with bind/rbind and tmpfs;
- `cp`, `dd`, `truncate`, `cmp`, `sha256sum`;
- ext4 tools used by the builder (`mke2fs`/`mkfs.ext4`, `e2fsck`);
- `img2simg` and `simg2img`;
- Python 3 for `expand-gpt-4k.py`;
- APT access to the Debian/Mobian repositories during M1 preparation, since the builder runs `apt-get update/install`.

## For historical M0-330 reconstruction

**PROVEN**:
- `mmdebstrap`;
- `unshare` / user namespaces;
- repository/package tools called by the script;
- the historical keyrings;
- the exact 330 `.deb`.

## For GPU72

GPU72 additionally has its own compilation/source/sysroot chain documented in the repository. Do not infer that this compilation must be redone at every userdata if the expected integrated GPU72 artifacts are already available and the builder consumes them.

---

# G. KERNEL / BOOT: WHAT IS SEPARATE FROM THE USERDATA

The kernel is **not** built by `build.sh` userdata.

The current reference kernel/device chain is separate:

`/home/mobian1/mobian-device`

historical working branch: `wip/xiaomi-lmi-6.8`

input: `build.sh`

known outputs:
- `/home/mobian1/mobian-device/build/flash.sh`
- `mobian-device-xiaomi-lmi.tar.gz`

**PROVEN** — The userdata contains a nested GPT disk with `pmOS_boot` and `pmOS_root`, but the phone also has its Android `boot` partition containing the boot image kernel/initramfs/DTB. Do not confuse these two levels.

**OPERATIONAL RULE** — If the next work only changes the M1 userspace/rootfs and the currently validated boot/kernel remains compatible, **it is not necessary to rebuild the kernel**. Rebuild the kernel only when a kernel/DTB/initramfs/boot change is actually targeted.

---

# H. RESULT VALIDATIONS

The build is not "validated" merely because the script finishes.

## H1. Expected host validation

The validated historical builder performs/produces the following checks:
- final ext4 of `4294967296` bytes;
- expected label/UUID `pmOS_root`;
- clean `e2fsck`;
- final raw of `4551868416` bytes;
- extended 4K GPT;
- Android sparse;
- `simg2img` from sparse to raw;
- bit-for-bit `cmp` between the final raw and the round-trip;
- SHA-256 of the artifacts.

For M0 images 4K, explicitly use `fdisk -l -b 4096` for reading the GPT.

## H2. Phone validation

A host validation does not replace the phone.

The hardware milestone must confirm at minimum that the userdata:
- boots with the reference boot/kernel;
- reaches the expected system;
- preserves the USB/SSH path needed for diagnosis;
- starts Phosh;
- allows the expected basic interaction.

Additional functions (GPU, Wi-Fi, Bluetooth, modem, etc.) must only be declared validated according to their respective milestone documents.

---

# I. BUILD LOG / REFERENCE IDENTITIES

## `archi-validation-01` — currently known reference

Historical entries:
- BASE_RAW: preflight SHA `b12eeb3c561a37e84f2a99037587fdf833979a3b6f4610a03d4e820a51ae6399`
- M0_TREE: `rootfs-m0-display-work`
- `INSTALL_OPTIONAL_APPS=1`.

Outputs:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| working M1 ext4 | `4294967296` | `60de98660991379cb1d463ebadc7de43b73242d68f73502308e3891d2350844d` |
| raw userdata | `4551868416` | `559d6c44f2aa2223f91fd8af1db7a838b8183d7a223ceb80f7bdd13a9b6e31e4` |
| Android sparse | `2834813356` | `f61c19a09881c9a7ac165cc5e36ab08f146d65acddae2de18a6bb555c10663b3` |

**PROVEN** — ext4 and raw passed the recorded host validations; the sparse round-trip is checked.

**PROVEN by the consolidated project state** — the M1/Phosh generation, then GPU72, was validated on the phone in the corresponding milestones. Do not attribute to `archi-validation-01` a debug option prepared after the fact.

---

# J. WHAT IS CURRENT, WHAT IS HISTORICAL

## Currently recommended procedure

- `/home/linuxagent/ProjetMobian` repository;
- `build.sh`;
- `phosh/scripts/build-m1-phosh.sh`;
- `apps/scripts/install.sh` via `INSTALL_OPTIONAL_APPS=1`;
- `debug/scripts/install.sh` via `INSTALL_DEBUG_TOOLS=1`, **not yet validated**;
- surviving M0_TREE as input as long as reconstruction from scratch is not finalized;
- BASE_RAW admission by inherited prefix prepared and validated outside the build;
- next technical step: redo a full validation build with the golden D-repro-01, then validate the result on the phone.

## Useful historical reconstruction

- golden D-repro-01;
- M0-330 closure and manifests;
- `rootfs-m0-display-work`;
- M0 ext4/GPT recipe;
- M0 BASE/DISPLAY validations;
- old preflight as reference identity.

## No longer to be used as the current method

- old D114/D115/R145 variants to build M0: different geometry;
- old `/home/linuxagent/pmos-d-repro-01` paths: removed;
- old M1 builds as input to the new M1: the current builder rebuilds from M0;
- old pmbootstrap v18–v27 experiments as the current Mobian M1 procedure;
- the assumption that a simple SHA difference from the rebuilt ext4 means a functionally different rootfs;
- M0 GPT reading in 512 sectors.

---

# K. ACTUAL BLOCKERS FOR 15 SEPTEMBER 2026

To rebuild **a working M1 from the surviving artifacts**:
1. run the full build with the BASE_RAW guardrail by inherited prefix and the golden D-repro-01;
2. validate on host;
3. validate on phone.

To rebuild **the historical preflight bit-for-bit**:
- the exact transformation into `b12eeb3c...` remains unknown.

To rebuild **M0 from scratch without `rootfs-m0-display-work`**:
- retrieve the exact 330 `.deb`;
- adapt the closure paths without changing its identities;
- rebuild `rootfs-final-330`;
- complete/canonicalize the `rootfs-final-330 → rootfs-m0-display-work` transition;
- compare the resulting tree against the surviving reference.

To integrate **the debug profile**:
- do a build with `INSTALL_DEBUG_TOOLS=1`;
- check the packages and the host behavior;
- validate on phone.

---

# L. NEXT DOCUMENTARY MILESTONE AFTER THE FUTURE BUILD

After a successful build via the new route, update this document with:
- exact identity of the admitted BASE_RAW;
- patch/admission contract retained;
- exact command actually executed;
- observed host versions/tools;
- SHA and ext4/raw/sparse sizes;
- `simg2img` + `cmp` result;
- phone result;
- status of the debug profile;
- corresponding Git commit.

Only at that point can the answer to "can we redo the validated build without the conversations?" become **YES**.

---

# APPENDIX — RETAINED INVESTIGATION REPORT

The following retains the evidence and chronology of the previous document. In case of contradiction, sections A–L above represent the most recent consolidated state; the older wording remains present as history of the investigation and must be read with its date/status.


# Golden M0, geometry and historical M1 preflight

Consolidated state of the investigation into M0 → M1 reproducibility (14 September 2026). This document gathers the evidence and the gaps; **it is not a validated from-scratch build procedure**. `/home/linuxagent/pmos-d-repro-01` is a deleted historical path. The surviving workspace is in particular `/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0`. Below, `logs/`, `manifests/` and `measure-closure.sh` refer to this M0 directory; `pmbootstrap-work/` is located at the root of `ProjetMobian-ancien-workspace`. The golden D-repro-01, the M0 images and the M1 preflight are three distinct objects.

## Two distinct M1 entries

**PROVEN** — `build.sh` passes separately `BASE_RAW` (M0 disk image) and `M0_TREE` (installed tree) to `phosh/scripts/build-m1-phosh.sh`. The latter checks the size and SHA of the first, copies the second and prepares the M1 system in it. It does not extract `M0_TREE` from the BASE_RAW. Evidence: `build.sh:8-16,42-47`; `phosh/scripts/build-m1-phosh.sh:22-27,43-48,91,387-396`.

**PROVEN** — The `archi-validation-01` build received the M0 preflight as BASE_RAW and `rootfs-m0-display-work` as M0_TREE, as documented by the [historical M1/GPU72 record](../status/M1-GPU72-HISTORICAL.md). Its validated M1 raw survives in `output/archi-validation-01.img` (`docs/status/CURRENT-BUILD.md:28-66`).

## M0 rootfs and exact closure

**PROVEN** — The initial bootstrap uses `debootstrap --foreign --arch=arm64 --variant=minbase trixie`, then the second step under `proot`/QEMU (`8d3e32d:mobian/bootstrap-final.sh:4-22`). `logs/apt-minimal-install.log:4-5,118-120,372,386` shows `ca-certificates 20250419` and `mobian-archive-keyring 20251117.0` already installed, 249 new packages, 148 MB to download, 574 MB announced as installed, the download completed and a later failure while configuring `systemd` under `proot`.

**VERY LIKELY** — This failure left the `.deb` in the APT cache. `measure-closure.sh:4-31` measures this old cache, adds the Mobian keyring archive and deduplicates versions by package name. **UNKNOWN** — The exact command that produced `apt-minimal-install.log` and the list of packages explicitly requested from APT; "249 new packages" does not establish that list.

**PROVEN** — The following data survives in `ProjetMobian-ancien-workspace/Mobian-M0/manifests/`:

- `m0-minimal-closure.tsv`: **330 packages**, with name, version, architecture, Installed-Size, size of the `.deb`, SHA-256 and old absolute path. `m0-minimal-totals.txt` indicates **181 127 132 bytes** of downloads and **721 909 760 bytes** of Installed-Size. These totals do not concern only the newly installed 249 from the APT log.
- `m0-minimal-debs.sha256`: **332 physical archives**. The two additional archives are the old `libssl3t64 3.5.6-1~deb13u2` and `openssl-provider-legacy 3.5.6-1~deb13u2` versions; the closure keeps `3.5.7-1~deb13u2` for each.

**PROVEN** — The versioned recipe from `rootfs-final-330` verifies the SHA of the `.deb`, populates `local-repo-330`, creates the APT metadata and invokes `mmdebstrap --mode=unshare` with the 330 `package=version` (`8d3e32d:mobian/build-unshare-330-inner.sh:4-71`; `base/scripts/build-unshare-330-inner.sh:5-70`). It produces a **directory**, not an image. `logs/mmdebstrap-unshare-330.log` ends with `I: success in 281.2702 seconds`.

**PROVEN** — The retained workspace no longer contains the full set of exact 330 `.deb`: `local-repo-330` is empty; only 15 `.deb` are found elsewhere under `Mobian-M0`. `rootfs-final-330` no longer subsists there. Manifests, keyrings, tools, logs and `rootfs-m0-display-work` remain. The manifest paths still point to `/home/linuxagent/pmos-d-repro-01/Mobian-M0/rootfs/var/cache/apt/archives`, which has disappeared, while the script requires those files and their SHAs (`base/scripts/build-unshare-330-inner.sh:23-27`). The names, versions, sizes and SHAs make it possible to identify the exact archives, **without guaranteeing their current availability**. This gap concerns recreating `rootfs-final-330` from the packages, not assembling the saved DISPLAY M0 image.

**VERY LIKELY** — `rootfs-m0-display-work` is an installed derivative of the M0-330 generation with DISPLAY adaptations; it is the M0_TREE actually used by M1. **UNKNOWN** — The exhaustive and reproducible sequence `rootfs-final-330` → `rootfs-m0-display-work` and the complete list of changes. The two directories must not be declared identical. This transition is not necessary to reassemble the raw M0 DISPLAY from the golden and the ext4 DISPLAY already saved.

## Origin of the recovered golden and outcome of the historical preflight

**PROVEN** — `pmbootstrap-work/log.txt:1127-1128,1182-1188` records `truncate -s 1421M` to create `xiaomi-lmi.img`, then `parted` for its GPT. `8d3e32d:historical/scripts/21_build_pmos_v27_full_reproducible.sh:34-50,146` describes `pmbootstrap install --zap --no-fde --sector-size 4096 --no-sparse` and the copy of the image produced. This is a **postmarketOS v27** method, not proof of creation of the Mobian M0 preflight.

**PROVEN** — The historical golden `D-repro-01-userdata-rootfs-ssh-key-weston-post-clear-v2.android-sparse.img` was recovered from the backup. After sparse → raw conversion, `D-repro-01-userdata-rootfs-ssh-key-weston-post-clear-v2.img` measures **1 490 026 496 bytes** and its SHA-256 is **`4ec785b85d48494847b81e6a02a74486725affe7707bd3de2dd466d91206be11`**. The recovered raw is available locally; it provides the exact bytes outside `pmOS_root`, including GPT and `pmOS_boot`. This golden is neither the M0 DISPLAY nor the M1 preflight.

**PROVEN** — The BASE_RAW exactly expected by the M1 builder was **another file**, `Mobian-M0-userdata-rootfs-330-display-preflight.img`, size **1 490 026 496 bytes**, SHA-256 **`b12eeb3c561a37e84f2a99037587fdf833979a3b6f4610a03d4e820a51ae6399`** (`phosh/scripts/build-m1-phosh.sh:22-23,47-48`). `/home/linuxagent/.bash_history:1684` attests its usage and the line **1872** records `rm -f` from its moved location under `ProjetMobian-ancien-workspace/output/`. The earlier search for a copy of the expected size and SHA under `/home/linuxagent` came up empty. Its deletion at that location is documented; **its bit-for-bit reproduction is not established**. The recovered golden does not have the SHA required by M1.

**UNKNOWN** — The exact transformation that produced the preflight SHA `b12eeb3c...` from the M0 DISPLAY or its rootfs, as well as its historical command. The full replacement of `pmOS_root` is now **PROVEN for the M0 DISPLAY**, but this proof does not reconstruct the M1 preflight and does not demonstrate that it is identical to the M0 DISPLAY.

## Geometry and useful bytes for the M1 builder

**PROVEN** — The M0 geometry is recorded in `ProjetMobian-ancien-workspace/home-archives/redmi-k30-pro-postmarketos-reproduction/notes/d-repro-01-2026-08-29.md:145-162` and the `historical/weston/{control,post-clear}/build_userdata.py` scripts. The GPT of the surviving M1 was inspected along with its CRCs.

| Item | Golden and raw M0 DISPLAY | Raw M1 `archi-validation-01.img` |
| --- | ---: | ---: |
| Size | 1 490 026 496 bytes | 4 551 868 416 bytes |
| Sectors of 4 096 bytes | 363 776 | 1 111 296 |
| Disk GUID | `20f69d00-01ef-4f28-98d5-152e69f32ddf` | preserved |
| `pmOS_boot` | LBA 2048–62463, 60 416 sectors, ext2 | same bounds and same bytes |
| `pmOS_root` | LBA 62464–363519, 301 056 sectors | LBA 62464–1111039, 1 048 576 sectors |
| After root | 251 free sectors + 4 of GPT table + 1 of header | same organization at the new end |

**PROVEN** — `pmOS_root` starts at offset **255 852 544** (LBA **62 464** at sectors of **4 096 bytes**). Its historical size is **1 233 125 376 bytes**, i.e. **301 056 blocks** of 4 096 bytes; its last byte is **1 488 977 919**. The SHA-256 values of the saved raws are **`df323c63878533be9b8e44f2d3999466496c8d60c51e9b1961b8a5c4f7119965`** for the normal M0 and **`9f933e38966139bbb76bf96d2728e9620058dcb84028122d9b8974e333b966be`** for the M0 DISPLAY. For each of them, **all bytes before and after `pmOS_root` are identical to the golden**: the differences are confined to the root partition. Their assembly therefore consists in keeping the golden outside root and placing in it the root content specific to each variant; the bit-for-bit reconstruction attempt below concerns DISPLAY specifically.

**PROVEN historically / archive reference** — `Mobian-M0-DISPLAY-pmOS_root.ext4` is documented as measuring **1 233 125 376 bytes**, SHA-256 **`5377e414237b6c3f4de4d3f8b6574f56605bcf1222382a059598d5ee6e0b4119`**. A documented historical reconstruction copied the golden raw and then replaced **the entirety** of `pmOS_root` with this ext4, with the equivalent of:

```sh
dd if=Mobian-M0-DISPLAY-pmOS_root.ext4 of=Mobian-M0-DISPLAY-reconstruction-test.img bs=4096 seek=62464 count=301056 conv=notrunc,fsync
```

The reconstructed raw obtained the SHA-256 **`9f933e38966139bbb76bf96d2728e9620058dcb84028122d9b8974e333b966be`**, exactly that of the M0 DISPLAY raw recovered in the backup. This bit-for-bit identity is a **historical proof recorded in the archives**, and it does not correspond to the local test of 15 September, which produced a new ext4 with SHA `12384dd5...`. The recipe **golden D-repro-01 + full replacement of `pmOS_root` = M0 DISPLAY** is therefore proven; the analogous structure of the normal M0 is established by the identity of the bytes outside root, without confusing its root with the DISPLAY ext4.

**PROVEN** — The M1 GPT retains the boot partition GUID `64337b4d-7bea-4971-b03e-9083882c054c` (EFI type `c12a7328-f81f-11d2-ba4b-00a0c93ec93b`) and the root GUID `ef24217a-cf15-4f61-9633-cd279569a647` (Linux root ARM64 type `b921b045-1df0-41c3-af44-4c6f280d3fae`). Both entries carry the name GPT `primary` and the attributes `0`. `expand-gpt-4k.py` does not modify these fields.

**PROVEN** — `pmOS_boot` occupies the bytes **8 388 608–255 852 543** (247 463 936 bytes). The raw M1 slice and `output/archi-validation-01-partition1.bin` have the same SHA-256: **`6e2a1555a629126907c452a455ba12e78ee7e3862bbc39e376215569d9e7e03b`**. The filesystem is ext2, label `pmOS_boot`, UUID `7bd723c2-51d6-4015-b28b-2b38191bf765`, blocks 4K. The builder does not rewrite this partition: its M1 bytes come from the accepted BASE_RAW.

**PROVEN** — The builder creates a new ext4 of **4 294 967 296 bytes** from M0_TREE, copies the BASE_RAW, enlarges the copy, modifies the GPT and writes **all** of the new ext4 starting at byte **255 852 544** up to **4 550 819 839** (`phosh/scripts/build-m1-phosh.sh:387-396`). The old root (bytes 255 852 544–1 488 977 919), the old space after root and the old secondary GPT are entirely overwritten. No byte of the old root feeds the M1 result. The current local guardrail therefore no longer covers these bytes that are meant to be overwritten.

**PROVEN** — `phosh/scripts/expand-gpt-4k.py:11-50` keeps the LBA space 6–2047, rewrites four bytes of the protective MBR, the first 92 bytes of the primary GPT header and its table, then creates a secondary GPT at the new end. The raw M1 preserves GUIDs, types, attributes and partition names. The M0 size and the old root boundary can now be verified on the recovered golden, which also preserves **the exact bytes of the old secondary GPT**. That one is overwritten by the new ext4 in the M1 and is not used for its result.

**PROVEN for the inherited envelope** — The golden D-repro-01 can serve as BASE_RAW in the sense of the bytes preserved by M1. After the normal transformations of `expand-gpt-4k.py`, its first 255 852 544 bytes are bit-for-bit identical to those of `archi-validation-01`. **NOT VALIDATED** — The practical result of the full chain: no complete M1 build with this acceptance nor any corresponding phone test has been established yet.

**PROVEN** — The old check by global SHA also covered the bytes subsequently overwritten. The current local acceptance instead checks the exact size and the SHA of **the entire prefix actually inherited**, which covers the MBR, the primary GPT, the preserved spaces and all of `pmOS_boot` under a single identity. The guardrail passes with the real golden and the script remains syntactically valid. **NOT VALIDATED** — The behaviour of the full chain still has to be confirmed by a build and then by the phone.

## Synthetic Git chronology

**PROVEN** — The investigation went through the **56 accessible commits**, from the first `8d3e32d` (31 August) to HEAD `d2911e1` (14 September), their trees, references and reflogs. Linear history, a single local branch and its `origin` references, no tag or stash. The reflog preserves `3256f1b`, the first incarnation of the initial commit with **the same tree** as `8d3e32d`. Eight isolated blobs contain notes, README or AGENTS, without any additional M0 recipe. No `.img`, `.ext4`, `.tar` or raw of the chain was ever tracked; `.gitignore:1-52` excludes these artefacts.

| Commit(s), date | Generation, change and status |
| --- | --- |
| `8d3e32d`, 31 August | Import pmbootstrap v27, userdata variants **D-repro-01** modified by `debugfs`, bootstrap/closure/mmdebstrap M0-330. **Historical**; the D-repro-01 variants are not the M0 preflight. |
| `56ae176`, 1 September; `15f5d24`, 2 September | M0 BASE/DISPLAY configuration and Weston validation. Built ext4/raw/sparse are mentioned, without an assembly command tracked in Git. **Validated historically**; the golden + ext4 DISPLAY assembly is now **PROVEN experimentally**, without establishing the exact historical command. |
| `c538d66`, 3 September; M1 commits of 3–12 September | The M1 builder appears already **consuming** the M0 preflight and `rootfs-m0-display-work`; the following generations change the M1 system, not the making of the parent. **Historical then validated**. |
| `5e6dbb0`, `98d88a9`, 12 September | Variants of `build-unshare-330-inner.sh` for rootfs GPU71 then `rootfs-final-gpu72`; **directories**, not raw. **Historical**. |
| `be25432`, 13 September; `d2911e1`, 14 September | M0 documentation then move to `base/`, `phosh/` and `historical/`. No deleted or renamed script found makes the preflight. **Current**. |

**PROVEN** — `Mobian-M0-pmOS_root.ext4`, `Mobian-M0-DISPLAY-pmOS_root.ext4`, `mobian-m0-root-display.ext4` and `mobian-m0-rootfs-display.tar` appear neither as tracked paths nor in the textual versions inspected in Git; their traces belong to the unversioned workspace. M0 manifests, `.deb`, caches, images and generated trees were likewise never tracked. **UNKNOWN** — The existence of a local script lost outside Git: its absence from Git does not prove its past non-existence.


## Update of 15 September 2026 — M0 DISPLAY recipe effectively reconstructed

This section explicitly distinguishes the **historical recipe proven** from the **reconstruction carried out on 15 September 2026** in the surviving workspace.

### State of the artefacts available today

**PROVEN** — The following golden is present locally:

`/home/linuxagent/D-repro-01-userdata-rootfs-ssh-key-weston-post-clear-v2.img`

SHA-256:

`4ec785b85d48494847b81e6a02a74486725affe7707bd3de2dd466d91206be11`

Size: **1 490 026 496 bytes**.

This golden constitutes the **envelope** of the M0: the GPT, `pmOS_boot` and all bytes outside `pmOS_root` are kept as they are during the reconstruction.

**PROVEN** — The retained M0 DISPLAY tree is:

`/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/rootfs-m0-display-work`

Its size is approximately **731 MiB**.

**PROVEN** — The **installed package-set of the tree matches exactly the 330 package/version/architecture triplets** of the manifest:

`manifests/m0-minimal-closure.tsv`

The comparison of the three sorted leading columns is empty. The historical validations `dpkg-audit.txt`, `non-installed-states.tsv` and `package-set.diff` are likewise empty.

**PROVEN** — The following critical items match exactly the retained validation copies:

- `10-usb0.network`: SHA `af6ec67a...`
- SSH key-only configuration: SHA `47399978...`
- `authorized_keys`: SHA `4c0543a8...`
- `usr/share/kernel/xiaomi-lmi/kernel.release`: SHA `57e55963...`

### Reconstructed M0 DISPLAY recipe

The recipe actually used is:

1. **Copy the golden** without modifying it.
2. Build a new ext4 `pmOS_root` from:
   - **301056 blocks**
   - blocks of **4096 bytes**
   - **75360 inodes**
   - UUID `dba94dfe-0fb9-4f95-970e-22949f4e69dc`
   - label `pmOS_root`
   - journal of **8192 blocks**
3. Populate this ext4 directly from:
   `rootfs-m0-display-work`
   with `mke2fs -d`.
4. Verify the new ext4 with `e2fsck -fn`.
5. In a copy of the golden, replace the `pmOS_root` region:
   - starting LBA: **62464**
   - offset: **255852544 bytes**
   - length: **301056 × 4096 = 1233125376 bytes**
6. Verify that the bytes before `pmOS_root` are unchanged.
7. Verify that the injected ext4 is exactly the one that was built.
8. Verify the GPT with `fdisk -l -b 4096`.

The control userdata actually produced on 15 September is:

`/home/linuxagent/ProjetMobian-ancien-workspace/Mobian-M0/Mobian-M0-userdata-rebuild-test.img`

SHA-256:

`956bdf486262d578ffc6c196eb05bbdc730fe97c51656261610f042ccf850a5e`

The reconstructed `pmOS_root` has the SHA:

`12384dd5c42b4fd28bdf4892694029fa8324b2331a5c725c39194931698fb490`

and its size is exactly `1233125376` bytes.

**PROVEN** — `e2fsck -fn` completes the five passes without errors.

**PROVEN** — The bytes preceding `pmOS_root` are identical to the golden.

**PROVEN** — The `pmOS_root` region of the reconstructed userdata is bit-for-bit identical to the newly injected ext4.

**PROVEN** — The GPT read with sectors of 4096 bytes gives exactly:

| Partition | Start | End | Sectors |
| --- | ---: | ---: | ---: |
| p1 | 2048 | 62463 | 60416 |
| p2 | 62464 | 363519 | 301056 |

### Why the new rootfs SHA is not the old one

**PROVEN** — Reconstructing the `pmOS_root` from the tree yields `12384dd5...`, not the historical SHA `5377e414...`.

This **does not constitute proof of a functional difference in the contents of the tree**. `dumpe2fs` notably shows metadata generated during the new creation of the filesystem, including:

- filesystem creation date;
- last check date;
- `Directory Hash Seed`.

The reconstruction is therefore **not bit-identical to the old historical ext4** with the elements currently available.

**IMPORTANT** — The historical SHA `5377e414...` and the raw M0 DISPLAY `9f933e38...` remain historical references recorded in the archives. No old ext4 from 1–2 Gio has been found in the local locations inspected on 15 September. The backup disk `D:` potentially containing the working artifacts is not available from this workstation.

### Operational conclusion

The following recipe is now considered **functionally reproducible with the artifacts currently retained**:

`golden M0`
→ copy
→ `mkfs.ext4` 4K of 301056 blocks from `rootfs-m0-display-work`
→ injection at LBA 62464
→ ext4 verification
→ GPT verification 4K.

It **must not be described as a bit-for-bit reproduction of the historical M0 DISPLAY** as long as the old `pmOS_root.ext4` has not been recovered or the historical raw has not been compared to the result.

This recipe is distinct from the reproduction of the **M1 preflight** `b12eeb3c...`, whose exact historical transformation remains unknown.

## PIECES STILL MISSING FOR A ZERO BUILD

**Historically proven** — The golden D-repro-01 combined with the historical root DISPLAY ext4 of SHA-256 `5377e414237b6c3f4de4d3f8b6574f56605bcf1222382a059598d5ee6e0b4119` reconstructs the **M0 DISPLAY bit for bit** from SHA-256 `9f933e38966139bbb76bf96d2728e9620058dcb84028122d9b8974e333b966be`. **This exact historical ext4 is not currently available locally.** With the physically available artifacts, `rootfs-m0-display-work` makes it possible to rebuild a new ext4 (`12384dd5...`) and then a raw (`956bdf48...`) whose geometry and content are functionally consistent, but **not bit-identical to the historical references**. The hypothetical design of a new BASE_RAW with an arbitrary GPT is therefore not required for this current reconstruction, but bit-for-bit reproduction of the M0 DISPLAY still requires finding the exact historical ext4 (or an equivalent artifact making it possible to restore it). The saved normal M0 likewise shares all of its non-root bytes with the golden. These findings are not a recreation of the M1 preflight.

To **rebuild a functional M1** from the known M0 DISPLAY, the remaining points are distinct:

1. **PROVEN, admission prepared** — The local builder now controls the identity of the 255 852 544 bytes actually inherited rather than the global SHA of the historical preflight. The golden D-repro-01 satisfies this control and its transformed prefix reproduces bit-for-bit that of the validated M1.
2. **UNKNOWN, validation remaining** — Build and check a complete M1 by this route, then validate the resulting userdata on a phone. The historical M1 `archi-validation-01` has been validated, but not this new entry.

To **reproduce the historical preflight bit for bit** `Mobian-M0-userdata-rootfs-330-display-preflight.img` of SHA `b12eeb3c...`:

3. **UNKNOWN, work remaining** — Identify and prove the exact transformation from the M0 DISPLAY or its rootfs, then compare the result to the expected SHA. No identical historical preflight has been recreated.

To **actually rebuild from scratch `rootfs-final-330` and its DISPLAY descendants**:

4. **PROVEN, work remaining** — Retrieve/rebuild the **exact 330 `.deb`** of the closure and verify size, version, architecture and SHA. The manifests identify them but do not guarantee their availability; no download has been attempted.
5. **PROVEN, work remaining** — Fix the old absolute paths of `m0-minimal-closure.tsv` or adapt its consumer. The expected SHAs must remain those of the exact archives.
6. **UNKNOWN, work remaining** — Reconstruct and verify the reproducible transition `rootfs-final-330` → `rootfs-m0-display-work`, including the DISPLAY adaptations. The existence of the second does not provide the exhaustive recipe.

The 4–6 points are **not necessary** to rebuild the M0 DISPLAY image already saved from the golden and its ext4. The possibility of a functional M1 via an adapted entry, the bit-for-bit reproduction of the historical preflight and the reconstruction of the rootfs from the exact 330 packages remain three distinct goals.
linuxagent@AsusTUFGaming:~$
