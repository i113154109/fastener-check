"""選用的網頁測試。先安裝 Playwright 和 Chromium，網站本身不需安裝套件。"""
from pathlib import Path
import argparse
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
cases = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data/cases").glob("E*.json"))]
count = len(cases)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--url", default=(ROOT / "index.html").as_uri())
parser.add_argument("--chrome", help="已安裝的 Chromium 執行檔")
parser.add_argument("--pictures", type=Path, help="儲存瀏覽器測試圖片的資料夾")
opts = parser.parse_args()
if opts.pictures:
    opts.pictures.mkdir(exist_ok=True, parents=True)


def check(ok, label):
    if not ok:
        raise AssertionError(label)
    print("通過　" + label, flush=True)


def screenshot(name, full=True):
    if opts.pictures:
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=str(opts.pictures / (name + ".png")), full_page=full)


def go(route):
    page.goto(opts.url + route, wait_until="load", timeout=120000)
    page.wait_for_function("document.querySelector('#main').childElementCount>0")


def read(selector):
    return page.locator(selector).first.inner_text()


def width_ok():
    return page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")


with sync_playwright() as engine:
    browser = engine.chromium.launch(executable_path=opts.chrome, args=["--disable-gpu"])
    page = browser.new_page(viewport={"width":1360, "height":900}, locale="zh-TW")
    page.set_default_timeout(6500)
    page.set_default_navigation_timeout(120000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    go("")
    page.locator(".card").first.wait_for()
    page.evaluate("document.fonts.ready")
    check(page.locator(".card").count() == count and page.evaluate("window.CASES") == cases, "首頁內容與全部 JSON 一致")
    screenshot("home")
    for c in cases:
        sid = c["id"]
        go("#case/" + sid)
        page.wait_for_function("t=>document.querySelector('h1')?.textContent===t", arg=c["title"])
        check(c["text"] in read(".quote") and not page.locator("#reply").count(), sid+" 直接開啟、原句一致、未確認不顯示回覆")
        page.click("#confirm")
        check(page.locator(".node").count() == 5 and bool(read("#reply")), sid+" 確認後有五個查詢節點和回覆")
        if sid == "E001":
            check("自述" in read(".pair") and "模型推測" in read(".pair") and "我在聽" in read("#reply"),"區分自述與推測，預設先聽")
            screenshot("first")
            page.select_option("#pref","plan")
            check(not page.locator("#reply").count(), "切換偏好立即撤下舊回覆")
            page.click("#confirm")
            check(c["nextStep"] in read("#reply") and page.locator(".history li").count()==2,"相同原句改偏好，策略及修正紀錄更新")
            screenshot("change")
            page.click('[data-feel="擔憂"]')
            page.click("#confirm")
            check(read(".node:nth-child(3) b")=="挫折" and "擔憂" in read(".proof:nth-of-type(2)"),"移除推測，仍保留原始判讀")
            page.click('[data-feel="中性"]')
            check(page.locator(".sel").count()==1, "中性與其他情緒互斥")
            page.click("#restore")
            check(page.locator(".sel").count()==2 and not page.locator("#reply").count(),"還原原句設定後仍須再次確認")
        if sid == "E006":
            check(read("#reply")=="好，我們先停在這裡。" and not page.locator("#pref").count() and not page.locator(".warn").count(),"暫停優先，不追問、不提供建議")
            screenshot("pause")
            page.click("#resume")
            check(not page.locator("#reply").count() and page.locator("#pref").count()==1,"只有主動補充後才重新確認")
        if sid == "E007":
            check(read("#reply")==c["prompt"] and "情緒未定" in read(".nodes"),"缺乏線索且未指定偏好時先澄清")
            screenshot("new")
    go("#home")
    page.click('[data-scene="學習"]')
    page.select_option("#emotion","情緒未定")
    page.fill("#key","明天再談")
    check(page.locator(".card").count()==1 and "E007" in read(".card"),"情境、情緒和原句交叉搜尋")
    screenshot("search")
    page.fill("#key","查無此筆案例000")
    page.click("#reset")
    check(page.locator(".card").count()==count, "查無結果可以回到完整清單")
    go("#case/E001")
    check(page.locator(".history li").count()==3 and read(".node:nth-child(3) b")=="挫折","換頁只保留已確認內容")
    page.reload()
    page.wait_for_selector("#confirm")
    check(not page.locator(".history").count() and not page.locator("#reply").count(),"重整後清空修正紀錄")
    screenshot("before")
    go("#case/bad")
    page.locator(".empty a").click()
    check(read("#count")==f"{count} / {count} 則","錯誤網址可返回首頁")
    go("#about")
    check("大型語言模型" in read(".guide"),"判讀方式標明原型範圍")
    for width in (360,390,768,1360):
        page.set_viewport_size({"width":width,"height":845})
        go("#home")
        page.wait_for_selector(".card")
        ok=width_ok()
        for c in cases:
            go("#case/"+c["id"])
            page.wait_for_function("t=>document.querySelector('h1')?.textContent===t", arg=c["title"])
            page.click("#confirm:enabled" if not page.locator("#reply").count() else ".caseHead h1")
            ok=ok and width_ok()
            if width==390 and c["id"]=="E001":
                screenshot("mobile")
        check(ok, f"{width}px 首頁及全部案例無橫向溢出")
    check(not errors,"瀏覽器沒有 JavaScript 例外")
    browser.close()
