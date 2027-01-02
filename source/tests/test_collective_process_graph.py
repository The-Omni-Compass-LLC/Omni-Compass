# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Actual inter-process graph transport test, no performance measurement."""
import multiprocessing as mp,sqlite3,tempfile,unittest,json
from pathlib import Path
from omni_v28.group_transport import AtomicSettings
from omni_v28.collective_organism import *
def node_worker(index,total,inbox,outbox,results,db):
    """Independent worker reads reference authority and handles actual frames."""
    with sqlite3.connect(db) as con:
        while True:
            data=inbox.recv()
            if data is None:
                if outbox is not None:outbox.send(None)
                return
            replay,tokens=data
            rev,values=con.execute("SELECT rev,vals FROM state WHERE id=1").fetchone()
            v=json.loads(values)
            processed=[(i,h+index+1) for i,h in tokens]
            if outbox is not None:outbox.send((replay,processed))
            results.put((index,replay,rev,digest(v),len(tokens),len(processed),processed if index==total-1 else None))
class ProcessGraph(unittest.TestCase):
    def test_actual_twelve_process_four_tier_graph(self):
        c=mp.get_context("spawn");count=12
        with tempfile.TemporaryDirectory() as tmp:
            db=str(Path(tmp)/"authority.db")
            native={"o0/control":1,"o1/control":1,"o2/control":1}
            authority=AtomicSettings(db,native)
            nodes=tuple(Node(f"n{i}",f"o{i//4}",f"tier{i%4}",digest(["fixture-state",i]),f"cost{i}") for i in range(count))
            edges=tuple(Edge(f"e{i}",nodes[i].id,nodes[i+1].id) for i in range(count-1))
            knobs=tuple(Knob(Control(k,1,2,1,"setting","reference"),nodes[4*i].id,k) for i,k in enumerate(native))
            ads=[Advertisement(n,tuple(Port(e.id,"out" if e.source==n.id else "in","pipe","token") for e in edges if n.id in (e.source,e.destination)),tuple(k for k in knobs if k.node==n.id),()) for n in nodes]
            top=assemble_inventory(reversed(ads),[n.id for n in nodes],digest("fixed entitlement"))
            pipes=[c.Pipe(duplex=False) for _ in range(count)]
            results=c.Queue();workers=[]
            try:
                for i in range(count):
                    p=c.Process(target=node_worker,args=(i,count,pipes[i][0],pipes[i+1][1] if i+1<count else None,results,db));p.start();workers.append(p)
                for changes in ({}, {k:2 for k in native}, {}):
                    snap=authority.snapshot();token=None
                    if changes:token,rev=authority.begin(snap,native|changes,ttl=15)
                    else:rev=snap["rev"]
                    try:
                        replay=digest(["epoch",rev]);tokens=[(i,0) for i in range(32)]
                        pipes[0][1].send((replay,tokens))
                        rows={row[0]:row for row in (results.get(timeout=15) for _ in range(count))}
                        self.assertEqual(set(rows),set(range(count)))
                        self.assertEqual(rows[count-1][-1],[(i,sum(range(1,count+1))) for i in range(32)])
                        self.assertTrue(all(r[1:4]==(replay,rev,digest(native|changes)) for r in rows.values()))
                        # Independently observed transfer send and receive counts
                        # are converted into the exact edge accounting contract.
                        flow={e.id:(rows[i][5],rows[i+1][4]) for i,e in enumerate(edges)}
                        counts={n.id:FlowCount(rows[i][4] if i==0 else 0,rows[i][5] if i==count-1 else 0,0,0,0) for i,n in enumerate(nodes)}
                        validate_flow(top,flow,counts)
                        if token:authority.confirm(token,rev)
                    finally:
                        if token:authority.restore(token)
                self.assertEqual(authority.snapshot()["values"],native)
                pipes[0][1].send(None)
                for p in workers:p.join(15);self.assertEqual(p.exitcode,0)
            finally:
                for p in workers:
                    if p.is_alive():p.terminate();p.join(5)
                for a,b in pipes:a.close();b.close()
                results.close();results.join_thread();authority.close()
if __name__=="__main__":unittest.main()
