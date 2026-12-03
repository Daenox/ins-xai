"""Headless Playwright fetcher: save a web page (or a direct PDF) plus provenance metadata.

Usage:
  python scripts/fetch/pw_fetch.py --url URL --out materials/sources/<key> [--pdf] [--wait-selector CSS]

Saves into --out:
  HTML pages : page.html, text.txt (visible text), screenshot.png, [page.pdf with --pdf]
  PDF URLs   : file.pdf
  always     : meta.json {url, final_url, title, accessed, how_obtained, user_agent, files{name: sha256, bytes}}
No personal data is sent; a generic desktop user agent is used.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/140.0 Safari/537.36")
DEFAULT_BROWSERS = r"D:\ms-playwright"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_meta(out_dir, url, final_url, title, how):
    out_dir = Path(out_dir)
    files = {p.name: {"sha256": sha256_file(p), "bytes": p.stat().st_size}
             for p in sorted(out_dir.iterdir()) if p.is_file() and p.name != "meta.json"}
    meta = {"url": url, "final_url": final_url, "title": title, "accessed": date.today().isoformat(),
            "how_obtained": how, "user_agent": USER_AGENT, "files": files}
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def fetch(url, out_dir, pdf=False, wait_selector=None, timeout_ms=60000):
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and Path(DEFAULT_BROWSERS).exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = DEFAULT_BROWSERS
    from playwright.sync_api import sync_playwright

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=USER_AGENT, locale="uk-UA", accept_downloads=True)
        try:
            resp = context.request.get(url, timeout=timeout_ms)
            ctype = (resp.headers.get("content-type") or "").lower()
            if resp.ok and "application/pdf" in ctype:
                (out_dir / "file.pdf").write_bytes(resp.body())
                return write_meta(out_dir, url, resp.url, "", "playwright-headless:pdf")
            page = context.new_page()
            page.goto(url, wait_until="load", timeout=timeout_ms)
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass  # some sites keep connections open; 'load' is enough then
            if wait_selector:
                page.wait_for_selector(wait_selector, timeout=timeout_ms)
            time.sleep(1.0)  # polite pause, lets late scripts render
            (out_dir / "page.html").write_text(page.content(), encoding="utf-8")
            (out_dir / "text.txt").write_text(page.inner_text("body"), encoding="utf-8")
            page.screenshot(path=str(out_dir / "screenshot.png"), full_page=True)
            if pdf:
                page.pdf(path=str(out_dir / "page.pdf"), format="A4", print_background=True)
            return write_meta(out_dir, url, page.url, page.title(), "playwright-headless")
        finally:
            context.close()
            browser.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--wait-selector")
    a = ap.parse_args(argv)
    meta = fetch(a.url, a.out, pdf=a.pdf, wait_selector=a.wait_selector)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("final_url", "title", "accessed")}, ensure_ascii=False))
    print("files:", ", ".join(meta["files"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
