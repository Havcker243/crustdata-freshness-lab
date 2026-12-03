"""Convenience wrapper: build a world, a workload, and compare strategies."""

from __future__ import annotations

from dataclasses import dataclass, field

from .engine import ExperimentResult, run_experiment
from .generator import World
from .strategies import STRATEGY_REGISTRY
from .strategies.base import Strategy
from .workload import WorkloadConfig, generate_workload


@dataclass
class ComparisonConfig:
    seed: int = 42
    duration_s: float = 7 * 24 * 3600  # one week
    n_companies: int = 200
    n_people: int = 200
    requests_per_second: float = 2.0
    distribution: str = "zipf"
    zipf_alpha: float = 1.1
    fixed_ttl_s: float = 24 * 3600  # one day
    strategies: list[str] = field(default_factory=lambda: ["no_cache", "fixed_ttl"])


def build_strategy(name: str, cfg: ComparisonConfig) -> Strategy:
    cls = STRATEGY_REGISTRY[name]
    if name == "fixed_ttl":
        return cls(ttl_s=cfg.fixed_ttl_s)
    return cls()


def run_comparison(cfg: ComparisonConfig) -> list[ExperimentResult]:
    """Run every named strategy against an identical world + workload."""
    results: list[ExperimentResult] = []
    for strategy_name in cfg.strategies:
        world = World(seed=cfg.seed, horizon_s=cfg.duration_s)
        world.generate(n_companies=cfg.n_companies, n_people=cfg.n_people)
        workload = generate_workload(
            WorkloadConfig(
                duration_s=cfg.duration_s,
                requests_per_second=cfg.requests_per_second,
                distribution=cfg.distribution,  # type: ignore[arg-type]
                zipf_alpha=cfg.zipf_alpha,
                seed=cfg.seed + 1,
            ),
            record_ids=list(world.record_ids()),
        )
        strategy = build_strategy(strategy_name, cfg)
        results.append(run_experiment(strategy, workload, world))
    return results
