#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The six equations against a measured body (a diagnostic; it decides nothing). Written by the outside audit on branch
audit/v28-realization-correction-20270102 (omni_v28/realization.py there, realization_step), taken into the nineteenth
stamp as it stands, outside the engine's seal because no decision reads it.

Given two readings of the six states (E, U, I_U, S, B, B_dot) from one named map of a real body's meters, it advances
the original core (omnicompass/core.py, unchanged) from the first reading across the time between them with the input
held, and returns the normalised gap between what the equations predict and what was read. A small gap over many
held-out readings is evidence that the map makes the equations describe that body; it never certifies the map, and no
map from a real body's meters to the six states exists yet.
"""
from __future__ import annotations

import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omnicompass.core import Params, State, U_AUTHORITY, control_command, rk4_step  # noqa: E402,F401

STATE_NAMES = ("E", "U", "I_U", "S", "B", "B_dot")


def number(x, *, minimum=None, positive=False):
    return (isinstance(x, (float, int)) and not isinstance(x, bool)
            and math.isfinite(x) and (minimum is None or x >= minimum)
            and (not positive or x > 0))


@dataclass(frozen=True)
class StateObservation:
    """State estimates have to be supplied by an independently defined measurement map.
    source_id identifies that map; it does not establish the map's physical validity.
    """
    t: float
    state: State
    source_id: str
    uncertainty: tuple[float, ...]


def realization_step(before: StateObservation, after: StateObservation, params: Params,
                     u: float, *, scales: tuple[float, ...], max_step: float = .01):
    """One-step consistency test using the unmodified original core, with held input.

    Scales, uncertainty and time are explicitly in the specified model coordinates.
    The residual is normalized; no universal performance or stability claim follows.
    """
    if before.source_id != after.source_id or not before.source_id.strip():
        raise ValueError("measurement map changed or missing")
    dt = after.t - before.t
    if not number(dt, positive=True) or not number(max_step, positive=True) or dt/max_step > 10000:
        raise ValueError("invalid or excessive integration interval")
    if not number(u) or abs(u) > U_AUTHORITY:
        raise ValueError("control outside original authority")
    if len(scales) != 6 or not all(number(v, positive=True) for v in scales):
        raise ValueError("six positive normalization scales required")
    if any(len(o.uncertainty) != 6 or not all(number(v, minimum=0) for v in o.uncertainty)
           for o in (before, after)):
        raise ValueError("six nonnegative observation uncertainty bounds required")
    if not all(number(v) for o in (before,after) for v in o.state.as_tuple()):
        raise ValueError("nonfinite state")
    if not all(number(v) for v in asdict(params).values()) or params.E_max <= 0 or params.Q_B <= 0:
        raise ValueError("invalid model parameters")

    def advance(n):
        x = before.state
        h = dt/n
        for i in range(n):
            x = rk4_step(x, params, before.t + i*h, h, u)
        return x.as_tuple()

    n = max(1, math.ceil(dt/max_step))
    coarse, fine = advance(n), advance(2*n)
    if not all(number(v) for v in coarse + fine):
        raise ValueError("integration failed")
    actual = after.state.as_tuple()
    residual = tuple((a-p)/s for a,p,s in zip(actual,fine,scales))
    resolution = tuple(abs(a-b)/s for a,b,s in zip(fine,coarse,scales))
    return {"source_id": before.source_id, "states": STATE_NAMES, "prediction": fine,
            "observed": actual, "normalized_residual": residual,
            "numerical_refinement_difference": resolution,
            "initial_observation_uncertainty": before.uncertainty,
            "final_observation_uncertainty": after.uncertainty,
            "core_command_at_start": control_command(before.state, params, before.t, 1)[0],
            "status": "consistency_diagnostic_only"}
    # No claim of enclosure: the RK4 refinement is not a rigorous error bound and
    # propagating initial uncertainty needs a separate certified plant/model bound.
