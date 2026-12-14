import re,sys,asyncio
from playwright.async_api import async_playwright
def plain(src):
    t=open(src).read()
    helm=re.search(r'<helmet>(.*?)</helmet>',t,re.S).group(1)
    body=re.search(r'</helmet>(.*?)</x-dc>',t,re.S).group(1)
    return f'<html><head>{helm}</head><body style="margin:0;position:relative;width:1080px;height:1350px;overflow:hidden">{body}</body></html>'
async def main(pairs):
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1350})
        for src,out in pairs:
            h=src.replace('.html','_plain.html'); open(h,'w').write(plain(src))
            await pg.goto('file://'+__import__('os').path.abspath(h)); await pg.wait_for_timeout(1500)
            await pg.evaluate('document.fonts.ready')
            await pg.screenshot(path=out)
        await b.close()
a=sys.argv[1:]; asyncio.run(main(list(zip(a[::2],a[1::2]))))
