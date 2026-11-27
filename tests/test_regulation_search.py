"""RegulationSearch: the space, the free fatal screen, the region, and that it
improves on a viable start where sampling the whole space does not."""
import random

import pytest

from binsai.regulation_search import RegulationSearch, SearchSpace, comparable_and_fit


def test_space_round_trip():
    s = SearchSpace(dict(a=("log", 0.25, 4.0), b=("lin", 0.0, 1.0), c=("cat", ["x", "y", "z"]),
                         bands=("ordered", 0.05, 0.95, 3), parts=("subset", ["p", "q"])))
    v = dict(a=1.0, b=0.3, c="y", bands=[0.33, 0.55, 0.8], parts=["q"])
    assert len(s) == 1 + 1 + 1 + 3 + 2
    back = s.decode(s.encode(v))
    assert back["c"] == "y" and back["parts"] == ["q"]
    assert back["a"] == pytest.approx(1.0) and back["bands"] == pytest.approx([0.33, 0.55, 0.8])


def test_comparable_and_fit():
    base = dict(precision=78.3, energy=86.2, api=97.5, all=16.1)
    kw = dict(per_variable=("precision", "energy", "api"), joint="all", tolerance=5.0)
    good = dict(precision=80.1, energy=90.2, api=100.0, all=17.3)
    assert comparable_and_fit(good, base, deaths=0, failed_axioms=0, **kw)["accepted"]
    assert not comparable_and_fit(good, base, deaths=1, failed_axioms=0, **kw)["accepted"]
    # each variable fine, joint green below the baseline: tensions badly calibrated
    assert not comparable_and_fit(dict(good, all=12.8), base, deaths=0, failed_axioms=0, **kw)["comparable"]
    r = comparable_and_fit(dict(good, energy=54.1), base, deaths=0, failed_axioms=0, **kw)
    assert not r["comparable"] and "energy" in r["below_baseline"]


def _problem(D=12):
    rng = random.Random(0)
    space = SearchSpace({f"k{i}": ("lin", 0.0, 1.0) for i in range(D)})
    measure = lambda v: dict(g1=1 - sum((v[f"k{i}"] - 0.62) ** 2 for i in range(D)) / D * 8 + rng.gauss(0, 0.005),
                             g2=1 - sum((v[f"k{i}"] - 0.58) ** 2 for i in range(D)) / D * 8 + rng.gauss(0, 0.005))
    violation = lambda v: dict(dead=max(0.0, sum(v[f"k{i}"] for i in range(4)) / 4 - 0.7))
    prior = {f"k{i}": 0.5 for i in range(D)}
    return space, prior, measure, violation, rng


def test_fatal_candidates_are_never_returned():
    pytest.importorskip("botorch")
    space, prior, measure, violation, _ = _problem()
    seen = []

    def fatal(v):                                        # rules out the first two it is shown
        seen.append(v)
        return ["cannot hold"] if len(seen) <= 2 else []
    s = RegulationSearch(space, prior, dict(g1=("max", 0, 1), g2=("max", 0, 1)), ["dead"], fatal=fatal)
    s.tell("priors", prior, measure(prior), violation(prior))
    batch = s.ask(4)
    assert len(batch) == 4 and len(s.discarded) == 2     # it asked again to fill the batch
    assert all(c["values"] not in seen[:2] for c in batch)
    assert all(d["violations"] == [1.0] for d in s.discarded)   # and what was ruled out is evidence


def test_improves_on_a_viable_start_and_stays_in_the_region():
    pytest.importorskip("botorch")
    space, prior, measure, violation, rng = _problem()
    s = RegulationSearch(space, prior, dict(g1=("max", 0, 1), g2=("max", 0, 1)), ["dead"])
    s.tell("priors", prior, measure(prior), violation(prior))
    start = s.value("priors")
    for b in range(3):
        centre = space.encode(s.points[s.best()]["values"])
        side = s.side
        for c in s.ask(5, seed=b):
            x = space.encode(c["values"])
            assert all(abs(a - m) <= side / 2 + 1e-9 for a, m in zip(x, centre))
            s.tell(c["id"], c["values"], measure(c["values"]), violation(c["values"]))
        s.close_batch()
    assert s.viable(s.best()) and s.value(s.best()) > start
    assert s.side <= s.side_max
