"""
Constrained dynamic programming solver for the FCDAM optimization extension
(Section 9, equation 25).

    max_{u_0,...,u_T}  E_0 [ sum_{t=0}^T beta^t U(F_{i,t}) ]
    subject to  Tier-0 constraints, capital dynamics, flourishing production,
                budget, GDP classification.

This is a reference implementation for a small, discrete state-action space.
For higher-dimensional problems, use approximate dynamic programming,
model predictive control, or safe/constrained reinforcement learning.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np


@dataclass(frozen=True)
class DPResult:
    """Result of a dynamic programming solve."""

    value_function: np.ndarray  # shape (T+1, n_states)
    policy: np.ndarray         # shape (T, n_states)
    best_initial_state: int
    best_initial_value: float


def solve_dynamic_program(
    *,
    n_states: int,
    n_actions: int,
    transition: Callable[[int, int], Sequence[tuple[int, float]]],
    reward: Callable[[int, int], float],
    horizon: int,
    discount: float = 0.95,
    constraint_mask: np.ndarray | None = None,
) -> DPResult:
    """
    Finite-horizon discounted dynamic program.

    Parameters
    ----------
    n_states : int
    n_actions : int
    transition : callable (state, action) -> sequence of (next_state, prob)
        Transition probabilities must sum to 1 for each (state, action).
    reward : callable (state, action) -> float
        Single-period reward (e.g., U(F)).
    horizon : int
        Number of periods T.
    discount : float in [0, 1)
    constraint_mask : optional array of shape (n_states, n_actions)
        Boolean mask: True where the action is feasible in that state.

    Returns
    -------
    DPResult
        Value function, policy, and best initial state.
    """
    if not 0.0 <= discount < 1.0:
        raise ValueError("discount must be in [0, 1)")
    if constraint_mask is None:
        constraint_mask = np.ones((n_states, n_actions), dtype=bool)
    else:
        if constraint_mask.shape != (n_states, n_actions):
            raise ValueError("constraint_mask must have shape (n_states, n_actions)")

    V = np.zeros((horizon + 1, n_states))
    policy = np.zeros((horizon, n_states), dtype=int)

    for t in range(horizon - 1, -1, -1):
        for s in range(n_states):
            best_val = -np.inf
            best_a = 0
            for a in range(n_actions):
                if not constraint_mask[s, a]:
                    continue
                r = reward(s, a)
                expected_next = 0.0
                for s2, p in transition(s, a):
                    expected_next += p * V[t + 1, s2]
                val = r + discount * expected_next
                if val > best_val:
                    best_val = val
                    best_a = a
            if best_val == -np.inf:
                raise ValueError(f"no feasible action for state {s}")
            V[t, s] = best_val
            policy[t, s] = best_a

    best_initial_state = int(np.argmax(V[0]))
    return DPResult(
        value_function=V,
        policy=policy,
        best_initial_state=best_initial_state,
        best_initial_value=float(V[0, best_initial_state]),
    )
