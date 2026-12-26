"""離線測試。執行 python -m pip install playwright 和 python -m playwright install chromium，
建置教材後執行 python web_test.py。若已安裝 Chrome，可加 --chrome 指定執行檔。
"""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SIZES = [(1360, 900), (1280, 800), (1024, 768), (980, 640),
         (820, 700), (768, 1024), (390, 844), (320, 700)]


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def run(browser):
    slides = load("lesson/pages.json")
    outline = load("lesson/outline.json")
    wiki = {x["id"]: x for x in load("wiki/pages.json")["pages"]}
    parts = {x["id"]: x for f in (ROOT / "raw").glob("D*.json") for x in load(f)["parts"]}
    require(len(slides) == len(outline) == 12 and len(wiki) == 8 and len(parts) == 27, "教材數量")
    deck = (ROOT / "deck.html").as_uri()
    home = (ROOT / "index.html").as_uri()
    page = browser.new_page(locale="zh-TW")
    page.set_default_timeout(3500)
    errors = []
    page.on("pageerror", lambda e: errors.append(e.name))
    page.goto(deck)
    page.evaluate("document.fonts.ready")

    def at(n):
        page.locator(f'#pager a[aria-current="page"][href="#p{n}"]').wait_for(state="attached")
        require(page.text_content("#stage h1") == slides[n - 1]["title"], f"P{n} 標題")

    def visit(n):
        page.goto(f"{deck}#p{n}")
        at(n)

    overflow = []
    for width, height in SIZES:
        page.set_viewport_size({"width": width, "height": height})
        for n in range(1, 13):
            visit(n)
            if n == 10:
                page.check('#quiz input[value="0"]')
                page.click("#check")
                require(page.inner_text("#result") == slides[9]["quiz"]["fail"], "漏選")
            bad = page.evaluate("""() => {
                const items = document.querySelectorAll('html,.slide,.intro,.content,.note,footer,.source,article');
                return [...items].filter(e => e.scrollWidth > e.clientWidth + (e === document.documentElement ? 0 : 1))
                    .map(e => e.className || e.tagName)
            }""")
            if bad:
                overflow.append([width, height, n, bad])
    require(not overflow, f"水平溢出 {overflow}")

    page.set_viewport_size({"width": 1360, "height": 900})
    page.click("#next")
    at(1)
    for key, n in [("ArrowRight", 2), ("ArrowLeft", 1), ("PageDown", 2),
                   ("PageUp", 1), ("End", 12), ("Home", 1)]:
        page.keyboard.press(key)
        at(n)
    page.click("#next")
    page.click("#prev")
    at(1)
    page.click('#pager a[href="#p10"]')
    at(10)
    q = slides[9]["quiz"]
    require(q["correct"] == [0, 1] and q["options"][:2] == ["覆核尺寸", "複判外觀"], "正解")
    page.click("#check")
    require("請先勾選" in page.inner_text("#result"), "未勾選")
    for i, outcome in [(0, "fail"), (1, "success"), (2, "fail")]:
        page.check(f'#quiz input[value="{i}"]')
        page.click("#check")
        require(page.inner_text("#result") == q[outcome], f"核對選項 {i}")
    page.click("#retry")
    require(not page.locator("#quiz :checked").count() and not page.inner_text("#result"), "重新練習")

    links = 0
    origins = {}
    for n, (_, _, keys) in enumerate(outline, 1):
        for i, key in enumerate(keys.split()):
            visit(n)
            loc = page.locator("footer .source a")
            require(loc.count() == len(keys.split()), f"P{n} 引用數")
            ref = loc.nth(i)
            require(ref.get_attribute("href") == "index.html#" + key
                    and ref.get_attribute("title") == wiki[key]["title"], f"P{n} 引用 {key}")
            ref.click()
            page.wait_for_url(home + "#" + key)
            require(page.text_content(".arthead h1") == wiki[key]["title"], f"條目 {key}")
            links += 1
            for section in wiki[key]["sections"]:
                for part in section["refs"]:
                    origins.setdefault(part, key)
    require(links == 28 and origins.keys() == parts.keys(), "引用涵蓋範圍")

    page.goto(home)
    page.fill("#q", "R04")
    page.locator('#shelf a[href="#K03"]').click()
    page.locator('.arthead').wait_for()
    page.click('.crumb a')
    page.fill("#q", "找不到的樣本XYZ999")
    require("找不到" in page.inner_text("#shelf") and not page.locator("#shelf a").count(), "查無結果")
    page.click("#clear")
    require(not page.input_value("#q") and page.locator("#shelf a").count() == 14, "清除搜尋")
    for part, key in origins.items():
        page.goto(home + "#" + key)
        page.locator(f'.box a[href="#{part}"]').first.click()
        page.locator(f"#{part}.highlight").wait_for()
        require(page.locator(".highlight").count() == 1 and
                page.text_content(f"#{part} h3") == parts[part]["locator"], f"原文定位 {part}")
    page.goto((ROOT / "report.html").as_uri())
    require(page.locator("#rows tr").count() == 11 and page.locator("#negative tr").count() == 6, "報表列數")
    for w, h in SIZES:
        page.set_viewport_size(dict(width=w, height=h))
        for key, groups, problems in [("first", 7, 2), ("middle", 10, 1), ("second", 11, 0)]:
            page.click(f'button[data-view="{key}"]')
            require(page.inner_text("#match .stat") == f"{groups} 組，{problems} 組衝突", "報表分組")
            require(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "報表有水平溢出")
    page.click('#output a[href="#D08-05"]' if page.locator('#output a[href="#D08-05"]').count() else '#output a[href="index.html#D08-05"]')
    page.locator('#D08-05.highlight').wait_for()
    require(not errors, f"瀏覽器錯誤 {errors}")
    return dict(passed=True, chromium=browser.version, slides=len(slides),
                viewports=[f"{w}x{h}" for w, h in SIZES], layouts=len(slides)*len(SIZES),
                horizontal_overflow=overflow, wiki_links=links, highlighted_sources=len(origins),
                navigation="方向鍵、PageUp、PageDown、Home、End、前後頁、頁碼與回首頁",
                quiz="未選、漏選、答對、多選、重試清空", search="R04、查無結果、清除",
                report="三種分組、11 筆量測、6 項錯誤測試、8 種寬度與回查 D08-05", page_errors=len(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="檢查簡報與 Wiki")
    parser.add_argument("--chrome", help="Chrome 或 Chromium 執行檔")
    args = parser.parse_args()
    output = ROOT / "checks/browser.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text('{"passed": false}\n', encoding="utf-8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome, args=["--disable-gpu"])
        report = run(browser)
        browser.close()
    text = json.dumps(report, ensure_ascii=False, indent=2)
    output.write_text(text + "\n", encoding="utf-8")
    print(text)
