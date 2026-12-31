# Candidate libcamera: stream shutdown

**Later experiment:** `softisp-black-reconfigure.patch` resets the black-level measurement state when the software ISP is reconfigured. It addresses a possible stale exposure/gain state that could leave the black level at its maximum. The patched packages were installed, and rear preview survived several reopenings and a short recording. This is not proof that the observed black-screen cause was conclusively identified or eliminated; the patch applies after the locally retained front-LUT changes, not directly to pristine Debian source.

This experimental patch bundles the local colour and rear-rotation fixes together with adaptations of message and buffer handling to the shutdown of software processing. It targets the **Debian libcamera 0.4.0-7** source, with its Debian patches already applied. In particular it carries over the upstream commits `72a890e11ada`, `9bc8b6a573a6`, `b72d78947557`, `ba4715ffedea`, `cd32e069ecf2` and `86ffaf936dc6`, as well as a selective test and a compatibility override. Consult the licences and notices of the Debian source and of libcamera.

The candidate package was built, the `message` test passed, and the exported symbols and checked dependencies were preserved. A symbol comparison does not establish full ABI compatibility. Rear captures and a few supervised toggles worked with isolated loading; smoothness and image quality remain insufficient. **Not durably installed, not validated for everyday use.**

## Preparing the source

Obtain and verify with Debian the signed source `libcamera_0.4.0-7.dsc` and its archives, then extract it with `dpkg-source -x`. SHA-256 fingerprints of the files used:

```text
4bea748710fdc0dec694e19e0a838f4329da5f8fc851725a8820848cbda46279  libcamera_0.4.0-7.dsc
32a0a2b91f03f16a191b8fbe48fdcf886e8153c367569301bfd1bf70ebb4dcc0  libcamera_0.4.0.orig.tar.bz2
e1e1a9a0726cf7e446926ac849018a02f9b497951062e1982be761a039ce6271  libcamera_0.4.0-7.debian.tar.xz
```

From this directory: `sh prepare-source.sh /chemin/source-debian-extraite /chemin/candidate`. The ten input files are verified and the patch is applied without fuzz. This preparation does not build.

## Building in an isolated ARM64 environment

First install the Debian dependencies listed in `debian/control`, along with the Debian build tools, Meson, Ninja and Python, then run `bash build-source-arm64.sh /chemin/candidate /chemin/build-neuf`. The recipe checks the dependencies, disables documentation for the `nodoc` profile, builds local packages with `-Werror`, runs the `message` test and rejects a log containing warnings or errors. It installs nothing. The [isolated runner](../../../build/arm64-build-env/README.md) handles a historic libc diversion in a private layer, then compares the packages' dependencies against a reference. The additional JPEG and SDL dependencies of `cam` are accepted only if the corresponding libraries are actually linked; any other difference blocks validation.

The build in the new environment succeeded after two attempts. The IPA signatures, the `message` test and the symbols exported by the two libraries were checked; the additional JPEG and SDL dependencies correspond to libraries actually linked into `cam`. The corrected recipe **has not yet been run end to end in a clean environment** and does not pin system dependencies. It replaces neither a complete ABI verification nor a validated installation and rollback procedure.