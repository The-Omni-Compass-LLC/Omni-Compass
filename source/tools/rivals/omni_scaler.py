#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Omni column in Autothrottle's own test: the engine's compass law (omnicompass/compass_law.py, unchanged) on the
same lever every other column moves, each service's processor limit, at the two levels where Autothrottle acts.

  each service, every second (in their worker daemon, beside their Captain and their Kubernetes copies)
      reading   how full the service runs its own limit: processor use / limit (0 idle, 1 at the limit); a service
                throttled in 20% or more of its periods in the last second reads as at the wall
      law       CompassLaw on the band 0..1 with the center the app level sets (0.5 to start), the engine's cushions
                (walls at 0.05 and 0.95), critical damping for a one-second response, fail up past the wall
      lever     the limit moves by exp(gain x force): up at ln 2 a second at full force (doubling), down at ln 2 / 10
                (halving in ten seconds at full force); between 0.01 and the column's starting limit

  the whole app, every minute (in the test's own tower slot, where their brain sits; OmniTower below)
      reading   the 99th percentile response time of the last minute, against the application's line (their SLO)
      law       CompassLaw on the band 0 .. SLO / 0.95, so the wall sits on the line and the center in the middle
      lever     every service's center: a push toward the line lowers it (each service keeps more room), calm raises
                it (each service gives room back); between 0.2 and 0.9, one step of 0.1 x force a minute

The verdict's trials (A, B, A) are not used in this column: the test feeds its tower once a minute, so a trial of
several minutes a phase cannot fit a one-hour run. What runs is the engine's law, unchanged, at both levels.
"""
import math
import os
import sys

# --- begin omni scaler ---
import math  # the inserted block carries its own import: their daemon does not load math


class OmniScaler:
    """Omni-Compass on one service's processor limit: the engine's compass law, unchanged (omnicompass/compass_law.py).
    Written into their worker daemon by tools/rivals/autothrottle_port.py --omni."""

    THROTTLE_WALL = 0.2
    UP = math.log(2.0)
    DOWN = math.log(2.0) / 10.0

    def __init__(self, center, initial_limit=1):
        import os as _os
        import sys as _sys
        _sys.path.insert(0, _os.environ.get('OMNI_SOURCE', '.'))
        from omnicompass.compass_law import Band, CompassLaw
        self.Band, self.CompassLaw = Band, CompassLaw
        self.period = 1.0
        self.top = float(initial_limit)
        self.limit = float(initial_limit)
        self.center = float(center) if center else 0.5
        self.law = CompassLaw(Band(0.0, 1.0, center=self.center), dt=self.period, tau=self.period)
        self.last_t = None
        self.last_stats = None

    def __call__(self, t, stats):
        if self.last_t is None:
            self.last_t, self.last_stats = t, stats
            return self.limit
        if t < self.last_t + self.period - 0.0001:
            return self.limit
        dt = t - self.last_t
        usage = (stats['cpu_usage'] - self.last_stats['cpu_usage']) / dt
        periods = stats['cpu_stat.nr_periods'] - self.last_stats['cpu_stat.nr_periods']
        throttled = stats['cpu_stat.nr_throttled'] - self.last_stats['cpu_stat.nr_throttled']
        self.last_t, self.last_stats = t, stats
        reading = usage / self.limit if self.limit > 0 else 1.0
        if periods > 0 and throttled / periods >= self.THROTTLE_WALL:
            reading = max(reading, 1.0)
        f = self.law.force(min(reading, 2.0))
        gain = self.UP if f > 0 else self.DOWN
        self.limit = min(self.top, max(0.01, self.limit * math.exp(gain * f * dt)))
        stats['omni.reading'] = reading
        stats['omni.force'] = f
        stats['omni.center'] = self.center
        return self.limit

    def update(self, center):
        self.center = float(center)
        self.law.band.center = self.center
# --- end omni scaler ---


class OmniTower:
    """Omni-Compass over the whole application, once a minute, in the test's tower slot: the engine's compass law on the
    99th percentile response time against the line; it moves every service's center."""

    def __init__(self, slo, source, centers=(0.2, 0.9), step=0.1, start=0.5):
        sys.path.insert(0, source)
        from omnicompass.compass_law import Band, CompassLaw
        self.law = CompassLaw(Band(0.0, slo / 0.95, center=0.5), dt=60.0, tau=60.0)
        self.lo, self.hi = centers
        self.step = step
        self.center = start
        self.log = []

    def __call__(self, t, stats, scalers):
        tower = stats.get('_tower', {})
        p99 = tower.get('p99_latency')
        if p99 is None or not p99 > 0:
            return {}
        f = self.law.force(p99)
        self.center = min(self.hi, max(self.lo, self.center - self.step * f))
        self.log.append({'t': t, 'p99_s': p99, 'force': f, 'center': self.center, 'allocation': tower.get('allocation')})
        tower['omni_center'] = self.center
        tower['omni_force'] = f
        return {k: (self.center,) for k, v in scalers.items() if v['type'] == 'omni'}


if __name__ == "__main__":
    print(__doc__)
