// Offline rendering checks for the two frozen static pricing-page responses.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
(async () => {
 const browser = await chromium.launch({channel:'chrome',headless:true});
 try {
  const results = [];
  for(const arm of ['plain','guided']){
   const html = fs.readFileSync(path.join(__dirname,'design-'+arm+'.txt'),'utf8').trim().replace(/^```html\s*|\s*```$/g,'');
   const page = await browser.newPage({javaScriptEnabled:false});
   await page.route('**/*', r => r.abort());
   await page.setContent(html);
   for(const width of [320,390,1280]){
    await page.setViewportSize({width,height:800});
    const check = await page.evaluate(()=>{
     const boxes = selector => Array.from(document.querySelectorAll(selector)).filter(el=>el.offsetWidth && el.offsetHeight);
     const bottom = el => Math.ceil(el.getBoundingClientRect().bottom);
     const visible = [...document.querySelectorAll('body *')].filter(e=>e.offsetWidth && e.offsetHeight && !e.children.length);
     const textEnd = expr=>Math.min(...visible.filter(e=>expr.test(e.textContent)).map(bottom));
     const anchor = boxes('a[href="#trial"]').find(a=>a.textContent.includes('Start free trial'));
     const rows = boxes('li').filter(e=>e.textContent.includes('L-204'));
     return {width:innerWidth, overflow:document.documentElement.scrollWidth-innerWidth,
      trialTarget:!!document.getElementById('trial'), exampleRows:rows.length,
      priceBottom:textEnd(/\$12/), brand:document.body.innerText.includes('Ledgerleaf'),
      headingBottom:bottom(document.querySelector('h1')), actionBottom:anchor?bottom(anchor):null,
      exampleBottom:rows.length===3?bottom(rows[2]):null};
    });
    results.push({arm,...check});
    if(process.argv[2]) await page.screenshot({path:path.join(process.argv[2],arm+'-'+width+'.png')});
   }
   await page.close();
  }
  console.log(JSON.stringify(results,null,2));
  assert.equal(results.length,6);
  for(const r of results){
   assert.equal(r.overflow,0);
   assert.ok(r.trialTarget && r.brand);
   assert.equal(r.exampleRows,3);
   if(r.width===390) for(const k of ['priceBottom','headingBottom','actionBottom','exampleBottom']){
    assert.ok(r[k] > 0 && r[k] <= 700, r.arm+' '+k);
   }
  }
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
