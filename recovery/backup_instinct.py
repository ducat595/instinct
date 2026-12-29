#!/usr/bin/env python3
"""Read-only APAC backup. Requires Python 3; no third-party packages."""
import argparse, ctypes, hashlib, json, os, shutil, sys, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

PART = '006-B3273-00'
STOCK_SHA = '68d1dd338f7f1c07f993d56d0a9381382f055a0c532b3e5ee8df7776782e7def'

def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()

def model(root):
    x = ET.parse(root/'GARMIN'/'GarminDevice.xml').getroot()
    for e in x.iter():
        if e.tag.split('}')[-1] == 'Model':
            for c in e:
                if c.tag.split('}')[-1] == 'PartNumber': return c.text
    return None

def detect():
    if os.name != 'nt': raise ValueError('Specify --drive on non-Windows systems')
    mask = ctypes.windll.kernel32.GetLogicalDrives()
    found=[]
    for i in range(26):
        if not mask & (1<<i): continue
        p=Path(chr(65+i)+':\\')
        if ctypes.windll.kernel32.GetDriveTypeW(str(p)) not in (2,3): continue
        try:
            if model(p)==PART: found.append(p)
        except (OSError,ET.ParseError): pass
    if len(found)!=1: raise ValueError('Expected exactly one APAC drive; specify --drive')
    return found[0]

def inventory(root):
    result={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or getattr(p,'is_junction',lambda:False)(): raise ValueError('Link in source tree')
        if p.is_file(): result[p.relative_to(root).as_posix()]={'bytes':p.stat().st_size,'sha256':digest(p)}
    return result

def backup(root, stock, dest):
    root=root.resolve(); stock=stock.resolve(); dest=dest.resolve()
    if model(root)!=PART: raise ValueError('Not target APAC model')
    if digest(stock)!=STOCK_SHA: raise ValueError('Stock firmware SHA256 mismatch')
    if dest==root or root in dest.parents or (os.name=='nt' and dest.drive.lower()==root.drive.lower()):
        raise ValueError('Destination must be on PC, not watch')
    if stock==root or root in stock.parents: raise ValueError('Stock must be kept on PC')
    dest.mkdir(parents=True,exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='Instinct-APAC-',dir=dest))
    try:
        src=root/'GARMIN'; before=inventory(src)
        if 'GarminDevice.xml' not in before: raise ValueError('Missing device XML')
        shutil.copytree(src,out/'GARMIN',copy_function=shutil.copy2)
        after=inventory(src); copied=inventory(out/'GARMIN')
        if before!=after or before!=copied: raise ValueError('Source changed or copy verification failed')
        shutil.copyfile(stock,out/'Instinct_APAC_1901.gcd')
        if digest(out/'Instinct_APAC_1901.gcd')!=STOCK_SHA: raise ValueError('Stock copy mismatch')
        (out/'manifest.json').write_text(json.dumps({'part':PART,'stock_sha256':STOCK_SHA,'files':copied},indent=2),encoding='utf-8')
        (out/'BACKUP_VERIFIED.txt').write_text('USB-visible files and stock GCD verified. Not a raw flash backup or proven recovery.\n',encoding='utf-8')
        print(f'PASS: {len(copied)} files, {sum(x["bytes"] for x in copied.values())} bytes; stock SHA-256 verified')
        print('Backup:',out)
        print('No watch files written. Keep this folder private. Not a bootloader recovery image.')
        return out
    except Exception:
        print('INCOMPLETE backup, do not treat as verified:',out,file=sys.stderr)
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--drive',type=Path)
    p.add_argument('--stock',type=Path,default=Path.home()/'Downloads'/'Instinct-APAC'/'Instinct_APAC_1901.gcd')
    p.add_argument('--dest',type=Path,default=Path.home()/'Downloads'/'Instinct-APAC'/'Backups')
    a=p.parse_args(); backup(a.drive or detect(),a.stock,a.dest)
if __name__=='__main__': main()
