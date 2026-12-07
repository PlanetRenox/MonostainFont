# Zips the desktop fonts and the license for a release: out/Monostain.zip, timestamps pinned so the zip is reproducible too
import os, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(f'fonts/{d}/{f}' for d in ('otf', 'ttf') for f in os.listdir(f'{ROOT}/fonts/{d}')) + ['OFL.txt']
os.makedirs(f'{ROOT}/out', exist_ok=True)
with zipfile.ZipFile(f'{ROOT}/out/Monostain.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files:
        i = zipfile.ZipInfo(f'Monostain/{os.path.basename(f)}', (2026, 12, 7, 0, 0, 0))
        i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
        z.writestr(i, open(f'{ROOT}/{f}', 'rb').read())
