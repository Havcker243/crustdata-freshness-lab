"""Evaluation engine.

Runs one workload through one strategy against one World, isolating state so
multiple strategies can be compared on identical inputs.
"""

from __future__ import annotations

from dataclasses import dataclass

from .generator import World
from .metrics import ExperimentSummary, MetricsCollector
from .models import Request
from .strategies.base import Strategy


@dataclass
class ExperimentResult:
    summary: ExperimentSummary
    requests_processed: int


def run_experiment(
    strategy: Strategy,
    requests: list[Request],
    world: World,
) -> ExperimentResult:
    """Drive a strategy through the given workload.

    The engine passes the world's `fetch` as the strategy's fetch function.
    Each fetch costs one credit and advances ground truth to the request time.
    """
    collector = MetricsCollector(strategy.name, strategy.describe())

    for req in requests:
        # Make sure ground truth is advanced to request time whether or not the
        # strategy fetches. This lets us measure stale responses even on hits.
        world.advance_to(req.timestamp)
        result = strategy.handle(req, world.fetch)
        truth = world.ground_truth(req.record_id, req.timestamp)
        collector.record(req, result, truth)

    return ExperimentResult(summary=collector.summary(), requests_processed=len(requests))
