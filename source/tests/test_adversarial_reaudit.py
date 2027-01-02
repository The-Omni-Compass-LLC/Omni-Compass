# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import tempfile,unittest,copy
from pathlib import Path
from dataclasses import replace
from omni_v28.collective_organism import *
from omni_v28.group_transport import AtomicSettings
from omni_v28.online_supervisor import OnlineSupervisor,online_authority
from omni_v28.observation_auth import attest
from omni_v28.work_identity import validate_work,match_work,WorkIdentity,WorkProof
from test_whole_hardening import ContinuousFixture
from test_collective_organism import WholePlant
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

class Audit(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.f=WholePlant(Path(self.tmp.name)/"settings.db")
        self.f.ref_key=Ed25519PrivateKey.generate();self.f.control_key=Ed25519PrivateKey.generate()
        self.clock=[20.]
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def online(self):
        f=self.f;r,_,_=f.setup_supervisor()
        r["online_authority"]=online_authority(f.ref_key.public_key(),f.control_key.public_key(),5)
        e=seal(r,f.key,engine=f.engine,issued=0,expires=100)
        o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:self.clock[0],watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        return r,e,o,ContinuousFixture(f)
    def test_renew_requires_armed_one_time_evidence(self):
        s=self.f.store;n=self.f.native;token,rev=s.begin(s.snapshot(),n|{"o0/control":2},ttl=5)
        c=digest("challenge");e=digest("evidence")
        with self.assertRaises(Refused):s.renew(token,rev,ttl=5)
        with self.assertRaises(Refused):s.renew(token,rev,ttl=5,challenge=c,evidence=e)
        s.arm_feedback(token,rev,c)
        with self.assertRaises(Refused):s.arm_feedback(token,rev,digest("other"))
        with self.assertRaises(Refused):s.renew(token,rev,ttl=5,challenge=digest("other"),evidence=e)
        r2=s.renew(token,rev,ttl=5,challenge=c,evidence=e)
        s.arm_feedback(token,r2,digest("next"))
        with self.assertRaises(Refused):s.renew(token,r2,ttl=5,challenge=digest("next"),evidence=e)
        s.restore(token);self.assertEqual(s.snapshot()["values"],n)
    def test_monotonic_rollback_revokes(self):
        clock=[10.];s=AtomicSettings(Path(self.tmp.name)/"clock.db",{"a":1},clock=lambda:clock[0])
        try:
            s.begin(s.snapshot(),{"a":2},ttl=10);clock[0]=11;s.snapshot();clock[0]=10.5
            self.assertFalse(s.snapshot()["leased"]);self.assertEqual(s.snapshot()["values"],{"a":1})
        finally:s.close()
    def test_matching_counts_cannot_substitute_identities(self):
        f=self.f;plant=ContinuousFixture(f);i,a=plant.frame(digest("test"),f.native,False)
        validate_work(f.top,a,a.work_proof)
        b=copy.deepcopy(a);k=f.nodes[-1].id;v=b.work_proof.nodes[k]
        b.work_proof.nodes[k]=replace(v,succeeded=("replacement",*v.succeeded[1:]))
        with self.assertRaises(Refused):validate_work(f.top,b,b.work_proof)
    def test_full_valid_but_different_work_rejected(self):
        f=self.f;plant=ContinuousFixture(f);_,a=plant.frame(digest("test"),f.native,False);_,b=plant.frame(digest("other"),f.native,False)
        validate_work(f.top,a,a.work_proof);validate_work(f.top,b,b.work_proof)
        with self.assertRaises(Refused):match_work(a.work_proof,b.work_proof)
    def test_signed_wrong_challenge_refused(self):
        f=self.f;r,e,o,p=self.online()
        try:
            with self.assertRaises(Refused):o.step(e,digest("epoch"),p.reference,lambda rep,settings,challenge:attest(f.control_key,"controlled",20,*p.frame(rep,settings,True),challenge=digest("wrong")))
            self.assertFalse(f.store.snapshot()["leased"])
        finally:o.close()
    def test_signed_plan_swapped_during_callback_refused(self):
        f=self.f;r,e,o,p=self.online()
        def swap(rep,settings,challenge):
            signed=p.reference(rep,settings,challenge)
            replacement=seal(r,f.key,engine=f.engine,issued=0,expires=99)
            e.clear();e.update(replacement)
            return signed
        try:
            with self.assertRaises(Refused):o.step(e,digest("epoch"),swap,p.observe)
            self.assertFalse(f.store.snapshot()["leased"])
        finally:o.close()
    def test_reference_expires_before_renewal(self):
        f=self.f;r,e,o,p=self.online()
        def late(rep,settings,challenge):
            self.clock[0]=26.
            return attest(f.control_key,"controlled",26,*p.frame(rep,settings,True),challenge=challenge)
        try:
            with self.assertRaises(Refused):o.step(e,digest("epoch"),p.reference,late)
            self.assertFalse(f.store.snapshot()["leased"])
        finally:o.close()
    def test_wall_clock_regression_restores(self):
        f=self.f;r,e,o,p=self.online()
        def rollback(rep,settings,challenge):
            self.clock[0]=19.
            return attest(f.control_key,"controlled",19,*p.frame(rep,settings,True),challenge=challenge)
        try:
            with self.assertRaises(Refused):o.step(e,digest("epoch"),p.reference,rollback)
            self.assertFalse(f.store.snapshot()["leased"])
        finally:o.close()
    def test_restore_failure_retains_ownership_for_retry(self):
        f=self.f;r,e,o,p=self.online()
        try:
            self.assertEqual(o.step(e,digest("epoch"),p.reference,p.observe)["status"],"verified_continuous_epoch")
            restore=f.store.restore
            def broken(token):raise Refused("transient restore error")
            f.store.restore=broken
            try:
                with self.assertRaises(Refused):o.close()
                self.assertIsNotNone(o.active)
            finally:f.store.restore=restore
            o.close();self.assertFalse(f.store.snapshot()["leased"])
        finally:o.close()
if __name__=="__main__":unittest.main()
