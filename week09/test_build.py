"""只在暫存資料夾測試，不變更網站的案例及產出檔。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
import build


def example(number=1):
    return {
        "id": f"E{number:03d}", "title": f"模擬案例 {number}", "scene": "學習",
        "context": "同學討論報告時程。", "event": "交件日提前",
        "text": "交件提前了，我好擔心。可以聽我說嗎？",
        "candidates": [{"emotion": "擔憂", "source": "自述", "quote": "我好擔心"}],
        "preference": "listen", "preferenceQuote": "可以聽我說嗎？",
        "prompt": "想先說說最在意的部分嗎？", "nextStep": "先聽完對方的想法。"
    }


class BuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "data" / "cases"
        self.folder.mkdir(parents=True)
        self.output = self.root / "assets" / "cases.js"
        self.a = example()
        self.b = example(2)
        self.write(self.a)

    def write(self, case, name=None):
        path = self.folder / (name or case["id"] + ".json")
        path.write_text(json.dumps(case, ensure_ascii=False), encoding="utf-8")

    def bad(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            build.build(self.root)

    def test_cli_from_other_folder(self):
        path = self.root / "build.py"
        shutil.copyfile(build.__file__, path)
        for args in ([], ["--check"]):
            subprocess.run([sys.executable, str(path), *args], cwd=self.folder,
                           check=True, capture_output=True)
        self.assertTrue(self.output.is_file())

    def test_append_and_repeat(self):
        build.build(self.root)
        self.write(self.b)
        with self.assertRaisesRegex(ValueError, "cases.js"):
            build.build(self.root, check=True)
        self.assertEqual(build.build(self.root), 2)
        first = self.output.read_bytes()
        self.write(dict(reversed(list(self.b.items()))))
        build.build(self.root)
        self.assertEqual(first, self.output.read_bytes())
        self.assertEqual(build.build(self.root, check=True), 2)

    def test_exact_output_and_safe_text(self):
        self.a["context"] = '標點 " </script><script>alert(1)</script> & \u2028\u2029'
        self.write(self.a)
        build.build(self.root)
        js = self.output.read_bytes().decode("utf-8")
        self.assertTrue(js.startswith("window.CASES = ") and js.endswith(";\n"))
        self.assertFalse(any(char in js for char in "<>&\u2028\u2029"))
        self.assertEqual(json.loads(js[len("window.CASES = "):-2]), [self.a])

    def test_check_no_write(self):
        with self.assertRaisesRegex(ValueError, "python build.py"):
            build.build(self.root, check=True)
        self.assertFalse(self.output.parent.exists())
        build.build(self.root)
        self.output.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "cases.js"):
            build.build(self.root, check=True)
        self.assertEqual(self.output.read_bytes(), b"changed")

    def test_broken_json_keeps_prior_data(self):
        build.build(self.root)
        first = self.output.read_bytes()
        (self.folder / "E002.json").write_bytes(b"{")
        self.bad("E002.json.*JSON")
        self.assertEqual(self.output.read_bytes(), first)

    def test_empty_folder(self):
        (self.folder / "E001.json").unlink()
        self.bad("E001.json")

    def test_duplicate_key(self):
        (self.folder / "E001.json").write_bytes(b'{"id":"E001","id":"E001"}')
        self.bad("id.*重複")

    def test_duplicate_id(self):
        self.write(self.a, "E002.json")
        self.bad("編號 E001 重複")

    def test_duplicate_title(self):
        self.write(dict(self.b, title=" " + self.a["title"]))
        self.bad("標題.*重複")

    def test_wrong_name(self):
        self.write(self.b, "E002.JSON")
        self.bad("檔名")

    def test_missing_id(self):
        self.write(example(3))
        self.bad("連續")

    def test_invalid_id(self):
        for cid in ("E000", "E01", "E1000", "E００１"):
            self.write(dict(self.a, id=cid), "E001.json")
            self.bad("E999")

    def test_wrong_fields(self):
        self.write(dict(self.a, score=0.6))
        self.bad("多餘欄位")
        del self.a["context"]
        self.write(self.a)
        self.bad("缺少欄位")

    def test_bad_values(self):
        for key, value in (("title", "標" * 25), ("event", " "), ("text", None),
                           ("scene", "校園"), ("context", 1), ("nextStep", ""),
                           ("prompt", []), ("candidates", {}), ("preference", "other")):
            self.write(dict(self.a, **{key: value}))
            self.bad(key)

    def test_bad_candidate(self):
        for change in ({"quote": ""}, {"quote": "好失望"}, {"source": "猜想"},
                       {"emotion": "焦慮"}, {"emotion": []}, {"extra": 1}):
            self.write(dict(self.a, candidates=[dict(self.a["candidates"][0], **change)]))
            self.bad("candidates")

    def test_duplicate_emotion(self):
        self.write(dict(self.a, candidates=self.a["candidates"] * 2))
        self.bad("重複")

    def test_several_emotions(self):
        self.a["candidates"].append({"emotion": "驚訝", "source": "模型推測", "quote": "交件提前了"})
        self.write(self.a)
        self.assertEqual(build.build(self.root), 1)

    def test_neutral_is_exclusive(self):
        self.a["candidates"].append({"emotion": "中性", "source": "模型推測", "quote": "交件提前了"})
        self.write(self.a)
        self.bad("中性")

    def test_preference_quote(self):
        for key, quote in (("listen", "不存在的引文"), ("unknown", "交件"), ("listen", "")):
            self.write(dict(self.a, preference=key, preferenceQuote=quote))
            self.bad("preferenceQuote")

    def test_ambiguous_case(self):
        self.write(dict(self.a, candidates=[]))
        self.bad("unknown")
        self.write(dict(self.a, candidates=[], text="嗯。", preference="unknown", preferenceQuote=""))
        self.assertEqual(build.build(self.root), 1)

    def test_space_without_emotion(self):
        self.write(dict(self.a, candidates=[], text="算了，先這樣。", preference="space",
                        preferenceQuote="先這樣", prompt=""))
        self.assertEqual(build.build(self.root), 1)

    def test_space_with_emotion(self):
        self.write(dict(self.a, text="我好擔心，但想先停一下。", preference="space",
                        preferenceQuote="先停一下", prompt=""))
        self.assertEqual(build.build(self.root), 1)

    def test_space_no_followup(self):
        for prompt in ("怎麼了？", " ", None):
            self.write(dict(self.a, candidates=[], text="算了，先這樣。", preference="space",
                            preferenceQuote="先這樣", prompt=prompt))
            self.bad("prompt")

    def test_space_requires_evidence(self):
        for quote in ("", "想聊聊"):
            self.write(dict(self.a, candidates=[], text="算了，先這樣。", preference="space",
                            preferenceQuote=quote, prompt=""))
            self.bad("preferenceQuote")

    def test_other_preferences_need_prompt(self):
        for key in ("unknown", "listen", "plan", "check"):
            self.write(dict(self.a, preference=key, prompt="",
                            preferenceQuote="" if key == "unknown" else "可以聽我說嗎？"))
            self.bad("prompt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
