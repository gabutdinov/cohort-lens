import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

cli = argparse.ArgumentParser(
    description="Optional offline browser QA for the pinned snapshot."
)
cli.add_argument("page", type=Path)
cli.add_argument("--chromium", help="Optional path to Chromium")
args = cli.parse_args()
if not __debug__:
    raise SystemExit("Run without -O to enable checks")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=args.chromium, headless=True)
    for width, height in [(1440, 1050), (390, 844), (320, 700)]:
        ctx = b.new_context(offline=True, viewport={"width": width, "height": height})
        tab = ctx.new_page()
        errors = []
        network = []
        tab.on("pageerror", lambda err, errors=errors: errors.append(str(err)))
        tab.on(
            "request",
            lambda req, network=network: (
                network.append(req.url) if req.url.startswith("http") else None
            ),
        )
        tab.goto(args.page.resolve().as_uri())
        tab.set_default_timeout(2500)
        print(width, errors, tab.locator("#headline").inner_text(), flush=True)

        assert tab.locator("html").get_attribute("lang") == "en"
        assert "4 of 50" in tab.locator("#headline").inner_text()
        assert "Apache License" in tab.locator(".license").text_content()
        assert (
            "Copyright (c) 2026 Nail Gabutdinov"
            in tab.locator(".license").text_content()
        )
        assert tab.locator("#target option").count() == 50
        assert "NVIDIA" in tab.locator("#detail h3").inner_text()
        tab.locator("[data-index]").first.click()
        assert "q3vl" in tab.locator("#table").inner_text()
        with tab.expect_download() as dl:
            tab.locator("#download").click()
        saved = dl.value.path().read_text(encoding="utf8")
        assert not any(0x400 <= ord(ch) <= 0x52F for ch in saved)
        assert (
            "Pre-pilot vendor request" in saved
            and "Oracle" in saved
            and "q3vl" in saved
            and "CPU" in saved
            and "https://github.com/mlcommons/" in saved
        )
        assert (
            "28 December 2026" in saved
            and "unverified" in saved
            and "Result not verified" in saved
        )
        tab.locator("[data-index]").last.click()
        assert "GigaComputing" in tab.locator("#table").inner_text()
        tab.locator(".story").last.click()
        assert "Supermicro" in tab.locator("#table").inner_text()
        tab.locator("#find").fill("not-found-xyz")
        assert "No results" in tab.locator("#detail").inner_text()
        tab.locator("#find").fill("Oracle")
        assert tab.locator("#target option").count() > 0
        for i, n in enumerate((50, 4, 3, 34, 6, 3)):
            tab.locator("#filters button").nth(i).click()
            assert tab.locator("#target option").count() == n
        tab.locator("#filters button").first.click()
        res = tab.evaluate("""() => {
   let bad=[],checks=0;
   const select=(s,i)=>{let t=document.querySelector(s);t.value=String(i);t.dispatchEvent(new Event('change'))}
   for(let i=0;i<50;i++){
    select('#target',i);
    const options=[...document.querySelectorAll('#peer option')].map(o=>o.value);
    if(!options.length)options.push(null);
    for(let v of options){
     if(v!==null)select('#peer',v);
     checks++;
     if(document.body.scrollWidth>innerWidth||document.documentElement.scrollWidth>innerWidth||document.querySelector('#table').scrollWidth>document.querySelector('#table').clientWidth+1 ||!document.querySelector('#ask').innerText) bad.push([i,v]);
    }
   }
   return [checks,bad]
  }""")
        print(width, res[0], res[1][:5], network, errors, flush=True)
        assert res[0] == 393 and not res[1] and not network and not errors
        ctx.close()
    b.close()
