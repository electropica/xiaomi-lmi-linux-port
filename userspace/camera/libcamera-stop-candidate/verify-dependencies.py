#!/usr/bin/env python3
"""Compare les dépendances ; contrôle les options JPEG/SDL de cam."""
import subprocess
import sys
import tempfile
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit('Usage: verify-dependencies.py dossier-paquets reference.txt')
base, reference_file = map(Path, sys.argv[1:])
version = '0.4.0-7+lmi4stop1~exp1_arm64.deb'
names = ('libcamera0.4', 'libcamera-ipa', 'gstreamer1.0-libcamera',
         'libcamera-v4l2', 'libcamera-tools', 'python3-libcamera')
reference = {}
for line in reference_file.read_text().splitlines():
    name, deps = line.split(': ', 1)
    reference[name] = set(deps.split(', '))
if set(reference) != set(names):
    raise SystemExit('Référence de dépendances incomplète')
extra_tools = {'libjpeg62-turbo (>= 1.3.1)': 'libjpeg.so.62',
               'libsdl2-2.0-0 (>= 2.0.16)': 'libSDL2-2.0.so.0'}
found_extra = set()
for name in names:
    package = base / f'{name}_{version}'
    output = subprocess.check_output(['dpkg-deb', '-f', str(package), 'Depends'], text=True).strip()
    current = set(output.split(', '))
    missing = reference[name] - current
    extra = current - reference[name]
    allowed = set(extra_tools) if name == 'libcamera-tools' else set()
    if missing or not extra <= allowed:
        raise SystemExit(f'Dépendances différentes pour {name}: absentes={sorted(missing)}, nouvelles={sorted(extra)}')
    if name == 'libcamera-tools':
        found_extra = extra
    print('DEPENDENCIES_OK', name, flush=True)
with tempfile.TemporaryDirectory(prefix='lmi-cam-deps-') as tmp:
    subprocess.run(['dpkg-deb', '-x', str(base / f'libcamera-tools_{version}'), tmp], check=True)
    binary = Path(tmp)/'usr/bin/cam'
    dyn = subprocess.check_output(['readelf', '-d', str(binary)], text=True)
    for package, library in extra_tools.items():
        linked = f'[{library}]' in dyn
        if linked != (package in found_extra):
            raise SystemExit(f'Dépendance facultative incohérente : {package} / {library}')
        if linked:
            print('CAM_OPTIONAL_LIBRARY_CONFIRMED', library)
print('PACKAGE_DEPENDENCIES_REVIEWED')
