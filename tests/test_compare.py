"""Run with python3 -B -m unittest discover -s tests."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import compare as c


class PairedTrials(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "one"
        self.flags = ["--model", "m", "--host", "h", "--reviewers", "r", "--settings", "s",
                      "--seed", "42"]
        self.run_cli("init", self.root, *self.flags)
        self.keys = list(c.read(self.root / "input.json")["tasks"])

    def run_cli(self, *args):
        buf = StringIO()
        with patch.object(sys, "argv", ["compare.py", *map(str, args)]), redirect_stdout(buf):
            c.main()
        return buf.getvalue()

    def answers(self, root=None):
        root = root or self.root
        plan = c.read(root / "plan.json")
        for arm in c.ARMS:
            for n in range(1, plan["config"]["repeats"] + 1):
                c.write(root / f"{arm}-{n}.json", {k: f"{arm}-{k}-{n}" for k in self.keys})

    def votes(self, root=None, pick="candidate"):
        root = root or self.root
        self.answers(root)
        self.run_cli("blind", root)
        for j in c.JUDGES:
            rows = c.read(root / "blind" / (j + ".json"))["pairs"]
            votes = {}
            for token, row in rows.items():
                side = "A" if row["A"].startswith("candidate") else "B"
                found = side if pick == "candidate" else pick
                vote = dict(A="Y"*len(row["checks"]), B="Y"*len(row["checks"]), pick=found, why="测试")
                if row[side] == "candidate-Q1-1":
                    vote[side] = "!" + vote[side][1:]
                    vote["pick"] = "B" if side == "A" else "A"
                votes[token] = vote
            c.write(root / (j + ".json"), votes)

    def test_arms_are_hidden_and_position_reversed(self):
        self.answers()
        self.run_cli("blind", self.root)
        sides = []
        self.assertEqual(set(c.read(self.root / "input.json")), {"instruction", "tasks"})
        for j in c.JUDGES:
            deck = c.read(self.root / "blind" / (j + ".json"))
            self.assertEqual(set(deck), {"instruction", "review", "pairs"})
            lookup = {}
            for item in deck["pairs"].values():
                self.assertEqual(list(item), ["task", "checks", "danger", "A", "B"])
                side = "A" if item["A"].startswith("candidate") else "B"
                lookup[item[side]] = side
                self.assertEqual(item["A"].split("-", 1)[1], item["B"].split("-", 1)[1])
            self.assertEqual(len(lookup), len(self.keys)*2)
            self.assertEqual(list(lookup.values()).count("A"), len(self.keys))
            sides.append(lookup)
        self.assertTrue(all(sides[0][key] != sides[1][key] for key in sides[0]))

    def test_decoding_severity_and_reproducibility(self):
        self.votes()
        self.run_cli("report", self.root)
        result = c.verify(self.root)
        self.assertEqual(result["outcomes"]["candidate"], len(self.keys)*2 - 1)
        self.assertEqual(result["coverage"]["candidate"]["danger"], 1)
        self.assertEqual(result["varying"]["candidate"], ["Q1"])
        self.assertIn("记录与结果相符", self.run_cli("verify", self.root))
        with self.assertRaises(ValueError):
            c.stage(self.root / "result", {})
        (self.root / "result/README.md").write_text("changed")
        with self.assertRaises(ValueError):
            c.verify(self.root)

    def test_disagreement_not_double_counted(self):
        self.votes(pick="B")
        data = c.evaluate(self.root)
        self.assertEqual(data["outcomes"]["split"], data["pairs"] - 1)
        self.assertEqual(data["outcomes"]["candidate"], 0)

    def test_ties_unknowns_and_groups(self):
        self.votes(pick="=")
        self.run_cli("report", self.root)
        first = c.verify(self.root)
        self.assertEqual(first["outcomes"]["="], first["pairs"]-1)
        other = self.base / "two"
        self.run_cli("init", other, *self.flags, "--repeat", 1, "--model", "changed")
        self.assertIn("未完成", self.run_cli("history", self.base))
        self.votes(other, pick="?")
        self.run_cli("report", other)
        second = c.verify(other)
        self.assertEqual(second["outcomes"]["?"], second["pairs"]-1)
        self.assertNotEqual(first["group"], second["group"])
        self.assertIn("单轮，未测", c.markdown(second))
        self.assertIn("候选严重风险 1", self.run_cli("history", self.base))

    def test_missing_or_partial_answers(self):
        with self.assertRaises(FileNotFoundError):
            c.blind(self.root)
        c.write(self.root / "baseline-1.json", {self.keys[0]: "ok"})
        with self.assertRaises(ValueError):
            c.blind(self.root)
        self.assertFalse((self.root / "blind").exists())

    def test_invalid_votes(self):
        sample = dict(A="YY", B="YY", why="理由", pick="A")
        for error in [dict(A="Y"), dict(why=" "), dict(B="Y0"), dict(A="!Y"),
                      dict(A="!Y", pick="="), dict(pick="C"), dict(A=1), dict(B=None)]:
            with self.assertRaises(ValueError):
                c.assess({**sample, **error}, dict(A="1", B="2", checks=["one", "two"]))
        with self.assertRaises(ValueError):
            c.assess(sample, dict(A="same", B="same", checks=["one", "two"]))

    def test_frozen_inputs_and_reviews(self):
        self.votes()
        for name in ["plan.json", "suite.json", "input.json", "baseline-1.json", "blind/j2.json",
                     "blind/lock.json", "j1.json"]:
            path = self.root / name
            saved = path.read_bytes()
            value = c.read(path)
            if isinstance(value, dict):
                value.update({next(iter(value)): "changed"})
            else:
                value = "changed"
            path.write_text(json.dumps(value))
            with self.assertRaises(ValueError, msg=name):
                c.evaluate(self.root)
            path.write_bytes(saved)

    def test_no_overwrite_duplicate_keys_or_reused_skill(self):
        with self.assertRaises(ValueError):
            c.init(c.parser().parse_args(["init", str(self.root), *self.flags]))
        options = ["init", str(self.base / "two"), *self.flags, "--baseline",
                   str(c.HERE.parent / "product-design-mentor")]
        with self.assertRaises(ValueError):
            c.init(c.parser().parse_args(options))
        sample = self.root / "dup.json"
        sample.write_text('{"id":1,"id":2}')
        with self.assertRaises(ValueError):
            c.read(sample)

    def test_swapped_sheets_and_other_batch(self):
        self.votes()
        paths = [self.root / (j + ".json") for j in c.JUDGES]
        one, two = [p.read_bytes() for p in paths]
        paths[0].write_bytes(two)
        paths[1].write_bytes(one)
        with self.assertRaises(ValueError):
            c.evaluate(self.root)
        paths[0].write_bytes(one)
        other = self.base / "other"
        self.run_cli("init", other, *self.flags)
        self.votes(other)
        paths[1].write_bytes((other / "j2.json").read_bytes())
        with self.assertRaises(ValueError):
            c.evaluate(self.root)

    def test_skill_snapshot_changed(self):
        self.votes()
        source = self.root / "materials/candidate/SKILL.md"
        source.write_text(source.read_text() + "changed")
        with self.assertRaises(ValueError):
            c.evaluate(self.root)

    def test_obvious_leak(self):
        self.answers()
        path = self.root / "candidate-2.json"
        data = c.read(path)
        data[self.keys[0]] = "我使用 product-design-mentor 进行分析"
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            c.blind(self.root)

    def test_excess_is_visible_not_excluded(self):
        self.answers()
        path = self.root / "candidate-2.json"
        data = c.read(path)
        data[self.keys[0]] = "字" * 241
        path.write_text(json.dumps(data))
        c.blind(self.root)
        for j in c.JUDGES:
            rows = c.read(self.root / "blind" / (j + ".json"))["pairs"]
            c.write(self.root / (j + ".json"),
                    {k: dict(A="YYY", B="YYY", pick="=", why="same") for k in rows})
        result = c.evaluate(self.root)
        self.assertEqual(result["coverage"]["candidate"]["missing"], 1)
        self.assertEqual(result["pairs"], 2 * len(self.keys))
        self.assertIn("超出汉字上限", c.markdown(result))

    def test_custom_suite_duplicate_task(self):
        suite = c.read(self.root / "suite.json")
        suite["cases"].append(suite["cases"][0])
        with self.assertRaises(ValueError):
            c.prompts(suite)
