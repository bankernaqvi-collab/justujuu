import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await br.new_page(viewport={'width':1200,'height':3400})
        await pg.goto('file:///tmp/grepromo/poster.html'); await pg.wait_for_timeout(1500)
        for i in ('tall','feed'):
            await pg.locator('#'+i).screenshot(path=f'/tmp/grepromo/{i}.png')
        # overflow check: report any grid bottom vs urdu/tm top
        print(await pg.evaluate("""()=>['tall','feed'].map(id=>{const c=document.getElementById(id),g=c.querySelector('.grid').getBoundingClientRect(),t=c.querySelector('.tm').getBoundingClientRect(),u=c.querySelector('.ur-line'),top=c.getBoundingClientRect().top;return [id,Math.round(g.bottom-top),Math.round(t.top-top),u?Math.round(u.getBoundingClientRect().top-top):null]})"""))
        await br.close()
asyncio.run(main())
