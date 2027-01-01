# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import pathlib
url = pathlib.Path("D:/mytemp/cw_site/wro-route-blank.html").as_uri()
out = r"D:/mytemp/cw_site/_shots/古迹文明-路线规划-A4双面-1122.pdf"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Users/Administrator/AppData/Local/ms-playwright/chromium-1228/chrome-win64/chrome.exe")
    pg = b.new_page()
    pg.goto(url)
    pg.wait_for_timeout(800)
    pg.pdf(path=out, format="A4", landscape=True, print_background=True,
           margin={"top": "8mm", "bottom": "8mm", "left": "8mm", "right": "8mm"})
    b.close()
print("ok", out)
