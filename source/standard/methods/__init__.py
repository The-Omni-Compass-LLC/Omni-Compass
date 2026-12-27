# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The rival methods of the standard organism (docs/ORGANISM_GAP_REGISTER.md, sections D and H).

Each is our own implementation of a published control, estimation, optimization or allocation method, named as our
implementation of that method and never as anyone's product (the founder's benchmark rule of 27 December). Each runs as a
native manager or optimizer on the stack, alone, and then with Omni-Compass on top; its own parameters (gains, horizons,
noise levels, learning rates, step sizes) are listed in its PARAMS with a range, so Omni-Compass can govern the method itself
and never replaces it.

Four kinds, one interface each:
  controller  act(obs) -> the count it wants (copies of a service); obs: t, dt, u (count now), y (use per copy, the share of
              its request), r (the target use), lo, hi (the count's bounds); optional lat and slo (response time, its line)
  estimator   update(t, z); forecast(h) -> the load h seconds ahead (wrapped as a controller by control.Predictive)
  tuner       ask() -> a setting in [0, 1] (or a list of them); tell(cost): the cost the stack showed at that setting
  allocator   allocate(needs, budget, lo, hi) -> a count for each service, summing to at most the budget

REGISTRY maps each method's name to (family, kind, class). Pure Python, no packages, deterministic from its seed.
"""
from __future__ import annotations

from . import allocate, control, estimate, tune

REGISTRY = {}
for _mod in (control, estimate, tune, allocate):
    for _name in dir(_mod):
        _c = getattr(_mod, _name)
        if isinstance(_c, type) and getattr(_c, "NAME", "") and _c.__module__ == _mod.__name__:
            REGISTRY[_c.NAME] = (_c.FAMILY, _c.KIND, _c)

FAMILIES = sorted({f for f, _, _ in REGISTRY.values()})


def make(name, **params):
    """The method by name, with its parameters (each defaulting to its PARAMS default)."""
    return REGISTRY[name][2](**params)
