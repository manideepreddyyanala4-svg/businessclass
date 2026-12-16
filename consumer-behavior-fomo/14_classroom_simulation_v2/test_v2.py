"""Acceptance tests A8.1-A8.9 from 13_independent_scientific_review/codex_implementation_instructions.md.

Tests use seeds other than the predeclared primary seed. Monte Carlo tolerances are 4-SE software bounds,
not human-frequency bands.
"""
import csv
import io
import json
import math
import unittest
from collections import Counter
from copy import deepcopy
from statistics import correlation, mean, variance

import simulate_v2 as S
from analysis import analyze

ROOT = S.ROOT
V1 = json.loads((ROOT.parent / "12_reproducible_simulation" / "parameters.json").read_text(encoding="utf-8"))
P = json.loads((ROOT / "parameters_v2.json").read_text(encoding="utf-8"))
TEST_SEED = 424242
LARGE = 20000


def to_csv(rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def variant(**changes):
    config = deepcopy(P)
    for key, value in changes.items():
        group, setting = key.split("__")
        config[group][setting] = value
    return config


def large(scenario_name, config, seed=TEST_SEED, n=LARGE):
    return S.generate_batch(seed, "TEST", scenario_name, P["scenarios"][scenario_name], config, n, n, True)[0]


def recode(item, value, arm):
    if item == "MC1":
        return "correct" if value == S.SCHEMA["checks"]["MC1"][arm] else ("unsure" if value == "Cannot tell" else "other")
    if item == "MC2":
        earlier = "09:00" if arm == "A" else "01:00"
        return {"05:00": "correct", "Cannot remember": "unsure", earlier: "earlier_value"}.get(value, "never_shown")
    return value


class AcceptanceTests(unittest.TestCase):
    def test_a81_v1_regression_byte_identical(self):
        rows = []
        for name in V1["scenarios"]:
            rows += S.v1_compat_rows(name, V1, V1["runtime"]["sample_seed"], V1["runtime"]["n_per_arm"])[0]
        archived = (ROOT.parent / "12_reproducible_simulation" / "example" / "synthetic_responses.csv").read_text(
            encoding="utf-8")
        self.assertEqual(to_csv(rows), archived)

    def test_a82_seed_isolation(self):
        for seed in S.RESERVED_SEEDS:
            with self.assertRaises(ValueError):
                S.sample_profile(seed, "X", 1)
        import random
        v1_latent = set()
        for arm in ("A", "B"):
            rng = random.Random(S.derived_seed(V1["runtime"]["sample_seed"], "generation", arm))
            for _ in range(75):
                v1_latent.add(tuple(S._draw_v1_order(rng)[k] for k in S.LATENT_NAMES))
        v2 = {tuple(S.sample_profile(P["runtime"]["seed"], P["runtime"]["batch_id"], i)[k] for k in S.LATENT_NAMES)
              for i in range(1, 151)}
        self.assertFalse(v1_latent & v2)

    def test_a83_gate_algebra(self):
        self.assertEqual(S.gate_multiplier("noticed", 1, 0.0, False), 0)
        self.assertEqual(S.gate_multiplier("not_noticed", 1, 0.0, False), 1)
        self.assertEqual(S.gate_multiplier("all", 0, 0.9, True), 0)
        self.assertAlmostEqual(S.gate_multiplier("attention_increasing_offset", 1, 0.2, True), 0.7)
        self.assertAlmostEqual(S.gate_multiplier("attention_decreasing_offset", 1, 0.2, True), 1.3)
        with self.assertRaises(ValueError):
            S.gate_multiplier("sometimes", 1, 0.5, True)

    def test_a84_shared_drivers_off_removes_dependence(self):
        config = variant(baseline__valuation_fomo=0, baseline__valuation_urge=0, baseline__shared_fomo_urge=0,
                         baseline__deadline_fomo=0, ordinal__style=0)
        rows = large("null", config)
        r = correlation([S.score(x, "FOMO") for x in rows], [S.score(x, "IBU") for x in rows])
        self.assertLess(abs(r), 4 / math.sqrt(len(rows)))

    def test_a85_fomo_only_produces_indirect_without_mediation(self):
        d = S.h3_decomposition(large("fomo_only", P))
        self.assertLess(abs(d["total_IBU_B_minus_A"]), 4 * d["total_se"])
        self.assertLess(d["indirect_a_times_b"], -8 * d["total_se"])

    def test_a86_null_has_arm_invariant_distributions(self):
        rows = large("null", P)
        for item in S.ITEMS:
            # MC1/MC2 correct options differ by arm by design: compare correctness structure, not labels.
            counts = {arm: Counter(recode(item, x[item], arm) for x in rows if x["assigned_arm"] == arm)
                      for arm in ("A", "B")}
            for option in set(counts["A"]) | set(counts["B"]):
                pa, pb = counts["A"][option] / LARGE, counts["B"][option] / LARGE
                pooled = (pa + pb) / 2
                se = math.sqrt(pooled * (1 - pooled) * 2 / LARGE)
                self.assertLess(abs(pa - pb), 4 * se + 1e-12, (item, option))

    def test_a87_complete_mode(self):
        kwargs = dict(seed=TEST_SEED, batch_id="TEST", scenario_name="kb_mixture",
                      scenario=P["scenarios"]["kb_mixture"], n_a=500, n_b=500)
        complete, pre_c, *_ = S.generate_batch(config=P, complete_response_mode=True, **kwargs)
        stress = variant(missing__item_logit=-1.0, missing__late_page_probability=0.2)
        masked, pre_m, *_ = S.generate_batch(config=stress, complete_response_mode=False, **kwargs)
        complete_stress, *_ = S.generate_batch(config=stress, complete_response_mode=True, **kwargs)
        self.assertEqual(sum(v == "" for r in complete for v in r.values()), 0)
        self.assertEqual(sum(v == "" for r in complete_stress for v in r.values()), 0)
        self.assertGreater(sum(v == "" for r in masked for v in r.values()), 0)
        self.assertEqual(pre_c, pre_m)

    def test_a89_batch_integrity_and_determinism(self):
        args = (TEST_SEED, "TEST", "kb_mixture", P["scenarios"]["kb_mixture"], P, 75, 75, True)
        rows1, *_ = S.generate_batch(*args)
        rows2, *_ = S.generate_batch(*args)
        self.assertEqual(rows1, rows2)
        S.validate_rows(rows1)
        self.assertEqual(sum(r["assigned_arm"] == "A" for r in rows1), 75)
        self.assertEqual(sum(r["assigned_arm"] == "B" for r in rows1), 75)
        self.assertEqual(len({r["profile_id"] for r in rows1}), 150)
        self.assertEqual(tuple(rows1[0]), S.V2_FIELDS)
        result = analyze(rows1, 1, 50)
        self.assertEqual(result["H2_primary_IBU"]["A"]["n"], 75)

    def test_invalid_values_are_rejected(self):
        rows, *_ = S.generate_batch(TEST_SEED, "TEST", "null", P["scenarios"]["null"], P, 3, 3, True)
        rows[0]["FOMO1"] = "8"
        with self.assertRaises(ValueError):
            S.validate_rows(rows)
        rows[0]["FOMO1"] = "4"
        rows[1]["synthetic_id"] = rows[0]["synthetic_id"]
        with self.assertRaises(ValueError):
            S.validate_rows(rows)

    def test_scenarios_are_valid_and_assignment_is_permutation(self):
        for scenario in P["scenarios"].values():
            S.validate_scenario(scenario)
        ids = [f"P{i}" for i in range(150)]
        assignment = S.assign(TEST_SEED, "TEST", ids, 75, 75)
        self.assertEqual(sorted(assignment), sorted(ids))
        self.assertEqual(list(assignment.values()).count("A"), 75)
        with self.assertRaises(ValueError):
            S.assign(TEST_SEED, "TEST", ids, 75, 74)


if __name__ == "__main__":
    unittest.main()
