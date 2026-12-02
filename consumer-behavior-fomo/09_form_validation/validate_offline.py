"""Offline fixture checks. No network, live input, or inferential statistics."""
import csv
import io
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
YES = "Yes — continue to the shopping questions"
NO = "No — end the questionnaire here"
GROUPS = {"FOMO": 4, "IBU": 3, "CR": 4}
FIELDS = "CONSENT E1 E2 E3 E4 AGE GENDER RESIDENCE ORIGIN EDUCATION PURCHASE_FREQUENCY CODE GATE".split()
ALIASES = "consent enrolled age18 english recent_purchase age gender residence nationality education purchase_frequency mock_participation_code combined_confirmation".split()
CHOICES = {"CONTINUE": "Continue to simulated checkout", "LEAVE": "Leave the offer",
           "CONTINUED": "Continued counting down in line with elapsed time",
           "MORE_TIME": "Appeared to restart / show more time than expected",
           "CANNOT_TELL": "Cannot tell", "CANNOT_REMEMBER": "Cannot remember"}


def fixtures():
    for path in sorted(ROOT.glob("*/synthetic*.csv")):
        with path.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["data_status"] != "SYNTHETIC_TEST_DATA" or None in row:
                    raise ValueError("Unexpected fixture row")
                for key, alias in zip(FIELDS, ALIASES):
                    row.setdefault(key, row.get(alias, ""))
                if "mock_id" in row:  # Original fixtures have no participation codes.
                    row["CODE"] = "OFFLINE-" + row["mock_id"]
                row["GATE"] = {"Yes": YES, "No": NO}[row["GATE"]]
                for key in ("CHECKOUT", "MC1", "MC2"):
                    value = row.get(key, row.get(key.lower(), ""))
                    row[key] = CHOICES.get(value, value)
                yield row


def index(letter):
    n = 0
    for ch in letter:
        n = n * 26 + ord(ch) - 64
    return n - 1


def schema(arm):
    column = {"A": 2, "B": 3}[arm]
    rows = [line.strip("| ").split(" | ") for line in
            (HERE / "response_column_mapping.md").read_text().splitlines()
            if line.startswith("| ")][1:]
    headers = [""] * {"A": 124, "B": 43}[arm]
    candidates = {}
    for row in rows:
        variable, title = row[:2]
        positions = [index(i) for i in row[column].split(", ")]
        for pos in positions:
            if headers[pos]:
                raise ValueError("Overlapping positions")
            headers[pos] = title
        candidates[variable] = positions
    if not all(headers):
        raise ValueError("Unmapped column")
    return headers, candidates


def extract(headers, cells, expected, candidates, binding):
    if headers != expected or len(cells) != len(expected) or set(binding) != set(candidates):
        raise ValueError("Unverified schema or incomplete binding")
    for key, positions in candidates.items():
        chosen = binding[key]
        if chosen not in positions or any(cells[p] for p in positions if p != chosen):
            raise ValueError("Ambiguous item version")
    return {key: cells[pos] for key, pos in binding.items()}


def score(record, prefix):
    values = [record.get(f"{prefix}{i}", "") for i in range(1, GROUPS[prefix] + 1)]
    if any(value and value not in list("1234567") for value in values):
        raise ValueError("Invalid rating")
    return mean(map(int, values)) if all(values) else None


def eligible(row):
    return all(row.get(k) == "Yes" for k in FIELDS[:5]) and row.get("GATE") == YES


def reconcile(code, arm, issued, frequency):
    return bool(code and issued.get(code) == arm and frequency[code] == 1)


class Validation(unittest.TestCase):
    def test_csv_roundtrips(self):
        records = list(fixtures())
        self.assertEqual(len(records), 38)
        for row in records:
            arm = row["assigned_arm"]
            headers, candidates = schema(arm)
            for occurrence in (0, -1):  # Two hypothetical bindings. Neither is a live mapping.
                binding = {k: p[occurrence] for k, p in candidates.items()}
                cells = [""] * len(headers)
                for key, pos in binding.items():
                    cells[pos] = row.get(key, "")
                stream = io.StringIO(newline="")
                csv.writer(stream).writerows([headers, cells])
                stream.seek(0)
                mapped = extract(*csv.reader(stream), headers, candidates, binding)
                self.assertEqual(mapped, {key: row.get(key, "") for key in binding})
                for prefix in GROUPS:
                    self.assertEqual(score(row, prefix), score(mapped, prefix))
        first = records[0]
        self.assertEqual(score(first, "FOMO"), 6.25)
        self.assertAlmostEqual(score(first, "IBU"), 19 / 3)
        partial = next(r for r in records if r.get("mock_id") == "SYN-14")
        self.assertIsNone(score(partial, "FOMO"))
        self.assertIsNotNone(score(partial, "IBU"))
        self.assertEqual(sum(map(eligible, records)), 36)

    def test_scores(self):
        row = {"IBU1": "1", "IBU2": "4", "IBU3": "7"}
        self.assertEqual(score(row, "IBU"), 4)
        self.assertIsNone(score({}, "IBU"))
        for invalid in ("0", "8", "2.5", "agree", "12"):
            with self.assertRaises(ValueError):
                score(dict(row, IBU2=invalid), "IBU")

    def test_screening(self):
        for *answers, gate in product(("Yes", "No", ""), repeat=6):
            row = dict(zip(FIELDS[:5], answers), GATE={"Yes": YES, "No": NO, "": ""}[gate])
            self.assertEqual(eligible(row), answers == ["Yes"] * 5 and gate == "Yes")

    def test_linkage(self):
        issued = {"OFFLINE-ONE": "A", "OFFLINE-TWO": "B"}
        counts = Counter(["OFFLINE-ONE", "OFFLINE-TWO", "OFFLINE-TWO"])
        for code, arm, expected in [("OFFLINE-ONE", "A", True), ("OFFLINE-ONE", "B", False),
                                   ("OFFLINE-TWO", "B", False), ("", "B", False),
                                   ("OFFLINE-UNKNOWN", "A", False)]:
            self.assertEqual(reconcile(code, arm, issued, counts), expected)

    def test_export_failures(self):
        for arm in "AB":
            headers, candidates = schema(arm)
            cells = [""] * len(headers)
            binding = {k: p[0] for k, p in candidates.items()}
            for observed, row, positions in [(headers[::-1], cells, binding),
                                             (headers, cells[:-1], binding), (headers, cells, {})]:
                with self.assertRaises(ValueError):
                    extract(observed, row, headers, candidates, positions)
            cells[candidates["IBU1"][-1]] = "7"
            with self.assertRaises(ValueError):
                extract(headers, cells, headers, candidates, binding)


if __name__ == "__main__":
    unittest.main(verbosity=2)
