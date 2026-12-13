const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs');

(async () => {
  const browser = await chromium.launch({channel:'chrome'});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route(/^https?:/, r => { errors.push(r.request().url()); return r.abort(); });
    const full = 'Invoice,Supplier,Amount\r\nL-203,Moss Paper,240.00\r\nL-204,Fernway Supply,480.00\r\n';
    for (const width of [1440,1280,900,768,390,320]) {
      await page.setViewportSize({width,height:width===320?640:850});
      await page.emulateMedia({reducedMotion:width===320?'reduce':'no-preference'});
      await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
      const toggle = page.locator('#toggle');
      for (const state of ['initial','excluded','restored']) {
        const excluded = state==='excluded';
        if (state!=='initial') {
          await toggle.focus();
          await page.keyboard.press('Enter');
          await page.evaluate(()=>Promise.all(document.getAnimations().map(a=>a.finished)));
        }
        await page.evaluate(()=>window.scrollTo(0,0));
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),String(width));
        assert.ok(await toggle.evaluate(b=>b.getBoundingClientRect().bottom<=innerHeight));
        assert.equal(await page.innerText('#total'),excluded?'$720.00':'$1,200.00');
        assert.equal(await page.innerText('#count'),(excluded?'2':'3')+' rows · Sample data');
        assert.equal(await page.locator('tbody tr').count(),3);
        assert.equal(await page.innerText('#label'),excluded?'Keep both':'Exclude repeat');
        if(state==='initial') {
          assert.ok(await page.locator('.sum span,mark').evaluateAll(nodes=>nodes.length===4 && nodes.every(n=>{
            const b=n.getBoundingClientRect();
            return document.elementFromPoint(b.x+b.width*.9,b.y+b.height/2)===n;
          })), 'covered match at '+width);
        }
        if (process.argv[2] && state!=='restored') await page.screenshot({
          path:path.join(process.argv[2],width+'-'+state+'.png'),fullPage:true
        });
        const [file]=await Promise.all([page.waitForEvent('download'),page.click('#export')]);
        assert.equal(fs.readFileSync(await file.path(),'utf8'),full+(excluded?'':'L-204,Fernway Supply,480.00\r\n'));
      }
      console.log(width,'passed');
    }
    assert.deepEqual(errors,[]);
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
