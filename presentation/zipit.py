# -*- coding: utf-8 -*-
"""Packs the deliverables into presentation/download/ for direct download."""
import os
import shutil
import zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(BASE, "download")
os.makedirs(DL, exist_ok=True)

for f in ("estetizaciya-prezentaciya.pdf", "estetizaciya-prezentaciya.pptx"):
    shutil.copy(os.path.join(BASE, "out", f), os.path.join(DL, f))

with zipfile.ZipFile(os.path.join(DL, "slajdy-png-1920x1080.zip"), "w",
                     zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(os.listdir(os.path.join(BASE, "slides"))):
        z.write(os.path.join(BASE, "slides", f), f)

for f in sorted(os.listdir(DL)):
    print(f, f"{os.path.getsize(os.path.join(DL, f))/1e6:.1f} MB")
