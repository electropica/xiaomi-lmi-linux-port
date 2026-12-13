#!/usr/bin/env python3
"""Offline reproduction of the archived Gen4 CC_SOC_SW scaling; no device access."""
import sys
import unittest

CC_SOC_30BIT = (1 << 30) - 1
GEN4_PARTITIONS = ((0, 63), (64, 169), (170, 274), (275, 299), (300, 405), (406, 486))
GEN4_DMA_BASES = (0x4400, 0x4500, 0x4600, 0x4700, 0x4800, 0x4900)

def gen4_partition_offset(word, offset=0):
    """Return vendor partition index and relative byte offset; not an SPMI address."""
    if offset not in (0, 1):
        raise ValueError('Gen4 word offset must be 0 or 1')
    for index, (first, last) in enumerate(GEN4_PARTITIONS):
        if first <= word <= last:
            return index, (word - first) * 2 + offset
    raise ValueError('word outside archived Gen4 partition map')

def reference_dma_address(word, offset=0):
    """Archived Android mapping only; this function never accesses hardware."""
    index, relative = gen4_partition_offset(word, offset)
    return GEN4_DMA_BASES[index] + 0x20 + relative

def reference_sdam_capacity_uah(data, reported_size):
    """Decode an already captured 2-byte SDAM value; never read a device."""
    if reported_size < 0x53 or len(data) != 2:
        raise ValueError('SDAM range or length invalid')
    mah = int.from_bytes(data, 'little')
    if mah in (0, 0xffff):
        raise ValueError('capacity missing or erased')
    return mah * 1000

def counter_uah(raw_u32, learned_uah):
    if not 0 <= raw_u32 <= 0xffffffff:
        raise ValueError('raw value must be an unsigned 32-bit integer')
    if not 0 < learned_uah <= 20_000_000:
        raise ValueError('learned capacity outside review range')
    signed = raw_u32 if raw_u32 < 0x80000000 else raw_u32 - (1 << 32)
    product = signed * learned_uah
    # C's div_s64 truncates towards zero, unlike Python's // for negatives.
    return (abs(product) // CC_SOC_30BIT) * (-1 if product < 0 else 1)

class ConversionTests(unittest.TestCase):
    def test_zero_and_full(self):
        self.assertEqual(counter_uah(0, 2_617_000), 0)
        self.assertEqual(counter_uah(CC_SOC_30BIT, 2_617_000), 2_617_000)
    def test_half_and_sign(self):
        self.assertEqual(counter_uah(0x20000000, 2_617_000), 1_308_500)
        self.assertEqual(counter_uah(0xe0000000, 2_617_000), -1_308_500)
        self.assertEqual(counter_uah(0xffffffff, 2_617_000), 0)
    def test_invalid_inputs(self):
        for raw, cap in [(-1, 2_617_000), (1 << 32, 2_617_000), (0, 0), (0, 20_000_001)]:
            with self.assertRaises(ValueError): counter_uah(raw, cap)
    def test_partition_mapping(self):
        self.assertEqual(gen4_partition_offset(464), (5, 116))
        self.assertEqual(gen4_partition_offset(287), (3, 24))
        self.assertEqual(gen4_partition_offset(406, 1), (5, 1))
        self.assertEqual(reference_dma_address(464), 0x4994)
        self.assertEqual(reference_dma_address(287), 0x4738)
        with self.assertRaises(ValueError): gen4_partition_offset(487)
    def test_sdam_capacity(self):
        self.assertEqual(reference_sdam_capacity_uah(bytes.fromhex('ad0a'), 0x53), 2_733_000)
        with self.assertRaises(ValueError): reference_sdam_capacity_uah(bytes.fromhex('ad0a'), 0x52)
        with self.assertRaises(ValueError): reference_sdam_capacity_uah(b'\xad', 0x53)
        with self.assertRaises(ValueError): reference_sdam_capacity_uah(b'\x00\x00', 0x53)
        with self.assertRaises(ValueError): reference_sdam_capacity_uah(b'\xff\xff', 0x53)

if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        sys.argv = sys.argv[:1]; unittest.main()
    elif len(sys.argv) == 3:
        print(counter_uah(int(sys.argv[1], 0), int(sys.argv[2], 0)))
    else:
        raise SystemExit('usage: gauge-counter-conversion.py RAW_U32 LEARNED_UAH | --test')
