"""Hall V1 observation for an experimental supervisor; never commands motor.

Conclusions depend on the AK09970N documented complete-read/DRDY behavior and
the driver's serialized V1 transfers. A reading is an estimate, not proof of
physical position. A real motion supervisor must enforce its own guards.
"""
import errno
import fcntl
import math
import select
import struct
import time

HALL_SNAPSHOT_V1 = 0x80204D73


class HallFrontBackend:
    def __init__(self, fd, classify, *, max_age_ns=500_000_000, timeout=1.6,
                 ioctl=fcntl.ioctl, clock_ns=None, poller=None):
        self.fd, self.classify = fd, classify
        self.max_age_ns, self.timeout, self.ioctl = max_age_ns, timeout, ioctl
        self.clock_ns = clock_ns or (lambda: time.clock_gettime_ns(time.CLOCK_BOOTTIME))
        self.poller = poller or select.poll()
        if poller is None:
            self.poller.register(fd, select.POLLIN | select.POLLERR | select.POLLHUP)
        self.seq, self.ends, self.marker = 0, [], None

    def begin(self, marker_ns):
        if type(marker_ns) is not int or marker_ns < 0:
            raise ValueError('bad marker')
        self.marker, self.ends = marker_ns, []

    def read(self):
        if self.marker is None:
            raise RuntimeError('window not started')
        deadline = self.clock_ns() + int(self.timeout * 1_000_000_000)
        while self.clock_ns() < deadline:
            events = self.poller.poll(100)
            if any(flags & (select.POLLERR | select.POLLHUP | select.POLLNVAL) for _, flags in events):
                raise OSError('Hall poll failed')
            if not events:
                continue
            data = bytearray(32)
            try:
                self.ioctl(self.fd, HALL_SNAPSHOT_V1, data, True)
            except OSError as exc:
                if exc.errno == errno.ENODATA:
                    self.ends = []
                    continue
                raise
            seq, start, end, raw = struct.unpack('<QQQ8s', data)
            now = self.clock_ns()
            if seq == self.seq:
                # V1 can return a cached snapshot while poll remains readable.
                # It is never counted again and does not invalidate later reads.
                time.sleep(0.002)
                continue
            if seq < self.seq:
                raise RuntimeError('Hall sequence went backwards; reinitialisation required')
            if (start <= self.marker or not start <= end <= now
                    or now - end > self.max_age_ns or raw[0] & 1
                    or raw[1] & 0x80 or not raw[1] & 1):
                self.ends = []
                continue
            self.seq = seq
            prior = self.ends[-2:]
            self.ends = (self.ends + [end])[-2:]
            if len(prior) < 2:
                continue
            # Two completed DRDY reads bound the start of the later
            # conversion, assuming non-overlapping sensor conversions.
            if start < prior[-1] or now - prior[0] > self.max_age_ns:
                self.ends = []
                continue
            estimate = self.classify(raw)
            if estimate not in ('bottom', 'top'):
                raise ValueError('unknown or ambiguous Hall position')
            return seq, prior[0] / 1e9, estimate
        raise TimeoutError('No valid fresh Hall conversion before deadline')


def classify_endpoints(raw, decode, compare, table, thresholds):
    words = decode(raw)  # historical calibration uses the same raw-word order
    found = []
    for label, row in (('bottom', 0), ('top', 8)):
        name = label.capitalize()
        result = compare(words, table[row], thresholds[name+'Min'], thresholds[name+'Max'])
        if result['within_vendor_window']:
            found.append(label)
    return found[0] if len(found) == 1 else 'unknown'
