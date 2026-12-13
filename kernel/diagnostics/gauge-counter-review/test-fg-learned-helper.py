#!/usr/bin/env python3
"""Compile only the proposed helper with mocked NVMEM; never accesses hardware."""
import pathlib, subprocess, tempfile

here = pathlib.Path(__file__).resolve().parent
lines = (here / 'fg-learned-capacity-proposal.patch').read_text().splitlines()
start = next(i for i, line in enumerate(lines)
             if line.startswith('+static int qcom_fg_get_learned_capacity('))
added = []
for line in lines[start:]:
    if not line.startswith('+') or line.startswith('+++'):
        break
    added.append(line[1:])
helper = '\n'.join(added) + '\n'
prefix = r'''
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint64_t u64;
struct device_node { int dummy; };
struct device { struct device_node *of_node; };
struct mutex { int held; };
static u64 fake_boottime = 1;
static u64 ktime_get_boottime_seconds(void) { return fake_boottime; }
static void mutex_lock(struct mutex *m) { m->held++; }
static void mutex_unlock(struct mutex *m) { m->held--; }
struct qcom_fg_ops { int dummy; };
static const struct qcom_fg_ops ops_fg_gen4 = {0}, other_ops = {0};
struct qcom_fg_chip { struct device *dev; const struct qcom_fg_ops *ops;
 struct mutex learned_lock; u64 learned_retry; int learned_uah; bool learned_valid; };
struct nvmem_device { int dummy; };
static struct nvmem_device provider;
static int name_ok, provider_ok, read_rc, put_count, get_count, read_count;
static u8 input[2];
#define IS_ERR(p) ((p) == NULL)
#define dev_dbg(...) ((void)0)
static int of_property_match_string(struct device_node *node, const char *prop, const char *name)
{ (void)node; (void)prop; (void)name; return name_ok ? 0 : -1; }
static struct nvmem_device *of_nvmem_device_get(struct device_node *node, const char *name)
{ (void)node; (void)name; get_count++; return provider_ok ? &provider : NULL; }
static int nvmem_device_read(struct nvmem_device *dev, unsigned int offset, size_t len, void *out)
{ (void)dev; read_count++; if (offset != 0x91 || len != 2) return -EINVAL; memcpy(out,input,2); return read_rc; }
static void nvmem_device_put(struct nvmem_device *dev) { (void)dev; put_count++; }
'''
suffix = r'''
static int expect(int got, int expected, const char *name)
{ if (got != expected) { fprintf(stderr, "%s: %d != %d\n",name,got,expected); return 1; } return 0; }
int main(void)
{
 struct device_node node = {0}; struct device dev = {&node};
 struct qcom_fg_chip chip = {.dev = &dev, .ops = &ops_fg_gen4}; int value = -1, failures = 0;
 name_ok = 0; provider_ok = 1; read_rc = 2;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"missing property");
 chip.ops = &other_ops; name_ok = 1;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"wrong generation");
 chip.ops = &ops_fg_gen4; provider_ok = 0;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"provider missing");
 provider_ok = 1;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"retry throttled");
 failures += expect(get_count,1,"provider lookup throttled");
 fake_boottime += 61;
 provider_ok = 1; read_rc = -EIO;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"read failure");
 fake_boottime += 61;
 read_rc = 1; failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"short read");
 fake_boottime += 61;
 read_rc = 2; input[0] = 0; input[1] = 0;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"empty");
 fake_boottime += 61;
 input[0] = 0xff; input[1] = 0xff;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),-ENODATA,"erased");
 fake_boottime += 61;
 input[0] = 0xad; input[1] = 0x0a;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),0,"valid return");
 failures += expect(value,2733000,"valid capacity");
 input[0] = 0xae;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),0,"cached return");
 failures += expect(value,2733000,"cached capacity");
 failures += expect(read_count,5,"cached read avoided");
 fake_boottime += 3601;
 failures += expect(qcom_fg_get_learned_capacity(&chip,&value),0,"refresh return");
 failures += expect(value,2734000,"refreshed capacity");
 failures += expect(put_count,6,"provider released");
 failures += expect(chip.learned_lock.held,0,"mutex released");
 if (!failures) puts("FG_HELPER_MOCK_CASES_PASS");
 return failures ? 1 : 0;
}
'''
with tempfile.TemporaryDirectory(prefix='lmi-fg-review-') as tmp:
    c = pathlib.Path(tmp) / 'test.c'; exe = pathlib.Path(tmp) / 'test'
    c.write_text(prefix + helper + suffix)
    subprocess.run(['cc', '-std=c11', '-Wall', '-Wextra', '-Werror', '-o', str(exe), str(c)], check=True)
    subprocess.run([str(exe)], check=True)
