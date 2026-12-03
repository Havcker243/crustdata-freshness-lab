"""Request workload generation.

Requests arrive as a Poisson process in time; each request targets a record
sampled from a selection distribution (uniform or Zipf-style skewed).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Literal

from .models import Request

Distribution = Literal["uniform", "zipf"]


@dataclass
class WorkloadConfig:
    duration_s: float
    requests_per_second: float
    distribution: Distribution = "uniform"
    zipf_alpha: float = 1.1  # only used when distribution == "zipf"
    seed: int = 7


def generate_workload(cfg: WorkloadConfig, record_ids: list[str]) -> list[Request]:
    if not record_ids:
        raise ValueError("record_ids must be non-empty")
    if cfg.requests_per_second <= 0:
        raise ValueError("requests_per_second must be positive")

    rng = random.Random(cfg.seed)
    mean_interval = 1.0 / cfg.requests_per_second

    # Precompute Zipf weights if needed.
    n = len(record_ids)
    if cfg.distribution == "zipf":
        weights = [1.0 / ((i + 1) ** cfg.zipf_alpha) for i in range(n)]
        total = sum(weights)
        cum = []
        running = 0.0
        for w in weights:
            running += w / total
            cum.append(running)
    else:
        cum = None

    def _sample_record() -> str:
        if cum is None:
            return record_ids[rng.randrange(n)]
        u = rng.random()
        # Binary search would be faster, but n is bounded here.
        for idx, c in enumerate(cum):
            if u <= c:
                return record_ids[idx]
        return record_ids[-1]

    out: list[Request] = []
    t = 0.0
    while True:
        u = rng.random() or 1e-12
        t += -mean_interval * math.log(u)
        if t > cfg.duration_s:
            return out
        out.append(Request(timestamp=t, record_id=_sample_record()))
