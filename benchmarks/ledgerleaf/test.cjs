const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route(/^https?:/,r=>{errors.push(r.request().url());return r.abort()});
  await page.goto(pathToFileURL(process.argv[2]||path.join(__dirname,'index.html')).href);
  assert.ok(await page.locator('img').evaluate(i=>i.naturalWidth>0));
  for(const width of [1280,390,320]){
   await page.setViewportSize({width,height:820});
   await page.evaluate(()=>window.scrollTo(0,0));
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   if(process.argv[3])await page.screenshot({path:path.join(process.argv[3],width+'.png')});
   await page.click('.cta');
   assert.equal(await page.innerText('#total'),'$1,200.00');
   await page.click('#exclude');
   assert.equal(await page.innerText('#total'),'$720.00');
   assert.equal(await page.innerText('#count'),'2 rows in preview');
   const [file]=await Promise.all([page.waitForEvent('download'),page.click('#export')]);
   assert.equal(fs.readFileSync(await file.path(),'utf8'),'Invoice,Supplier,Amount\r\nL-203,Moss Paper,240.00\r\nL-204,Fernway Supply,480.00\r\n');
   await page.click('#keep');
   assert.equal(await page.innerText('#total'),'$1,200.00');
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
