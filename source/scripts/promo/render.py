import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(); pg=await br.new_page(viewport={'width':1200,'height':2000})
        await pg.goto('file:///tmp/promo/poster.html'); await pg.wait_for_timeout(1200)
        for i,n in [('post','justujuu-app-poster.png'),('stat','justujuu-app-status.png'),('share','app-share.png')]:
            await pg.locator('#'+i).screenshot(path='/tmp/promo/'+n)
        await br.close()
asyncio.run(main())
