import time,json,hashlib
import dragonfly_vendor_bench_v28 as V
import resp_sandbox_v28 as X
X.HARNESS={'bind':'127.0.0.1','proactor_threads':'2','maxmemory':'768mb','force_epoll':'true','dbfilename':''}
procs=[]; conns=[]
try:
 p,log=X.start(19481);procs.append((p,log))
 c=X.Conn(19481);conns.append(c)
 for i in range(64):c.cmd('SET',f'qualification:{i}',f'original-value-{i}')
 p2,log2=X.start(19482,{'replicaof':'127.0.0.1:19481'});procs.append((p2,log2))
 r=X.Conn(19482);conns.append(r)
 deadline=time.monotonic()+20
 while r.cmd('DBSIZE')!=64:
  if time.monotonic()>deadline:raise RuntimeError('replica did not synchronize')
  time.sleep(.1)
 obj=object.__new__(V.Server);obj.c=c
 n=obj._pause_until_caught_up(19482)
 c.cmd('CLIENT','UNPAUSE')
 assert n==64 and obj.last_integrity['sampled_keys']>0
 exact=all(c.cmd('GET',f'qualification:{i}')==r.cmd('GET',f'qualification:{i}') for i in range(64))
 assert exact
 receipt={'scope':'local real Dragonfly protocol smoke; no throughput or production claims','key_count':n,'all_64_inserted_string_values_equal':exact,'sample':obj.last_integrity,'binary_sha256':hashlib.sha256(open(X.BIN,'rb').read()).hexdigest()}
 print(json.dumps(receipt,indent=2))
 open('receipt.json','w').write(json.dumps(receipt,indent=2)+'\n')
finally:
 for q in conns:
  try:q.close()
  except:pass
 for p,l in reversed(procs):
  if p.poll() is None:p.terminate()
  try:p.wait(timeout=5)
  except:p.kill();p.wait()
  l.close()
