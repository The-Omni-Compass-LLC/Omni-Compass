# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import tempfile,unittest,time,subprocess,sys,os
from pathlib import Path
from omni_v28.group_transport import AtomicSettings,Refused
from omni_v28.reference_watchdog import ReferenceWatchdog
class WatchdogTests(unittest.TestCase):
    def test_parent_eof_stops_and_restores(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"authority.db";s=AtomicSettings(db,{"a":1,"b":1})
            try:
                w=ReferenceWatchdog(db)
                self.assertTrue(w.alive())
                s.begin(s.snapshot(),{"a":2,"b":2},ttl=30)
                w.close()
                # Inspect raw row, not snapshot (which could itself recover).
                self.assertEqual(s.row()[1],{"a":1,"b":1});self.assertTrue(s.row()[2]);self.assertIsNone(s.row()[3])
            finally:s.close()
    def test_expiry_without_supervisor_poll(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"authority.db";s=AtomicSettings(db,{"a":1})
            try:
                with ReferenceWatchdog(db,interval=.02) as w:
                    s.begin(s.snapshot(),{"a":2},ttl=.08)
                    end=time.monotonic()+2
                    while s.row()[3] is not None and time.monotonic()<end:time.sleep(.02)
                    self.assertEqual(s.row()[1],{"a":1});self.assertIsNone(s.row()[3]);self.assertTrue(w.alive())
            finally:s.close()
if __name__=="__main__":unittest.main()
