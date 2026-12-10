#!/usr/bin/env python3
"""Extract uploaded raw data.zip nested year files to sales/ and stores/ for original audit.
Usage: python src/prepare_raw.py '/path/raw data.zip' './raw_split'
"""
import sys,zipfile,pathlib
if len(sys.argv)!=3: raise SystemExit('Usage: python src/prepare_raw.py RAW_ZIP OUT_DIR')
src=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);n={'sales':0,'stores':0}
with zipfile.ZipFile(src) as z:
 for name in z.namelist():
  if not name.lower().endswith('.zip'): continue
  # ZIP entry names supplied by the user are escaped Unicode like #Uc11c or literal Korean.
  kind='sales' if ('#Ucd94' in name or '추정매출' in name) else ('stores' if '#Uc810' in name or '점포' in name else None)
  if kind is None: raise ValueError(f'Unrecognized source type: {name}')
  target=out/kind/f'{kind}_{n[kind]+1:02d}.zip';target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(z.read(name));n[kind]+=1
if n!={'sales':5,'stores':5}:raise ValueError(f'Expected 5 sales and 5 stores, got {n}')
print('Extracted:',n,'to',out)
