"""核對 data/cases 內的案例，產生網頁共用的 assets/cases.js。"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parent
FIELDS = ("id", "title", "scene", "context", "event", "text", "candidates",
          "preference", "preferenceQuote", "prompt", "nextStep")
SCENES = ("生活", "學習", "工作")
EMOTIONS = ("喜悅", "悲傷", "生氣", "擔憂", "挫折", "驚訝", "中性")
PREFERENCES = ("listen", "plan", "space", "check", "unknown")


def no_duplicates(pairs):
    """讀 JSON 時就攔下重複的欄位，避免後面的值蓋掉前面的值。"""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"欄位「{key}」重複，請只保留一份。")
        result[key] = value
    return result


def check_keys(item, required, label):
    if not isinstance(item, dict):
        raise ValueError(f"{label}應為 JSON 物件。")
    missing = set(required) - item.keys()
    extra = item.keys() - set(required)
    if missing:
        raise ValueError(f"{label}缺少欄位 {'、'.join(sorted(missing))}。")
    if extra:
        raise ValueError(f"{label}有多餘欄位 {'、'.join(sorted(extra))}。")


def check_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} 必須填入文字，不能留白。")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"{label} 含有無法轉為 UTF-8 的字元。") from exc


def check_quote(value, text, label):
    check_text(value, label)
    if value not in text:
        raise ValueError(f"{label} 必須逐字摘自 text，請核對文字與標點。")


def validate(case):
    check_keys(case, FIELDS, "案例")
    for key in FIELDS:
        if key not in ("candidates", "preferenceQuote", "prompt"):
            check_text(case[key], key)
    if not re.fullmatch(r"E[0-9]{3}", case["id"]) or case["id"] == "E000":
        raise ValueError("id 請使用 E001 到 E999。")
    if len(case["title"]) > 24:
        raise ValueError("title 最多 24 個字，包含標點。")
    if case["scene"] not in SCENES:
        raise ValueError("scene 請選生活、學習或工作。")

    candidates = case["candidates"]
    if not isinstance(candidates, list):
        raise ValueError("candidates 請使用陣列，線索不足時填 []。")
    seen = set()
    for index, candidate in enumerate(candidates):
        label = f"candidates[{index}]"
        check_keys(candidate, ("emotion", "source", "quote"), label)
        emotion = candidate["emotion"]
        if emotion not in EMOTIONS:
            raise ValueError(f"{label}.emotion 請從 {'、'.join(EMOTIONS)} 選一項。")
        if emotion in seen:
            raise ValueError(f"{label} 重複列出「{emotion}」。")
        seen.add(emotion)
        if candidate["source"] not in ("自述", "模型推測"):
            raise ValueError(f"{label}.source 請填自述或模型推測。")
        check_quote(candidate["quote"], case["text"], label + ".quote")
    if "中性" in seen and len(seen) > 1:
        raise ValueError("中性不能與其他情緒並列。")

    preference = case["preference"]
    if preference not in PREFERENCES:
        raise ValueError(f"preference 請使用 {'、'.join(PREFERENCES)} 其中一項。")
    if not candidates and preference not in ("unknown", "space"):
        raise ValueError("沒有情緒候選時，preference 只能填 unknown 或 space。")
    if preference == "space":
        if case["prompt"] != "":
            raise ValueError('對方想先停下來時請勿追問，prompt 請填空字串 ""。')
    else:
        check_text(case["prompt"], "prompt")
    if preference == "unknown":
        if case["preferenceQuote"] != "":
            raise ValueError('偏好未確認時，preferenceQuote 請填空字串 ""。')
    else:
        check_quote(case["preferenceQuote"], case["text"], "preferenceQuote")


def read_cases(folder):
    paths = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".json") if folder.is_dir() else []
    if not paths:
        raise ValueError("找不到案例，請先建立 data/cases/E001.json。")
    cases, ids, titles = [], set(), set()
    for index, path in enumerate(paths, start=1):
        try:
            case = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_duplicates)
            validate(case)
            cid = case["id"]
            title = unicodedata.normalize("NFC", case["title"].strip())
            if cid in ids:
                raise ValueError(f"編號 {cid} 重複。")
            if path.name != cid + ".json":
                raise ValueError(f"檔名應為 {cid}.json，請核對 id。")
            if cid != f"E{index:03d}":
                raise ValueError(f"編號必須連續，請先確認 E{index:03d}.json。")
            if title in titles:
                raise ValueError(f"標題「{title}」重複，請另取標題。")
            ids.add(cid)
            titles.add(title)
            cases.append(case)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name} 第 {exc.lineno} 行第 {exc.colno} 個字附近的 JSON 格式有誤。") from exc
        except UnicodeDecodeError as exc:
            raise ValueError(f"{path.name} 請另存為 UTF-8。") from exc
        except ValueError as exc:
            raise ValueError(f"{path.name}　{exc}") from exc
    return cases


def render(cases):
    # 跳脫 HTML 特殊字元。網頁顯示資料時仍需使用純文字或轉義。
    data = json.dumps(cases, ensure_ascii=False, indent=2, sort_keys=True)
    for char in "<>&\u2028\u2029":
        data = data.replace(char, f"\\u{ord(char):04x}")
    return ("window.CASES = " + data + ";\n").encode("utf-8")


def build(root=ROOT, check=False):
    """先驗證所有案例。check=True 只比對，完全不寫入。"""
    cases = read_cases(root / "data" / "cases")
    result = render(cases)
    target = root / "assets" / "cases.js"
    if check:
        if not target.is_file() or target.read_bytes() != result:
            raise ValueError("assets/cases.js 缺少或與案例不同，請先執行 python build.py。")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        # 在同一資料夾寫完再換檔，避免網頁讀到不完整的資料。
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            temp = Path(tmp.name)
        try:
            temp.write_bytes(result)
            temp.chmod(0o644)
            os.replace(temp, target)
        finally:
            temp.unlink(missing_ok=True)
    return len(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只檢查內容，不寫入檔案")
    args = parser.parse_args()
    try:
        count = build(check=args.check)
    except (ValueError, OSError) as exc:
        print(f"檢查未通過　{exc}", file=sys.stderr)
        return 1
    result = "與網頁資料一致" if args.check else "已更新 assets/cases.js"
    print(f"{count} 筆案例檢查通過，{result}。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
