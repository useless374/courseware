# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import pathlib
url = pathlib.Path("D:/mytemp/cw_site/puzzle-ocean.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Users/Administrator/AppData/Local/ms-playwright/chromium-1228/chrome-win64/chrome.exe")
    # 手机横屏（学生实际看思维导图的视角）
    pg = b.new_page(viewport={"width": 844, "height": 390}, device_scale_factor=2)
    pg.goto(url)
    pg.wait_for_timeout(600)
    # 翻到思维导图页
    for _ in range(30):
        kicker = pg.evaluate("document.querySelector('.slide.on .kicker')?.textContent || ''")
        if "思维导图" in kicker:
            break
        pg.keyboard.press("ArrowRight")
        pg.wait_for_timeout(120)
    pg.wait_for_timeout(400)
    pg.screenshot(path="D:/mytemp/cw_site/_shots/mind_mobile.png")
    # 桌面横屏（教师投影视角）
    pg2 = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    pg2.goto(url)
    pg2.wait_for_timeout(600)
    for _ in range(30):
        kicker = pg2.evaluate("document.querySelector('.slide.on .kicker')?.textContent || ''")
        if "思维导图" in kicker:
            break
        pg2.keyboard.press("ArrowRight")
        pg2.wait_for_timeout(120)
    pg2.wait_for_timeout(400)
    pg2.screenshot(path="D:/mytemp/cw_site/_shots/mind_desktop.png")
    b.close()
print("ok")
