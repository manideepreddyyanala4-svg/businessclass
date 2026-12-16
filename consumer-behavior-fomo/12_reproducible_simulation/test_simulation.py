import csv
import math
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from analysis import analyze, h3, indirect, t_critical, welch
from recover_legacy import ARCHIVE, project
from simulate import (
    BLOCKS, CONFIG, FIELDS, GENERATED, HISTORICAL, ITEMS, RATINGS, ROOT, SCHEMA,
    generate, read_rows, score, timer_answers, validate_rows, write_csv,
)
from study import digest, profiles, trial_metrics


class InstrumentTests(unittest.TestCase):
    def test_exact_sequence_and_domains(self):
        self.assertEqual(ITEMS, tuple("FOMO1 FOMO2 FOMO3 FOMO4 IBU1 IBU2 IBU3 CHECKOUT "
                                      "CR1 CR2 CR3 CR4 MC1 MC2".split()))
        self.assertEqual(len(SCHEMA["items"]), 27)
        self.assertEqual(SCHEMA["ratings"]["choices"], list(range(1, 8)))
        self.assertEqual(SCHEMA["ratings"]["anchors"], {"1": "Strongly disagree", "7": "Strongly agree"})
        self.assertTrue(all(not SCHEMA["items"][item]["required"] for item in ITEMS))
        self.assertEqual(SCHEMA["display"]["countdown"], {"A": ["09:00", "05:00"], "B": ["01:00", "05:00"]})
        self.assertEqual(SCHEMA["items"]["CHECKOUT"]["choices"],
                         ["Continue to simulated checkout", "Leave the offer"])
        self.assertEqual(SCHEMA["items"]["MC1"]["choices"], [
            "Continued counting down in line with elapsed time",
            "Appeared to restart / show more time than expected", "Cannot tell"])
        self.assertEqual(SCHEMA["items"]["MC2"]["choices"], ["01:00", "05:00", "09:00", "Cannot remember"])

    def test_reject_out_of_range_and_provenance_errors(self):
        rows, _ = generate("null", 84, 4)
        row = rows[0]
        for value in ("0", "8", "4.0", " 4", "neutral", None, 4):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_rows([dict(row, IBU2=value)])
        for change in (dict(MC2="00:05"), dict(MC1="4"), dict(CHECKOUT="Maybe"),
                       dict(data_status="REAL"), dict(synthetic_id=""), dict(assigned_arm="B"),
                       dict(timestamp="pretend")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_rows([dict(row, **change)])
        with self.assertRaises(ValueError):
            validate_rows([row, row])
        with self.assertRaises(ValueError):
            analyze(rows + generate("positive", 84, 2)[0], 9, 10)

    def test_csv_roundtrip_exact_including_unicode(self):
        rows, _ = generate("null", 84, 12)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path = Path(tmp) / "demo.csv"
            write_csv(path, rows)
            payload = path.read_bytes()
            self.assertEqual(read_rows(path), rows)
            write_csv(path, rows)
            self.assertEqual(path.read_bytes(), payload)
            path.write_text("assigned_arm,IBU1\nA,4\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_rows(path)

    def test_correct_wrong_unsure_and_earlier_confusion(self):
        for arm, earlier in (("A", "09:00"), ("B", "01:00")):
            args = CONFIG["checks"]
            valid = timer_answers(arm, True, 0, [0, 1, 1, 0, 1, 1], args)
            self.assertEqual(valid, (SCHEMA["checks"]["MC1"][arm], "05:00"))
            unsure = timer_answers(arm, False, 0, [1, 0, 1, 1, 0, 1], args)
            self.assertEqual(unsure, ("Cannot tell", "Cannot remember"))
            wrong = timer_answers(arm, True, 0, [1, 1, 1, 1, 1, 0], args)
            self.assertNotEqual(wrong[0], valid[0])
            self.assertEqual(wrong[1], earlier)

    def test_missing_scope_and_check_failures(self):
        rows, _ = generate("null", 25, 6)
        fixed = [dict(row, **{item: "4" for item in RATINGS}) for row in rows]
        fixed[0].update(FOMO2="", MC1="Cannot tell", MC2="")
        self.assertIsNone(score(fixed[0], "FOMO"))
        self.assertEqual(score(fixed[0], "IBU"), 4)
        self.assertEqual(score(fixed[0], "CR"), 4)
        result = analyze(fixed, 74, 10)
        self.assertEqual(result["H2_primary_IBU"]["A"]["n"], 6)
        self.assertEqual(result["H1_secondary_FOMO"]["A"]["n"], 5)
        self.assertEqual(result["H3_exploratory"]["n_A"], 5)


class AnalysisTests(unittest.TestCase):
    def test_welch_against_df_two_closed_form(self):
        result = welch([1, 3], [3, 5])
        self.assertEqual(result["df"], 2)
        self.assertEqual(result["B_minus_A"], 2)
        self.assertAlmostEqual(result["t"], math.sqrt(2), places=12)
        self.assertAlmostEqual(result["p_two_sided"], 1 - 1 / math.sqrt(2), places=12)
        self.assertAlmostEqual(result["hedges_g"], math.sqrt(2 / math.pi), places=12)
        self.assertAlmostEqual(t_critical(2), 4.30265272975, places=8)
        self.assertAlmostEqual(result["ci95"][0], 2 - math.sqrt(2) * 4.30265272975, places=8)
        self.assertAlmostEqual(result["ci95"][1], 2 + math.sqrt(2) * 4.30265272975, places=8)
        self.assertAlmostEqual(welch([3, 5], [1, 3])["hedges_g"], -result["hedges_g"])
        self.assertEqual(welch([1, 1], [2, 2])["status"], "zero_standard_error")
        self.assertEqual(welch([1, 1], [2, 4])["status"], "estimated")
        self.assertIsNone(welch([], [2, 2])["B_minus_A"])
        self.assertIsNone(welch([2], [2, 4])["p_two_sided"])

    def test_indirect_and_bootstrap_failures(self):
        self.assertEqual(indirect([(1, 2), (3, 4)], [(3, 3), (5, 5)]),
                         dict(a=2, b=1, product=2))
        self.assertIsNone(indirect([(1, 2), (1, 4)], [(3, 3), (3, 5)]))
        rows, _ = generate("null", 9, 2)
        for row, (fomo, urge) in zip(rows, ((1, 2), (3, 4), (3, 3), (5, 5)), strict=True):
            for key, value in (("FOMO", fomo), ("IBU", urge)):
                row.update({item: str(value) for item in BLOCKS[key]})
        groups = {"A": rows[:2], "B": rows[2:]}
        result = h3(groups, 42, 500)
        self.assertEqual(result, h3(groups, 42, 500))
        self.assertEqual(result["estimate"]["product"], 2)
        self.assertEqual(result["attempted_draws"], 500)
        self.assertGreater(result["failed_draws"], 0)
        self.assertLess(result["failed_draws"], 500)
        self.assertLessEqual(result["ci95"][0], 2)
        self.assertGreaterEqual(result["ci95"][1], 2)

    def test_historical_scoring_regression(self):
        rows = read_rows(ROOT / "legacy" / "synthetic_v2_outcomes.csv")
        self.assertEqual(Counter(row["assigned_arm"] for row in rows), {"A": 26, "B": 25})
        self.assertEqual({row["data_status"] for row in rows}, {HISTORICAL})
        report = analyze(rows, 74, 100)
        h1, h2 = report["H1_secondary_FOMO"], report["H2_primary_IBU"]
        self.assertEqual((h1["A"]["n"], h1["B"]["n"]), (20, 25))
        self.assertEqual((h2["A"]["n"], h2["B"]["n"]), (25, 25))
        self.assertAlmostEqual(h1["p_two_sided"], 0.0828, delta=0.00006)
        self.assertAlmostEqual(h2["p_two_sided"], 0.9479, delta=0.00006)
        local = ROOT / "legacy" / "local"
        if all((local / ref["file"]).is_file() for ref in ARCHIVE["workbooks"].values()):
            self.assertEqual(rows, [row for arm, ref in ARCHIVE["workbooks"].items()
                                    for row in project(local / ref["file"], arm)])

    def test_report_totals_and_dependence(self):
        rows, _ = generate("competing", 23, 100)
        report = analyze(rows, 74, 10)
        for arm in report["arms"].values():
            for item, counts in arm["item_counts"].items():
                self.assertEqual(sum(counts.values()), arm["n"], item)
            for block in arm["constructs"].values():
                self.assertEqual(block["n"] + block["missing"], arm["n"])
                self.assertEqual(sum(block["score_histogram"].values()), block["n"])
                self.assertEqual(block["score_histogram"]["1.000000"], block["floor_n"])
                self.assertEqual(block["score_histogram"]["7.000000"], block["ceiling_n"])
                self.assertIsNotNone(block["alpha"])
            for pair in arm["between_constructs"].values():
                self.assertGreater(pair["n"], 0)
                self.assertTrue(-1 <= pair["pearson_r"] <= 1)
            for options in arm["categorical"].values():
                self.assertEqual(sum(options["counts"].values()), arm["n"])
                self.assertEqual(options["available"] + options["counts"][""], arm["n"])


class ScenarioTests(unittest.TestCase):
    def test_reproduces_and_uses_balanced_independent_arm_streams(self):
        self.assertEqual(generate("null", 17, 50), generate("null", 17, 50))
        self.assertNotEqual(generate("null", 17, 50), generate("null", 18, 50))
        rows, full = generate("null", 17, 50)
        self.assertEqual(Counter(row["assigned_arm"] for row in rows), {"A": 50, "B": 50})
        self.assertEqual({row["data_status"] for row in rows}, {GENERATED})
        self.assertTrue(all(tuple(row) == FIELDS for row in rows))
        self.assertGreater(len({tuple(row[key] for key in RATINGS) for row in full}), 50)
        self.assertTrue(any("" in tuple(row[key] for key in RATINGS) for row in rows))
        with self.assertRaises(ValueError):
            generate("null", 17, 0)

    def test_scenario_directions_under_shared_draws(self):
        n = 400
        _, reference = generate("null", 11, n)
        for name in ("positive", "negative", "competing", "decoupled", "missingness_stress"):
            with self.subTest(name=name):
                _, alt = generate(name, 11, n)
                outcome = ("FOMO", "IBU", "CR")
                self.assertEqual([tuple(score(row, k) for k in outcome) for row in alt[:n]],
                                 [tuple(score(row, k) for k in outcome) for row in reference[:n]])
                shifts = {k: [score(b, k) - score(a, k) for a, b in zip(reference[n:], alt[n:])]
                          for k in outcome}
                expected = {"positive": (1, 1, -1), "negative": (-1, -1, -1),
                            "decoupled": (0, 0, -1), "missingness_stress": (0, 0, 0)}
                if name in expected:
                    for key, sign in zip(outcome, expected[name]):
                        self.assertTrue(all(change * sign >= 0 for change in shifts[key]))
                        self.assertEqual(any(shifts[key]), sign != 0)
                if name == "competing":
                    self.assertLess(min(shifts["IBU"]), 0)
                    self.assertGreater(max(shifts["IBU"]), 0)
                if name == "decoupled":
                    self.assertLess(sum(row["CHECKOUT"].startswith("Continue") for row in alt[n:]),
                                    sum(row["CHECKOUT"].startswith("Continue") for row in reference[n:]))

    def test_missingness_stress_keeps_unmasked_outcomes(self):
        n = 600
        obs, full = generate("missingness_stress", 15, n)
        ref, unmasked = generate("null", 15, n)
        for row, original in zip(full, unmasked):
            self.assertEqual({k: row[k] for k in ITEMS}, {k: original[k] for k in ITEMS})
        alt, baseline = trial_metrics(obs, full), trial_metrics(ref, unmasked)
        self.assertLess(alt["ibu_complete"], baseline["ibu_complete"])
        self.assertLess(alt["ibu_masking_shift"], baseline["ibu_masking_shift"])

    def test_latin_hypercube_covers_strata(self):
        size = 24
        matrix = profiles(18, size)
        self.assertEqual(matrix, profiles(18, size))
        self.assertNotEqual(matrix, profiles(19, size))
        for name, (lo, hi) in CONFIG["sensitivity"].items():
            levels = {int(size * (row[name] - lo) / (hi - lo)) for row in matrix}
            self.assertEqual(levels, set(range(size)), name)

    def test_archived_example_manifest_matches_saved_files(self):
        import json
        directory = ROOT / "example"
        if not directory.exists():
            self.skipTest("Example batch has not been generated")
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        for name, expected in manifest["source_sha256"].items():
            self.assertEqual(digest(ROOT / name), expected, name)
        for name, expected in manifest["output_sha256"].items():
            self.assertEqual(digest(directory / name), expected, name)
        self.assertEqual(len(read_rows(directory / "synthetic_responses.csv")), manifest["sample_rows"])
        with (directory / "sensitivity_summary.csv").open(encoding="utf-8", newline="") as stream:
            sensitivity = list(csv.DictReader(stream))
        self.assertEqual(len(sensitivity), CONFIG["runtime"]["sensitivity_profiles"] * len(CONFIG["scenarios"]))
        self.assertTrue(all(row["data_status"] == "SYNTHETIC_SENSITIVITY_SUMMARY" for row in sensitivity))


if __name__ == "__main__":
    unittest.main()
