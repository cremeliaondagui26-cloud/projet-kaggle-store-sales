"""Contrôle local facultatif, avec Edge et Playwright."""

from pathlib import Path
import tempfile
import subprocess
import sys
import time
from urllib.request import urlopen
import pandas as pd
from playwright.sync_api import sync_playwright


def check():
    url = "http://127.0.0.1:18551"
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.port=18551",
            "--server.headless=true",
        ]
    )
    try:
        for _ in range(40):
            if server.poll() is not None:
                raise RuntimeError("Serveur arrêté")
            try:
                if urlopen(url + "/_stcore/health", timeout=1).status == 200:
                    break
            except OSError:
                time.sleep(0.5)
        with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
            browser = pw.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page(viewport={"width": 1360, "height": 920})
            page.goto(url)
            page.get_by_text("Préparer une prévision", exact=True).click()
            page.get_by_text("Générer les prévisions", exact=True).click()
            page.locator(".js-plotly-plot").first.wait_for()
            with page.expect_download() as info:
                page.get_by_text("Exporter les 16 jours en CSV", exact=True).click()
            dest = Path(tmp) / "export.csv"
            info.value.save_as(dest)
            q = pd.read_csv(dest)
            assert len(q) == 16 and q.store_nbr.eq(44).all() and q.sales.ge(0).all()
            print("CSV", q.sales.sum())
            for width in [1360, 390]:
                page.set_viewport_size({"width": width, "height": 900})
                page.wait_for_timeout(800)
                page.screenshot(path=f"reports/figures/demo{width}.png")
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=15)


if __name__ == "__main__":
    check()
