# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import tempfile,unittest
from pathlib import Path
from omni_v28.group_transport import AtomicSettings,Refused
from omni_v28.group_realization import digest
class History(unittest.TestCase):
    def test_durable_accepted_identity_reuse_refused(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"state.db";s=AtomicSettings(db,{"a":1})
            scope=digest("scope");item=digest("item");other=digest("queued")
            try:
                t,r=s.begin(s.snapshot(),{"a":2},ttl=10)
                c=digest("challenge");s.arm_feedback(t,r,c)
                r=s.renew(t,r,ttl=10,challenge=c,evidence=digest("proof"),work_epoch={"scope":scope,"admitted":[item,other],"queued_before":[],"terminal":[item],"queued_after":[other]})
                s.restore(t)
            finally:s.close()
            s=AtomicSettings(db)
            try:
                with self.assertRaises(Refused):s.check_work_history(scope,[item],[])
                with self.assertRaises(Refused):s.check_work_history(scope,[],[item])
                s.check_work_history(scope,[],[other])
                t,r=s.begin(s.snapshot(),{"a":2},ttl=10)
                c=digest("challenge2");s.arm_feedback(t,r,c)
                with self.assertRaises(Refused):s.renew(t,r,ttl=10,challenge=c,evidence=digest("proof2"),work_epoch={"scope":scope,"admitted":[item],"queued_before":[],"terminal":[item],"queued_after":[]})
                s.restore(t)
            finally:s.close()
if __name__=="__main__":unittest.main()
