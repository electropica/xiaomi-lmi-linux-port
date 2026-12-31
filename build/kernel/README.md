# Kernel build boundary

> **Current kernel:** the test phone has moved to Linux 7.3.7. The D-repro / 4.19 information below is historical; it is not a verified recipe for rebuilding the current kernel. See [the state of the 7.3 port](../../docs/status/LINUX-7.3-PORT.md).

This directory is reserved for a future portable kernel/boot build entry
point. The repository currently tracks selected downstream configuration and
patches under `kernel/`, but it does not yet contain a source-locked,
end-to-end recipe that reproduces the externally validated D-repro boot.

The D-repro boot remains a separate external artifact. The current
`build/userdata/` flow modifies only a copy of the userspace userdata and does
not rebuild or replace that boot. Kernel/DTB diagnostic builds must remain
separate and must not be described as production boot replacements unless
their inputs, output identities, and hardware validation are documented.