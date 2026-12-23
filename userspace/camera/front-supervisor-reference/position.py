"""Offline-only reimplementation of the observed vendor endpoint angle comparison.
No device access, ioctls, motor control, calibration writes or external calls.
"""
import math,struct,re

def decode(raw):
 if len(raw)!=8:raise ValueError('Hall frame must contain eight bytes')
 if raw[0]&1 or raw[1]&0x80 or not raw[1]&1:raise ValueError('Hall status invalid or not data-ready')
 return struct.unpack('>hhh',bytes(raw[2:8]))

def angle_units(y,z):
 if not math.isfinite(y) or not math.isfinite(z) or (y==0 and z==0):raise ValueError('Undefined Hall angle')
 return math.atan2(z,y)*10000.0

def within_endpoint(xyz,reference,lower,upper):
 if len(xyz)!=3 or len(reference)!=3:raise ValueError('Expected three axes')
 if not math.isfinite(lower) or not math.isfinite(upper) or lower>upper:raise ValueError('Invalid threshold')
 delta=angle_units(xyz[1],xyz[2])-angle_units(reference[1],reference[2])
 # Match the inspected vendor comparison: no angle wrapping added.
 return {'angle_delta_units':delta,'within_vendor_window':lower<=delta<=upper}

def parse_table(text):
 rows={}
 pattern=r'^pos : ([0-9]+(?:\.[0-9]+)?), mag \(uT\) : (-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?)$'
 for line in text.splitlines():
  m=re.fullmatch(pattern,line.strip())
  if not m:continue
  pos=float(m[1]);xyz=tuple(float(m[i]) for i in (2,3,4))
  if not pos.is_integer() or pos in rows or not all(math.isfinite(x) for x in xyz):raise ValueError('Invalid or duplicate calibration position')
  rows[int(pos)]=xyz
 if 0 not in rows or 8 not in rows:raise ValueError('Required reference positions missing')
 return rows
