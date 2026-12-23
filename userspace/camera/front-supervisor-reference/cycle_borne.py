"""State machine for one supervised experiment; injected backend only.

No device calls here. The real backend must establish sensor freshness,
driver quiescence and client cgroup emptiness before opting in.
"""


def run_cycle(b):
    state = {'phase': 'initial', 'up_attempted': False, 'down_attempted': False,
             'needs_retract': False, 'capture_ok': None, 'client_empty': None}
    b.persist(state)
    try:
        if not b.contracts_ready():
            raise RuntimeError('real backend contracts not established')
        if b.position() != 'bottom':
            raise RuntimeError('initial bottom not established')
        state.update(phase='up-intent', up_attempted=True, needs_retract=True)
        b.persist(state)
        # Position evidence is repeated after the durable intent write.
        if b.position() != 'bottom':
            raise RuntimeError('bottom changed before extension')
        b.move('up')
        if b.position() != 'top':
            raise RuntimeError('top not established after extension')
        state['phase'] = 'capture'
        b.persist(state)
        try:
            ok, empty = b.capture()
        except Exception:
            # Exception is not evidence that all clients stopped.
            ok, empty = False, None
        state.update(capture_ok=ok if type(ok) is bool else None,
                     client_empty=empty if type(empty) is bool else None)
        b.persist(state)
        if state['client_empty'] is not True:
            raise RuntimeError('capture client still active or unknown')
        if b.position() != 'top':
            raise RuntimeError('top not established before retraction')
        state.update(phase='down-intent', down_attempted=True)
        b.persist(state)
        if b.position() != 'top':
            raise RuntimeError('top changed before retraction')
        b.move('down')
        if b.position() != 'bottom':
            raise RuntimeError('bottom not established after retraction')
        state.update(phase='complete', needs_retract=False)
        b.persist(state)
        return state
    except Exception as exc:
        state.update(phase='blocked', error=str(exc))
        b.persist(state)
        raise
    finally:
        # This is a safe-off request only, never an automatic retry.
        b.safe_off()
