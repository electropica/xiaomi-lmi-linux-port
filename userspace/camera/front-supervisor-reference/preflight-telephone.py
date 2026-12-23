#!/usr/bin/env python3
"""Read and validate the front-camera test prerequisites; no motor command."""
import essai_supervise as session
import real_front_cycle as base

session.verify_artifacts()
backend = base.Backend()
backend.guard_timeout = '210s'
try:
    ready = backend.contracts_ready()
    print('PREFLIGHT_CONTRACTS', ready, flush=True)
    if not ready:
        raise SystemExit('Prerequisites not met')
    position = backend.position()
    print('PREFLIGHT_ESTIMATED_POSITION', position, flush=True)
    if position != 'bottom':
        raise SystemExit('Bottom position not established')
finally:
    backend.safe_off()
print('PREFLIGHT_PASS_NO_MOTOR_MOVEMENT', flush=True)
