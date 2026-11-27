"""Calibrating second-order regulation with the agent in the loop.

The question a calibration answers: which second-order values keep the
first-order variables in green the longest, without the agent ever dying and
with every axiom holding. Each evaluation is expensive (it runs the agent) and
noisy, the space has tens of dimensions, and there is a starting point that is
already viable: the priors.

:class:`RegulationSearch` is the search that worked for that problem. It is an
ask/tell loop, so the caller owns how a candidate is evaluated:

    search = RegulationSearch(space, prior, measures, constraints, fatal=check)
    search.tell("priors", prior, measured, violations)       # the prior first
    while not good_enough:
        batch = search.ask(9)                                  # screened for free
        for cand in batch:
            search.tell(cand["id"], cand["values"], *evaluate(cand["values"]))
        search.close_batch()                                   # moves the region

What it does, in the order money is spent:

1. **Fatal assumptions first, for free.** ``fatal(values)`` returns the reasons
   a candidate cannot hold whatever the agent does (basal negligence does not
   kill, the gate never opens). Those are never evaluated, and they still teach
   the constraint model.
2. **Local, from the best viable point.** Candidates are drawn inside a trust
   region centred on the best point that meets the constraints (TuRBO; with
   black-box constraints and batches it is SCBO, Eriksson & Poloczek 2021).
   Sampling the whole space mostly lands on dead candidates.
3. **Learning from everything measured.** One Gaussian process per measure and
   per constraint, refitted on every call.
4. **No fixed weights between measures.** Each candidate of a batch is chosen
   with a different, random weighting (augmented Chebyshev scalarisation,
   ParEGO, Knowles 2006), so a batch walks the front instead of fixing a
   preference.

:func:`comparable_and_fit` is the acceptance test against a first-order
baseline. BoTorch is needed only by :meth:`RegulationSearch.ask`.
"""
from __future__ import annotations

import json
import math
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional, Sequence


# ── the space ────────────────────────────────────────────────────────────────

class SearchSpace:
    """Knobs mapped to the unit cube.

    Each knob is one of::

        ("log", lo, hi)            positive scale, searched in log
        ("lin", lo, hi)            bounded value
        ("cat", [a, b, c])         one of several (ordered as given)
        ("ordered", lo, hi, n)     n cut points kept sorted (zone bands)
        ("subset", [a, b, c])      any subset, as a list
    """

    def __init__(self, knobs: dict):
        self.knobs = dict(knobs)
        self.dims: list = []
        for name, spec in self.knobs.items():
            n = spec[3] if spec[0] == "ordered" else len(spec[1]) if spec[0] == "subset" else 1
            self.dims += [(name, i) for i in range(n)]

    def __len__(self) -> int:
        return len(self.dims)

    def encode(self, values: dict) -> list:
        x: list = []
        for name, t in self.knobs.items():
            v = values[name]
            if t[0] == "log":
                x.append((math.log(v) - math.log(t[1])) / (math.log(t[2]) - math.log(t[1])))
            elif t[0] == "lin":
                x.append((v - t[1]) / (t[2] - t[1]))
            elif t[0] == "cat":
                x.append(list(t[1]).index(v) / max(1, len(t[1]) - 1))
            elif t[0] == "ordered":
                x += [(c - t[1]) / (t[2] - t[1]) for c in v]
            elif t[0] == "subset":
                x += [1.0 if item in v else 0.0 for item in t[1]]
            else:
                raise ValueError(f"unknown knob kind {t[0]!r} for {name!r}")
        return [min(1.0, max(0.0, float(a))) for a in x]

    def decode(self, x: Sequence[float]) -> dict:
        values, i = {}, 0
        for name, t in self.knobs.items():
            if t[0] == "log":
                values[name] = math.exp(math.log(t[1]) + x[i] * (math.log(t[2]) - math.log(t[1]))); i += 1
            elif t[0] == "lin":
                values[name] = t[1] + x[i] * (t[2] - t[1]); i += 1
            elif t[0] == "cat":
                values[name] = list(t[1])[int(round(x[i] * (len(t[1]) - 1)))]; i += 1
            elif t[0] == "ordered":
                values[name] = sorted(t[1] + a * (t[2] - t[1]) for a in x[i:i + t[3]]); i += t[3]
            elif t[0] == "subset":
                values[name] = [item for item, a in zip(t[1], x[i:i + len(t[1])]) if a >= 0.5]; i += len(t[1])
        return values


# ── acceptance ───────────────────────────────────────────────────────────────

def comparable_and_fit(candidate: dict, baseline: dict, *, per_variable: Sequence[str], joint: str,
                       tolerance: float, deaths: int, failed_axioms: int) -> dict:
    """Is a calibrated second order comparable to a first-order baseline, and fit?

    Fit: no deaths and no failed axiom. Comparable: every per-variable green
    time within ``tolerance`` of the baseline's, and the time with all
    variables in green at once **above** the baseline's. A joint green time
    below the baseline means the tensions between needs are badly calibrated,
    even when each variable looks fine on its own.

    ``tolerance`` is in the units of the measures and has no default: how close
    is comparable is the experimenter's call.
    """
    below = {k: round(baseline[k] - candidate[k], 4) for k in per_variable if candidate[k] < baseline[k] - tolerance}
    fit = deaths == 0 and failed_axioms == 0
    comparable = not below and candidate[joint] > baseline[joint]
    return dict(fit=fit, comparable=comparable, accepted=fit and comparable, below_baseline=below,
                joint=dict(candidate=candidate[joint], baseline=baseline[joint]))


# ── the search ───────────────────────────────────────────────────────────────

@dataclass
class RegulationSearch:
    """Trust-region search with constraints, free fatal screening and memory.

    space        the knobs (:class:`SearchSpace` or the dict it takes)
    prior        values of the starting point; must be told first
    measures     ``{name: ("max" | "min", lo, hi)}`` — what is optimised, with
                 the range used to put every measure on the same scale
    constraints  names of the violation counts; a point is viable when all
                 are <= 0 (deaths per run, failed axioms, ...)
    fatal        ``values -> [reasons]``; non-empty means "cannot hold whatever
                 the agent does". It must not need the agent
    side         initial side of the trust region in the unit cube. 0.25 is
                 ±1/8 of each knob's range
    side_max     largest side. TuRBO's default is 0.8; where the viable ground
                 is narrow, growing the region after a success loses the batch
                 (rc-gamma: both batches at 0.5 collapsed, both at 0.25 held)
    """
    space: SearchSpace
    prior: dict
    measures: dict
    constraints: Sequence[str]
    fatal: Optional[Callable[[dict], list]] = None
    side: float = 0.25
    side_min: float = 0.5 ** 7
    side_max: float = 0.25
    points: dict = field(default_factory=dict)       # id -> {values, measures, violations, runs}
    discarded: list = field(default_factory=list)    # [{values, reasons}] screened out for free
    history: list = field(default_factory=list)
    _n: int = 0
    _batch: list = field(default_factory=list)
    _centre_before: Optional[str] = None

    def __post_init__(self) -> None:
        if not isinstance(self.space, SearchSpace):
            self.space = SearchSpace(self.space)

    # — what was measured —

    def tell(self, name: str, values: dict, measures: dict, violations: dict, runs: int = 1) -> None:
        """Record one evaluated candidate. A later evaluation with at least as
        many runs replaces an earlier one of the same name."""
        old = self.points.get(name)
        if old is None or runs >= old["runs"]:
            self.points[name] = dict(values=dict(values), measures=dict(measures),
                                     violations=dict(violations), runs=int(runs))

    def _z(self, measures: dict) -> list:
        """Every measure in [0, 1], larger is better."""
        z = []
        for name, (sense, lo, hi) in self.measures.items():
            u = (measures[name] - lo) / (hi - lo)
            z.append(u if sense == "max" else 1.0 - u)
        return z

    def _c(self, violations: dict) -> list:
        return [float(violations[k]) for k in self.constraints]

    def value(self, name: str) -> float:
        """One number for ranking viable points: the mean of the measures,
        which is the expected value of the random weighting."""
        z = self._z(self.points[name]["measures"])
        return sum(z) / len(z)

    def viable(self, name: str) -> bool:
        return max(self._c(self.points[name]["violations"])) <= 0

    def best(self) -> str:
        """The trust-region centre: the viable point with most value; when none
        is viable, the one that violates least."""
        if not self.points:
            raise ValueError("nothing measured yet: tell the prior first")
        ok = [n for n in self.points if self.viable(n)]
        if ok:
            return max(ok, key=self.value)
        return min(self.points, key=lambda n: (sum(max(0.0, c) for c in self._c(self.points[n]["violations"])),
                                               -self.value(n)))

    # — what to try next —

    def ask(self, q: int, seed: int = 0, max_rounds: int = 6) -> list:
        """``q`` candidates ``{"id", "values"}`` inside the trust region, none
        with a fatal assumption."""
        centre = self.best()
        self._centre_before = centre
        X = [self.space.encode(p["values"]) for p in self.points.values()]
        Z = [self._z(p["measures"]) for p in self.points.values()]
        out, rounds = [], 0
        while len(out) < q and rounds < max_rounds:
            Xc = X + [self.space.encode({**self.prior, **d["values"]}) for d in self.discarded]
            C = [self._c(p["violations"]) for p in self.points.values()] + [d["violations"] for d in self.discarded]
            for x in _propose(X, Z, Xc, C, self.space.encode(self.points[centre]["values"]), self.side,
                              q - len(out), seed * 100 + rounds):
                values = self.space.decode(x)
                reasons = self.fatal(values) if self.fatal else []
                if reasons:
                    # a fatal assumption is a certain violation of every constraint it names; when
                    # the checker gives no mapping, it counts against the last constraint
                    self.discard(values, reasons)
                else:
                    self._n += 1
                    out.append(dict(id=f"c{self._n}", values=values))
            rounds += 1
        self._batch = [c["id"] for c in out]
        return out

    def discard(self, values: dict, reasons: list, violations: Optional[list] = None) -> None:
        """Record a candidate ruled out without evaluating it."""
        v = violations if violations is not None else [0.0] * (len(self.constraints) - 1) + [float(len(reasons))]
        self.discarded.append(dict(values=dict(values), reasons=list(reasons), violations=list(v)))

    def close_batch(self) -> dict:
        """After telling the results of the last ``ask``: grow the region if the
        batch improved on the centre, shrink it otherwise."""
        before, now = self._centre_before, self.best()
        improved = False
        if before is not None and now != before and now in self._batch:
            if self.viable(now):
                improved = (not self.viable(before)) or self.value(now) > self.value(before)
            else:
                viol = lambda n: sum(max(0.0, c) for c in self._c(self.points[n]["violations"]))
                improved = viol(now) < viol(before)
        self.side = min(self.side_max, 2 * self.side) if improved else max(self.side_min, self.side / 2)
        step = dict(batch=len(self.history) + 1, centre_before=before, best=now, improved=improved, side=self.side)
        self.history.append(step)
        self._batch = []
        return step

    def crucial(self, k: int = 10) -> list:
        """The knobs that weigh most on viability: shortest length-scale in the
        Gaussian process of each constraint."""
        torch, fit, SingleTaskGP, Standardize, MLL = _botorch()[:5]
        Xc = [self.space.encode(p["values"]) for p in self.points.values()] + [
            self.space.encode({**self.prior, **d["values"]}) for d in self.discarded]
        C = [self._c(p["violations"]) for p in self.points.values()] + [d["violations"] for d in self.discarded]
        Xc, C = torch.tensor(Xc, dtype=torch.double), torch.tensor(C, dtype=torch.double)
        weight: dict = {}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for j in range(C.shape[1]):
                y = C[:, j].reshape(-1, 1)
                if float(y.std()) < 1e-9:
                    continue
                m = SingleTaskGP(Xc, y, outcome_transform=Standardize(m=1))
                fit(MLL(m.likelihood, m))
                for (knob, _i), l in zip(self.space.dims, m.covar_module.lengthscale.detach().flatten().tolist()):
                    weight[knob] = max(weight.get(knob, 0.0), 1.0 / l)
        return sorted(weight, key=lambda n: -weight[n])[:k]

    # — keeping the state between batches —

    def save(self, path: str | Path) -> None:
        json.dump(dict(side=self.side, n=self._n, points=self.points, discarded=self.discarded,
                       history=self.history, batch=self._batch, centre_before=self._centre_before),
                  open(path, "w"), ensure_ascii=False, indent=1)

    def load(self, path: str | Path) -> "RegulationSearch":
        s = json.load(open(path))
        self.side, self._n, self.points = s["side"], s["n"], s["points"]
        self.discarded, self.history = s["discarded"], s["history"]
        self._batch, self._centre_before = s.get("batch", []), s.get("centre_before")
        return self


def _botorch():
    try:
        import torch
        from botorch.fit import fit_gpytorch_mll
        from botorch.generation.sampling import ConstrainedMaxPosteriorSampling
        from botorch.models import ModelListGP, SingleTaskGP
        from botorch.models.transforms.outcome import Standardize
        from gpytorch.mlls import ExactMarginalLogLikelihood
    except ImportError as e:                                # pragma: no cover
        raise ImportError("RegulationSearch.ask needs BoTorch: pip install botorch") from e
    return torch, fit_gpytorch_mll, SingleTaskGP, Standardize, ExactMarginalLogLikelihood, ModelListGP, ConstrainedMaxPosteriorSampling


def _propose(X, Z, Xc, C, centre, side: float, n: int, seed: int) -> list:
    """``n`` points in the region of side ``side`` around ``centre``.

    X, Z   what was measured with the agent (Z: measures to maximise, in [0, 1])
    Xc, C  everything that informs the constraints (C <= 0 is viable),
           including what was discarded for free
    """
    torch, fit, SingleTaskGP, Standardize, MLL, ModelListGP, Sampler = _botorch()
    from torch.quasirandom import SobolEngine
    torch.manual_seed(seed)
    X, Z, Xc, C = (torch.tensor(a, dtype=torch.double) for a in (X, Z, Xc, C))
    D = X.shape[1]

    def gp(x, y):
        y = y.reshape(-1, 1)
        if float(y.std()) < 1e-9:                           # a quantity that has not varied yet
            y = y + 1e-6 * torch.randn_like(y)
        m = SingleTaskGP(x, y, outcome_transform=Standardize(m=1))
        fit(MLL(m.likelihood, m))
        return m
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        constraint_model = ModelListGP(*[gp(Xc, C[:, j]) for j in range(C.shape[1])])
        c = torch.tensor(centre, dtype=torch.double)
        lo, hi = torch.clamp(c - side / 2, 0.0, 1.0), torch.clamp(c + side / 2, 0.0, 1.0)
        m_c = min(5000, max(2000, 200 * D))
        for k in range(n):
            w = torch.distributions.Dirichlet(torch.ones(Z.shape[1], dtype=torch.double)).sample()
            y = (w * Z).min(dim=1).values + 0.05 * (w * Z).sum(dim=1)        # augmented Chebyshev
            model = gp(X, y)
            pert = lo + (hi - lo) * SobolEngine(D, scramble=True, seed=seed * 1000 + k).draw(m_c).to(torch.double)
            mask = torch.rand(m_c, D, dtype=torch.double) <= min(1.0, 20.0 / D)   # TuRBO: move ~20 dims
            empty = torch.where(mask.sum(1) == 0)[0]
            mask[empty, torch.randint(0, D, (len(empty),))] = True
            cand = c.expand(m_c, D).clone()
            cand[mask] = pert[mask]
            ts = Sampler(model=model, constraint_model=constraint_model, replacement=False)
            with torch.no_grad():
                out.append(ts(cand, num_samples=1)[0].tolist())
    return out
