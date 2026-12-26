from pathlib import Path
import fcntl, os, time
class Nonce:
    def __init__(self,path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
    def next(self):
        with self.path.open('a+') as f:
            fcntl.flock(f,fcntl.LOCK_EX); f.seek(0)
            try: old=int((f.read() or '0').strip())
            except ValueError: old=0
            n=max(old+1,int(time.time()*1000)*1000)
            f.seek(0); f.truncate(); f.write(str(n)); f.flush(); os.fsync(f.fileno())
            fcntl.flock(f,fcntl.LOCK_UN); return n
