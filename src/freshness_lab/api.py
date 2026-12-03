"""FastAPI stub for the future Next.js dashboard.

Exposes two endpoints:
  GET  /strategies     -> list registered strategies
  POST /experiments    -> run a comparison with the given config, return rows
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .experiments import ComparisonConfig, run_comparison
from .strategies import STRATEGY_REGISTRY

app = FastAPI(title="Freshness Lab", version="0.1.0")


class ExperimentRequest(BaseModel):
    seed: int = 42
    duration_days: float = Field(7.0, ge=0.01)
    requests_per_second: float = Field(2.0, gt=0)
    n_companies: int = Field(200, ge=1)
    n_people: int = Field(200, ge=1)
    ttl_hours: float = Field(24.0, ge=0)
    distribution: str = "zipf"
    strategies: list[str] = Field(default_factory=lambda: ["no_cache", "fixed_ttl"])


@app.get("/strategies")
def list_strategies() -> list[str]:
    return list(STRATEGY_REGISTRY.keys())


@app.post("/experiments")
def run_experiments(req: ExperimentRequest) -> dict[str, Any]:
    cfg = ComparisonConfig(
        seed=req.seed,
        duration_s=req.duration_days * 24 * 3600,
        n_companies=req.n_companies,
        n_people=req.n_people,
        requests_per_second=req.requests_per_second,
        distribution=req.distribution,
        fixed_ttl_s=req.ttl_hours * 3600,
        strategies=req.strategies,
    )
    results = run_comparison(cfg)
    return {
        "rows": [r.summary.as_row() for r in results],
        "config": req.model_dump(),
    }
