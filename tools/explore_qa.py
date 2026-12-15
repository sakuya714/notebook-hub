"""探索型のページを確かめる（build の後に）：全部の流れの全部の手と、全部のファイルを押して調べる。

  uv run --with playwright python -I tools/explore_qa.py <ノートの場所> [スクショの出力先]

調べること：どの手でも色の付いた行があり、左の木で今のファイルが1つ光る／行の説明が1つも無いファイル／
右側のはみ出し・横スクロール／ページのエラー。PC（1440px・ダーク）とスマホ（390px・ライト）の2通り。
"""
import asyncio, os, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

async def main(note, out):
    url = "file://" + os.path.join(ROOT, "docs", *note.split("/"), "index.html")
    bad = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="chrome")
        for w, h, scheme in [(1440, 900, "dark"), (390, 844, "light")]:
            pg = await b.new_page(viewport={"width": w, "height": h}, color_scheme=scheme, reduced_motion="reduce")
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(url); await pg.wait_for_timeout(800)
            await pg.evaluate(f"document.documentElement.setAttribute('data-theme','{scheme}')")
            if out: await pg.screenshot(path=f"{out}/{w}-overview.png")
            over = lambda: pg.evaluate("() => (document.documentElement.scrollWidth > innerWidth ? 1 : 0) + [...document.querySelectorAll('.main *')].filter(e => e.getBoundingClientRect().width && e.getBoundingClientRect().right > innerWidth + 1).length")
            wide = await over(); steps = 0; miss = []
            for i in range(await pg.locator("#pills a[data-flow]").count()):
                await pg.locator("#pills a[data-flow]").nth(i).click()
                for j in range(await pg.locator(".nos button").count()):
                    await pg.locator(".nos button").nth(j).click(); steps += 1
                    if await pg.locator(".row.hl").count() == 0 or await pg.locator("#tree .cur").count() != 1: miss.append(f"{i + 1}-{j + 1}")
                    wide += await over()
                if out and i == 0: await pg.screenshot(path=f"{out}/{w}-flow.png")
            nfiles = 0; bare = []
            if w > 860:  # スマホは木が閉じているので、ファイルは PC の幅でだけ押す
                for k in range(await pg.locator("#tree button").count()):
                    bt = pg.locator("#tree button").nth(k); p = await bt.get_attribute("data-file"); await bt.click(); nfiles += 1
                    if not await pg.evaluate("() => [...document.querySelectorAll('.row .nt')].some(e => e.textContent.trim())"): bare.append(p)
                    wide += await over()
                if out: await pg.screenshot(path=f"{out}/{w}-file.png")
            print(f"{w}px：{steps} 手（色の行なし {miss or 0}）・{nfiles} ファイル・はみ出し {wide}・エラー {errs or 0}")
            if bare: print("  行の説明が1つも無いファイル：" + "、".join(bare))
            bad += len(miss) + wide + len(errs)
            await pg.close()
        await b.close()
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    if len(sys.argv) > 2: os.makedirs(sys.argv[2], exist_ok=True)
    asyncio.run(main(sys.argv[1].strip("/"), sys.argv[2] if len(sys.argv) > 2 else None))
