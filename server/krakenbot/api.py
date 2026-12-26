import base64,hashlib,hmac,time,urllib.parse,requests
from .nonce import Nonce
class KrakenError(RuntimeError): pass

# Kraken public REST: stay at or under 1 call/sec per IP to remain within
# documented market-data limits (OHLC/Trades are also limited per pair).
# 1.1s leaves a small margin so a concurrent evolve refresh is less likely
# to collide into a 429. Private/trading call paths are unchanged.
PUBLIC_MIN_INTERVAL = 1.1
PUBLIC_MAX_RETRIES = 4

def _is_rate_limited(status=None, message=""):
    if status in (429, 529):
        return True
    msg = (message or "").lower()
    return "rate limit" in msg or "throttled" in msg or "eapi:rate" in msg

class Kraken:
  def __init__(self,cfg):
    self.c=cfg; self.s=requests.Session(); self.n=Nonce(cfg.nonce_path)
    self.min_interval=float(PUBLIC_MIN_INTERVAL)
    self._last_public=0.0
  def _pace_public(self):
    wait=self.min_interval-(time.time()-self._last_public)
    if wait>0:
      time.sleep(wait)
    self._last_public=time.time()
  def public(self,m,d=None):
    last=None
    for attempt in range(PUBLIC_MAX_RETRIES+1):
      self._pace_public()
      try:
        r=self.s.get(self.c.base_url+'/0/public/'+m,params=d or {},timeout=20)
      except requests.RequestException as e:
        last=e
        time.sleep(min(2**attempt,16))
        continue
      body=""
      try:
        j=r.json()
      except ValueError:
        j=None
        body=(r.text or "")[:200]
      errs=(j or {}).get("error") or []
      msg="; ".join(errs) if errs else body
      if _is_rate_limited(r.status_code, msg):
        last=KrakenError(msg or ("HTTP %s" % r.status_code))
        time.sleep(min(2**attempt,16))
        continue
      if j is None:
        r.raise_for_status()
        raise KrakenError("non-json public response")
      if errs:
        raise KrakenError(msg)
      return j["result"]
    raise last if isinstance(last, KrakenError) else KrakenError(str(last) or "public request failed")
  def private(self,m,d=None):
    d=dict(d or {}); d['nonce']=str(self.n.next()); post=urllib.parse.urlencode(d)
    path='/0/private/'+m
    msg=path.encode()+hashlib.sha256((d['nonce']+post).encode()).digest()
    sig=base64.b64encode(hmac.new(base64.b64decode(self.c.secret),msg,hashlib.sha512).digest()).decode()
    r=self.s.post(self.c.base_url+path,data=d,headers={'API-Key':self.c.key,'API-Sign':sig},timeout=25); j=r.json()
    if j.get('error'): raise KrakenError('; '.join(j['error']))
    return j['result']
