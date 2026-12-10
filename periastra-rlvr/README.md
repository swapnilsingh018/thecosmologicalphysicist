# Periastra RLVR (`periastra-rlvr`)

**Anti-Reward-Hacking Physics & Scientific-Coding RLVR Verification Engine** built for frontier post-training stacks (**HuggingFace TRL `GRPOTrainer`**, **Prime Intellect `verifiers.v1`**, and custom distributed RL rollout workers).

Zero external dependencies (`float64` Python stdlib reference solvers). Apache-2.0 licensed.

## Why This Exists
Classic math and coding benchmarks are saturated, and standard scalar/MSE verifiers in continuous physics & scientific coding are easily reward-hacked via hardcoded lookups, non-conservative hacks, explicit-Euler short-horizon shortcuts, ultra-wide fake confidence intervals, or sandbox escapes.

**Periastra RLVR** enforces a **5-Gate Physical Verification Pipeline**:
1. **AST + Isolated Subprocess Sandbox** (blocks non-`math` imports, dunder attribute escapes, `eval`/`exec`, file/OS/network calls, and infinite loops).
2. **Physical Isomorphic Perturbation Testing (IPT)** (hidden temperature shifts, Buckingham-$\Pi$ unit/length rescalings, $10\times$ anisotropic grids, time-reversal $+dt/-dt$, and RG semigroup composition).
3. **Discrete Conservation Law Gate** (First-Law flux closure, exact $\nabla_h \cdot \mathbf{u} = 0$ + $L^2$ orthogonality, bounded Hamiltonian energy drift, differential RG flow closure, and strictly proper Winkler UQ scoring).
4. **Multi-Resolution Convergence & Hidden Reference Verification**.
5. **Canonical SHA-256 Audit Receipts** for reproducible RL training logs and enterprise QA.

## Quick Start

```python
from periastra_rlvr.adapters.trl import build_grpo_dataset, make_grpo_reward_func

dataset_rows = build_grpo_dataset(["cht_fvm_1d", "symplectic_orbit_2k"], n_per_env=64, difficulty=3)
reward_fn = make_grpo_reward_func(strict_ipt=True, isolated=True)
# Pass `reward_funcs=reward_fn` directly into `trl.GRPOTrainer(...)`
```

```bash
# Run the 6-environment HackBench red-team audit & host CPU benchmark
periastra-rlvr hackbench

# Generate parametric JSONL tasks and start localhost HTTP grading worker
periastra-rlvr generate --env all --n 25 --difficulty 4 --out tasks.jsonl
periastra-rlvr serve --port 8090
```
