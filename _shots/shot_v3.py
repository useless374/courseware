# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import pathlib
url = pathlib.Path("D:/mytemp/cw_site/wro-route-v3.html").as_uri()
out = r"D:/mytemp/cw_site/_shots/wro-route-v3-check.png"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Users/Administrator/AppData/Local/ms-playwright/chromium-1228/chrome-win64/chrome.exe")
    pg = b.new_page(viewport={"width":1600,"height":900}, device_scale_factor=1)
    pg.goto(url)
    pg.wait_for_timeout(700)
    pg.locator(".page").screenshot(path=out)
    b.close()
print("ok", out)
