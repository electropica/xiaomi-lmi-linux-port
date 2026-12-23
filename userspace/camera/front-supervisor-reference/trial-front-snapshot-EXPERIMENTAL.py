"""One supervised motor cycle; default is an offline plan. No camera HAL access.
The injected cycle/recovery logic is shared by the real and simulated backends.
"""
import json,sys,time,os,signal,struct,hashlib,gzip,fcntl,select,subprocess,errno,math
from collections import namedtuple
from pathlib import Path
from position import decode,within_endpoint,parse_table
ROOT=Path(__file__).resolve().parent
AUTO=0x40284468
STATE=0x80284478
HALL_ACTIVE=0x400b4d6e
HALL_DATA=0x800b4d71
CONFIG='531cb462c77d2cb135917cb0ed678f152b96dffe6b5bd690cbd9895a384b39a5'
CALIB='REDACTED_LOCAL_CALIBRATION'
VENDOR='644a71a3ec86349ae55cdd4c68593246b39dfc7f02a6ed14937fa878c48ce89d'

STATE_SCHEMA=2
UNKNOWN='unknown'
STOPPED='stopped'
NOT_STOPPED='not-stopped'
HallSample=namedtuple('HallSample','generation acquired_at estimate')

def initial_state():
 return dict(schema=STATE_SCHEMA,phase='initial',up_attempted=False,
             down_attempted=False,recovery_attempted=False,needs_retract=False,
             up_command_transmitted=False,down_command_transmitted=False,
             driver_state=UNKNOWN,position_estimate=UNKNOWN,
             client_phase='not-started',client_finished=None,
             wrapper_returncode=None,success=False)

def invalidate_position(s):
 s.update(driver_state=UNKNOWN,position_estimate=UNKNOWN)

def verified_hall_age(b):
 age=getattr(b,'hall_max_age',lambda:None)()
 return age if type(age) in (int,float) and math.isfinite(age) and age>0 else None

def has_driver_contract(b):
 # The backend must certify that STOP excludes an accepted but queued move.
 return getattr(b,'driver_quiescence_supported',lambda:False)() is True

def observe_position(b):
 """Return (driver observation, estimated endpoint), not physical proof.

 A backend may opt in only with a documented acquisition generation and
 timestamp in the read clock's domain, and a justified maximum sample age.
 The legacy readiness bit, repeated bytes and ioctl return time do not qualify.
 """
 contract=verified_hall_age(b)
 if contract is None or not has_driver_contract(b):
  return UNKNOWN,UNKNOWN
 before=b.read_driver_state()
 if before!=STOPPED:return (NOT_STOPPED if before==NOT_STOPPED else UNKNOWN),UNKNOWN
 fence=b.now()
 begin=getattr(b,'begin_hall_window',None)
 if begin is not None:begin(fence)
 try:
  samples=[b.read_hall_sample() for _ in range(3)]
 except (OSError,ValueError):
  samples=[]
 after=b.read_driver_state()
 if after!=STOPPED:return (NOT_STOPPED if after==NOT_STOPPED else UNKNOWN),UNKNOWN
 now=b.now()
 if not samples or not math.isfinite(fence) or not math.isfinite(now):
  return STOPPED,UNKNOWN
 prior_generation=-1; prior_time=fence; estimate=UNKNOWN
 for sample in samples:
  if not isinstance(sample,HallSample):return STOPPED,UNKNOWN
  g,t,p=sample
  if (type(g) is not int or g<=prior_generation
      or type(t) not in (int,float) or not math.isfinite(t)
      or not prior_time<t<=now or now-t>contract
      or p not in ('bottom','top') or (estimate!=UNKNOWN and estimate!=p)):
   return STOPPED,UNKNOWN
  prior_generation,prior_time,estimate=g,t,p
 return STOPPED,estimate

def save_observation(b,s):
 invalidate_position(s)
 try:
  s['driver_state'],s['position_estimate']=observe_position(b)
 except (OSError,ValueError,RuntimeError) as e:
  s['observation_error']=type(e).__name__+': '+str(e)
 else:s.pop('observation_error',None)
 b.persist(s)
 b.log({'event':'position-observation','driver_state':s['driver_state'],
        'driver_stopped':{STOPPED:True,NOT_STOPPED:False}.get(s['driver_state']),
        'position_estimate':s['position_estimate']})
 return s['position_estimate']

def require_position(b,s,expected):
 if save_observation(b,s)!=expected:
  raise RuntimeError(expected+' position not established; automatic movement blocked')

def issue(b,s,direction,phase,expected):
 if s[direction+'_attempted'] is not False:
  raise RuntimeError('Command intent already recorded')
 # Reserve before ioctl. A crash here can consume a command without sending it.
 # Never clear the reservation on an error, even if delivery seems unlikely.
 invalidate_position(s)
 s.update(phase=phase,needs_retract=True)
 s[direction+'_attempted']=True
 s[direction+'_command_transmitted']=None
 b.persist(s)
 # Writing the intent can take long enough to age the original evidence.
 # Revalidate after the write; no logging or writes on the path to ioctl.
 driver,position=observe_position(b)
 if driver!=STOPPED or position!=expected:
  s.update(driver_state=driver,position_estimate=position)
  s[direction+'_command_transmitted']=False
  b.persist(s)
  raise RuntimeError('Position changed or expired before '+direction+' command; no send')
 b.move(direction)
 # A successful return is the only transmission acknowledgement we record.
 # A crash after delivery but before this write leaves the result unknown.
 s[direction+'_command_transmitted']=True
 b.persist(s)
 b.log({'event':'motor-command','direction':direction,
        'meaning':'ioctl returned successfully, not physical motion'})

def acquire_observations(b,s,require_client=False):
 for supported, label in ((verified_hall_age(b) is not None,'Hall acquisition freshness'),
                          (has_driver_contract(b),'Driver quiescence')):
  if not supported:
   invalidate_position(s);b.persist(s)
   raise RuntimeError(label+' contract missing; no automatic movement')
 if require_client and getattr(b,'client_scope_supported',lambda:False)() is not True:
  invalidate_position(s);b.persist(s)
  raise RuntimeError('Client containment contract missing; no automatic movement')
 try:b.enable()
 except (OSError,ValueError,RuntimeError) as e:
  invalidate_position(s);b.persist(s)
  raise RuntimeError('Hall unavailable; no automatic movement') from e

def cycle(b,s):
 if (s.get('schema')!=STATE_SCHEMA or s.get('phase')!='initial'
     or any(s.get(k) is not False for k in ('up_attempted','down_attempted',
                                            'recovery_attempted','needs_retract'))
     or s.get('client_phase')!='not-started'):
  raise RuntimeError('Cycle requires a fresh journal')
 acquire_observations(b,s,require_client=True)
 require_position(b,s,'bottom')
 issue(b,s,'up','extending','bottom')
 require_position(b,s,'top')
 # Record *possible* client existence BEFORE the spawn; a failed/interruptible
 # launch is not a proof that no client or descendant exists.
 s.update(phase='client',client_phase='launch-pending',client_finished=None)
 invalidate_position(s);b.persist(s)
 app=subprocess.Popen(['runuser','-u','mobian','--','env','XDG_RUNTIME_DIR=/run/user/1000',
                     'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus',
                     'WAYLAND_DISPLAY=wayland-0','DISPLAY=:0','XDG_CURRENT_DESKTOP=Phosh:GNOME',
                     '/usr/bin/snapshot'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                     text=True,start_new_session=True)
 s['client_phase']='launched';b.persist(s)
 timed_out=False
 try:stdout,stderr=app.communicate(timeout=45)
 except subprocess.TimeoutExpired:
  timed_out=True
  try:os.killpg(app.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:stdout,stderr=app.communicate(timeout=4)
  except subprocess.TimeoutExpired:
   try:os.killpg(app.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   stdout,stderr=app.communicate(timeout=3)
 if type(app.returncode) is not int:
  raise RuntimeError('Client wrapper exit not observed')
 s.update(client_phase='wrapper-exited',wrapper_returncode=app.returncode,
          client_timed_out=timed_out);b.persist(s)
 # Wrapper return and drained pipes are not proof that descendants are gone.
 scope=getattr(b,'client_scope_empty',lambda app:None)(app)
 s['client_finished']=scope if type(scope) is bool else None
 if scope is True:s['client_phase']='finished'
 b.persist(s)
 b.log({'event':'snapshot','returncode':app.returncode,'timeout':timed_out,
        'client_finished':s['client_finished'],'stdout':stdout[-4000:],
        'stderr':stderr[-4000:]})
 if scope is not True:raise RuntimeError('Client scope not confirmed empty')
 if app.returncode and not timed_out:raise RuntimeError('Snapshot exited with error')
 require_position(b,s,'top')  # Evidence from before the app wait is stale.
 issue(b,s,'down','retracting','top')
 require_position(b,s,'bottom')
 s.update(phase='complete',needs_retract=False,success=not timed_out and app.returncode==0)
 b.persist(s)

def client_cleared(s):
 return ((s.get('client_phase')=='not-started' and s.get('client_finished') is None
          and s.get('wrapper_returncode') is None)
         or (s.get('client_phase')=='finished' and s.get('client_finished') is True
             and type(s.get('wrapper_returncode')) is int))

def recognized(s):
 if (not isinstance(s,dict) or s.get('schema')!=STATE_SCHEMA
     or any(type(s.get(k)) is not bool for k in ('up_attempted','down_attempted',
                                                 'recovery_attempted','needs_retract'))
     or 'client_finished' not in s or 'wrapper_returncode' not in s):
  return False
 for d in ('up','down'):
  ack=s.get(d+'_command_transmitted','missing')
  if s[d+'_attempted']:
   if ack is not None and type(ack) is not bool:return False
  elif ack is not False:return False
 return not s['down_attempted'] or s['up_attempted']

def recovery(b,s):
 try:
  if not recognized(s):
   raise RuntimeError('Unrecognized journal; manual review required; no movement')
  if not s['needs_retract']:return
  # Persist the one recovery decision even on a block. An existing down intent
  # (including an unknown ioctl result) is never retried or erased.
  if not s['up_attempted'] or s['down_attempted'] or s['recovery_attempted']:
   raise RuntimeError('No automatic retry; manual review required')
  s.update(phase='recovery-check',recovery_attempted=True)
  invalidate_position(s);b.persist(s)
  try:
   if not client_cleared(s):raise RuntimeError('End of client not confirmed')
   acquire_observations(b,s)
   estimate=save_observation(b,s)
   if estimate not in ('bottom','top'):
    raise RuntimeError('Stopped driver and fresh position not established')
   if estimate=='top':
    issue(b,s,'down','recovering','top')
    require_position(b,s,'bottom')
  except (OSError,ValueError,RuntimeError) as e:
   s.update(phase='recovery-blocked',recovery_error=str(e))
   b.persist(s);raise
  s.update(phase='recovered' if estimate=='top' else 'already-bottom',needs_retract=False)
  b.persist(s)
 finally:b.disable()

def check_previous_state(previous):
 # Do not silently erase the latch by starting another supervised cycle.
 if (not recognized(previous) or previous['needs_retract'] is not False
     or previous.get('phase') not in ('complete','recovered','already-bottom')
     or previous.get('position_estimate')!='bottom'
     or previous.get('driver_state')!=STOPPED or not client_cleared(previous)):
  raise RuntimeError('Previous journal not settled; manual review required')


class Real:
 def __init__(self):
  self.hall=None;self.motor=None
  event_file=ROOT/'events.json'
  self.events=json.loads(event_file.read_text()) if event_file.exists() else []
  self.restore=ROOT/'restore.json'
  if self.restore.exists():self.base=bytearray(json.loads(self.restore.read_text()))
  else:self.base=None
  table=(ROOT/'hall_calidata.txt').read_bytes()
  assert hashlib.sha256(table).hexdigest()==CALIB,'Calibration changed'
  self.table=parse_table(table.decode())
  import xml.etree.ElementTree as ET
  doc=ET.fromstring((ROOT/'mi_camera_config.xml').read_bytes())
  self.threshold={n.tag:float(n.text) for n in doc.find('DaemonDataConfig')}
 def log(self,event):
  event['monotonic']=time.monotonic();self.events.append(event)
  (ROOT/'events.json').write_text(json.dumps(self.events,indent=2))
 def persist(self,s):
  # Sync the intent before command delivery, including the renamed directory entry.
  p=ROOT/'state.json';tmp=ROOT/'state.tmp'
  with tmp.open('w') as stream:
   json.dump(s,stream,indent=2);stream.flush();os.fsync(stream.fileno())
  os.replace(tmp,p)
  fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY)
  try:os.fsync(fd)
  finally:os.close(fd)
 def hall_max_age(self):
  # V1 adapter exists but endpoint interpretation and conversion timing have
  # not yet been qualified on this physical sensor; keep the gate closed.
  return None
 def driver_quiescence_supported(self):
  # Remains closed until the complete real driver/queue contract is qualified.
  return False
 def client_scope_supported(self):return False
 def client_scope_empty(self,app):
  # No proven per-launch process containment/emptiness contract in this artifact.
  return None
 def now(self):
  return time.clock_gettime_ns(time.CLOCK_BOOTTIME)/1e9
 def begin_hall_window(self,fence):
  if self.hall is None:raise RuntimeError('Hall not enabled')
  from hall_front_backend import HallFrontBackend,classify_endpoints
  classify=lambda raw:classify_endpoints(raw,decode,within_endpoint,self.table,self.threshold)
  if getattr(self,'hall_reader',None) is None:
   self.hall_reader=HallFrontBackend(self.hall,classify,poller=self.poll)
  self.hall_reader.begin(int(fence*1e9))
 def read_hall_sample(self):
  if getattr(self,'hall_reader',None) is None:raise RuntimeError('Hall window not started')
  return HallSample(*self.hall_reader.read())
 def read_driver_state(self):
  if self.motor is None:self.motor=os.open('/dev/ti-drv8846',os.O_RDWR|os.O_NONBLOCK|os.O_CLOEXEC)
  payload=bytearray(40)
  try:fcntl.ioctl(self.motor,STATE,payload,True)
  except OSError as e:
   if e.errno==errno.EAGAIN:return UNKNOWN
   raise
  return STOPPED if struct.unpack_from('<i',payload,32)[0]==13 else NOT_STOPPED
 def enable(self):
  if self.hall is None:self.hall=os.open('/dev/akm09970',os.O_RDWR|os.O_NONBLOCK)
  if self.base is None:
   base=bytearray(11);fcntl.ioctl(self.hall,HALL_DATA,base,True)
   assert base[2]==0,'Hall already active'
   self.base=bytearray(base);self.restore.write_text(json.dumps(list(base)))
  on=bytearray(self.base);on[2]=1;fcntl.ioctl(self.hall,HALL_ACTIVE,on,True)
  self.poll=select.poll();self.poll.register(self.hall,select.POLLIN|select.POLLERR|select.POLLHUP)
 def disable(self):
  try:
   if self.base is not None and self.hall is not None:
    off=bytearray(self.base);off[2]=0;fcntl.ioctl(self.hall,HALL_ACTIVE,off,True)
    self.log({'event':'hall-deactivation-request-succeeded'})
  finally:
   if self.hall is not None:os.close(self.hall);self.hall=None
   self.hall_reader=None
   if self.motor is not None:os.close(self.motor);self.motor=None
 def move(self,direction):
  assert direction in ('up','down')
  if self.motor is None:self.motor=os.open('/dev/ti-drv8846',os.O_RDWR|os.O_NONBLOCK)
  buf=bytearray(40)
  struct.pack_into('<IIIII',buf,0,1 if direction=='up' else 0,586 if direction=='up' else 589,52083,50,625000)
  fcntl.ioctl(self.motor,AUTO,buf,True)
 def wait_stopped(self):
  deadline=time.monotonic()+1.6
  while time.monotonic()<deadline:
   payload=bytearray(40)
   try:fcntl.ioctl(self.motor,STATE,payload,True)
   except OSError as e:
    if e.errno==errno.EAGAIN:time.sleep(0.05);continue
    raise
   if struct.unpack_from('<i',payload,32)[0]==13:return
   time.sleep(0.05)
  raise RuntimeError('Motor driver did not report STOP before deadline')
 def endpoint(self,which,require_stopped):
  # Legacy diagnostic only: read-ready is not a freshness proof.
  deadline=time.monotonic()+1.6;consecutive=0
  while time.monotonic()<deadline:
   ready=self.poll.poll(100)
   if not ready:continue
   if any(flags&(select.POLLERR|select.POLLHUP|select.POLLNVAL) for _,flags in ready):raise RuntimeError('Hall poll fault')
   data=bytearray(11);fcntl.ioctl(self.hall,HALL_DATA,data,True)
   raw=data[3:]
   if len(raw)!=8 or not any(raw) or raw[0] & 1 or raw[1] & 0x80 or not raw[1] & 1:
    consecutive=0;continue
   xyz=decode(raw);prefix='Bottom' if which=='bottom' else 'Top'
   check=within_endpoint(xyz,self.table[0 if which=='bottom' else 8],self.threshold[prefix+'Min'],self.threshold[prefix+'Max'])
   stopped=None
   if require_stopped:
    payload=bytearray(40)
    try:fcntl.ioctl(self.motor,STATE,payload,True)
    except OSError as e:
     if e.errno==errno.EAGAIN:consecutive=0;continue
     raise
    stopped=struct.unpack_from('<i',payload,32)[0]==13
   self.log({'event':'hall','target':which,'raw':list(data[3:]),'match':check['within_vendor_window'],'driver_stopped':stopped})
   consecutive=consecutive+1 if check['within_vendor_window'] and (not require_stopped or stopped is True) else 0
   if consecutive>=3:return
  raise RuntimeError(which+' endpoint not confirmed before deadline')

def validate_supervisor(props,pid):
 assert props.get('MainPID')==str(pid),'Not the supervised main process'
 assert props.get('Transient')=='yes','Requires transient service'
 assert '--recover' in props.get('ExecStopPost','') and '/usr/bin/timeout' in props.get('ExecStopPost',''),'Missing bounded independent recovery'
 assert props.get('RuntimeMaxUSec')=='59s','Unexpected independent runtime limit'

def check_supervision():
 unit='lmi-front-snapshot-20261206.service'
 raw=subprocess.check_output(['systemctl','show',unit,'--property=MainPID,Transient,ExecStopPost,RuntimeMaxUSec'],text=True,timeout=3)
 validate_supervisor(dict(line.split('=',1) for line in raw.splitlines() if '=' in line),os.getpid())

def guard():
 check_supervision()
 assert Path('/sys/class/power_supply/pm8150b-charger/online').read_text().strip()=='1','USB not connected'
 assert subprocess.run(['pgrep','-u','1000','-x','snapshot'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==1,'Snapshot already running or pgrep failed'
 assert hashlib.sha256(gzip.decompress(Path('/proc/config.gz').read_bytes())).hexdigest()==CONFIG,'Kernel config changed'
 assert 'kernel_sha=605696752a39ddd21c811de4f0d460fd3909c14bf40f0717e59c193e86576787' in Path('/proc/cmdline').read_text().split(),'Kernel identity changed'
 assert 'dtb_sha=ed8ba480e491c93a8959f5799525ca5a04c42e0eacae5bc42ba8ef64122b991d' in Path('/proc/cmdline').read_text().split(),'DTB identity changed'
 assert hashlib.sha256((ROOT/'mi_camera_config.xml').read_bytes()).hexdigest()=='REDACTED_LOCAL_CAMERA_CONFIGURATION','Camera configuration changed'
 for p in Path('/proc').iterdir():
  if not p.name.isdigit() or int(p.name)==os.getpid():continue
  try:
   for f in (p/'fd').iterdir():
    try:target=os.readlink(f)
    except OSError:continue
    if target in ('/dev/akm09970','/dev/ti-drv8846'):raise RuntimeError('Device already in use')
  except (FileNotFoundError,PermissionError):pass

def force_sensor_off():
 # Independent of calibration parsing and the controller constructor.
 p=ROOT/'restore.json'
 if not p.exists():return
 base=bytearray(json.loads(p.read_text()));assert len(base)==11;base[2]=0
 fd=os.open('/dev/akm09970',os.O_RDWR|os.O_NONBLOCK)
 try:fcntl.ioctl(fd,HALL_ACTIVE,base,True)
 finally:os.close(fd)
 (ROOT/'independent-sensor-off.json').write_text(json.dumps({'requested_off':True,'completed':True,'scope':'ioctl success, not electrical proof'}))

def main(args):
 if args==['--supervisor-check']:
  check_supervision();print('SUPERVISOR_CONTRACT_PASS_NO_HARDWARE');return
 if not args or args==['--plan']:
  print(json.dumps({'mode':'NO HARDWARE ACCESS','cycle':['confirm retracted','one extension','confirm stopped and top','one retraction','confirm stopped and bottom'],'limits':['No camera HAL','At most one down command including recovery','Independent service cleanup required','No motion without verified Hall freshness and STOP; real Hall contract not established','Whole-system failure cannot guarantee retraction']}));return
 if args not in (['--execute','--supervised'],['--recover']):raise SystemExit('Explicit supervised execution or recovery only')
 lock=os.open(str(ROOT/'owner.lock'),os.O_RDWR|os.O_CREAT,0o600)
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 def stop(sig,frame):raise RuntimeError('Stopped by supervisor')
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 if args==['--recover']:
  cmdline=Path('/proc/cmdline').read_text().split()
  assert 'kernel_sha=605696752a39ddd21c811de4f0d460fd3909c14bf40f0717e59c193e86576787' in cmdline,'Recovery kernel identity changed'
  assert 'dtb_sha=ed8ba480e491c93a8959f5799525ca5a04c42e0eacae5bc42ba8ef64122b991d' in cmdline,'Recovery DTB identity changed'
  state=ROOT/'state.json'
  if not state.exists():return
  s=json.loads(state.read_text());b=None
  try:
   b=Real();recovery(b,s)
  finally:
   try:
    if b is not None:b.disable()
   finally:force_sensor_off()
  if s.get('needs_retract'):raise SystemExit('Retraction unconfirmed: visual check required; no automatic retry')
  return
 guard()
 previous=ROOT/'state.json'
 if previous.exists():check_previous_state(json.loads(previous.read_text()))
 b=Real();s=initial_state();b.persist(s)
 try:cycle(b,s)
 except BaseException as e:
  s['error']=type(e).__name__+': '+str(e);b.persist(s)
  # The independent ExecStopPost performs any outstanding single retraction.
  raise
 finally:b.disable()

if __name__=='__main__':main(sys.argv[1:])
