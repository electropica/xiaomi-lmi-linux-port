# Debian ARM64 test environment

These experimental scripts prepare an ARM64 Debian trixie chroot and launch, at the operator's request, the Snapshot or libcamera recipes without relying on the old WSL caches. They do not contact the phone and do not install the products built. The environment downloads packages and uses several gigabytes; ARM64 emulation can be slow.

On a Linux host with `debootstrap`, `debian-archive-keyring`, `unshare` and `binfmt_misc`/QEMU ARM64 support enabled, check the plan then create a new directory on a Linux file system:

```sh
sudo bash bootstrap.sh --plan /chemin/absolu/chroot-neuf
sudo bash bootstrap.sh --execute /chemin/absolu/chroot-neuf
```

The second command downloads Debian and the build dependencies: it does not compile the project. If it fails, the partial directory is kept for diagnosis; do not reuse it as a complete environment.

Each build needs a fresh identifier. The sources are downloaded and verified, the Cargo dependencies are fetched for Snapshot, then the repository's scripts build inside the chroot:

```sh
sudo bash run-build.sh /chemin/absolu/chroot-neuf snapshot essai-snapshot-1
sudo bash run-build.sh /chemin/absolu/chroot-neuf libcamera essai-libcamera-1
```

The results are under `chroot-neuf/work/<identifiant>/output`; the logs should be kept in case of failure. Do not rerun with the same identifier: choose another one after diagnosis. The recipes reject warnings detected in their build logs. They do not yet preserve the cache between attempts.

The libcamera recipe disables documentation generation for the `nodoc` profile. In the test chroot, a legacy diversion of the libc loader can cause `dpkg-shlibdeps` warnings: the runner checks its state, works in a temporary private layer of the dpkg base and compares the dependencies of the six packages against a previous reference. The chroot's base remains unchanged. The JPEG and SDL dependencies of the `cam` tool are accepted if their libraries are actually linked to the binary; any other difference interrupts the validation.

For the libcamera failure that already occurred during documentation generation, `resume-libcamera.sh /chemin/chroot identifiant-libcamera` resumes the objects of the build concerned. This resumption is specific to this error and to the documented dependency reference; it does not replace diagnosing other failures.

If this first resumption failed on non-empty `Documentation` directories, `resume-libcamera-doc.sh /chemin/chroot identifiant-libcamera` deletes only the three generated HTML directories after checking their paths, then reuses the compiled objects. It does not modify the phone's data.

The bootstrap was run on WSL with manual intervention to restore `/proc` and `/sys`, since fixed in the script. Snapshot was then built successfully; libcamera was built after resumptions and review of the dependencies. The latest fixes have not yet been replayed end to end in a pristine chroot. The system packages are not pinned: they may evolve or disappear, so this recipe does not guarantee byte-for-byte reproduction. Compare versions and validate ABI, signatures and hardware behaviour before any deployment.