// node shot.js <file.html> <out.png> <w> <h> [scale]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [f,out,w,h,s] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:+w||1080,height:+h||1350}, deviceScaleFactor:+s||1 });
  await p.goto('file://'+path.resolve(f));
  await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(400);
  await p.screenshot({ path: out }); await b.close(); console.log('->',out);
})();
