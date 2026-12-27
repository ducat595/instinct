#!/usr/bin/env python3
"""Download exact public upstream blobs, never device data. Verify Git object SHA-1."""
import hashlib, pathlib, urllib.request, urllib.error, time
COMMIT='2739d44349abfc0db0647628b46128b7d550dcec'
FILES={
 'payload/src/face.rs':'0c594cc92e812e86957ea5d1fb1dd225d51bc15d',
 'faces/facekit.py':'d1d0ac8a96fa130eb049440d87c22985d763fddf',
 'LICENSE':'e9b64827a81d51c41a2f34d753a9ac6835c55b5e',
 'faces/examples/HELLO.FACE':'f1a5d72a5f3f92c9701eafc55aeb95e6dcebe970',
 'faces/examples/BLADE.FACE':'f1008dcad652fcf3ea34f5f645e0ed721d862dd6',
 'faces/examples/HUD.FACE':'4d54a601d21147a8f4e141a4d237a927c0ad6707',
 'faces/examples/NETRUN.FACE':'71541dc41ccd03fa89baf9ed42dc70adb2981d68',
 'faces/examples/ORBIT.FACE':'89fcdc958c6c04b589731a4e2cc6b725bd7e8cea',
 'faces/examples/POWER.FACE':'20c87fd59b228ae41422682cd37ab4047a3f0b31',
 'faces/examples/SYNC.FACE':'9eeccc252b2b84174400150daec21ac357610c10',
}
def verify(data,sha):
 return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==sha

def main():
 root=pathlib.Path(__file__).resolve().parent/'upstream';root.mkdir(exist_ok=True)
 for name,sha in FILES.items():
  p=root/pathlib.Path(name).name
  if p.exists(): data=p.read_bytes()
  else:
   req=urllib.request.Request(f'https://raw.githubusercontent.com/mil-orb/OpenInstinct/{COMMIT}/{name}',headers={'User-Agent':'Instinct-APAC-offline-test'})
   for attempt in range(4):
    try:
     with urllib.request.urlopen(req,timeout=15) as r: data=r.read(1024*1024+1)
     break
    except (urllib.error.URLError,TimeoutError) as exc:
     if isinstance(exc,urllib.error.HTTPError) and exc.code not in (408,429,500,502,503,504):raise
     if attempt==3:raise
     print(f'Transient download failure for {name}: {exc}; retry {attempt+1}/3',flush=True)
     time.sleep(2**(attempt+1))
  if len(data)>1024*1024 or not verify(data,sha): raise ValueError(f'upstream hash mismatch: {name}')
  p.write_bytes(data);print(f'PASS upstream blob {p.name}')
if __name__=='__main__': main()
