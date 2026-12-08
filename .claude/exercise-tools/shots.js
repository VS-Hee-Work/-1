// 시안·채점용 화면 캡처
// 사용: node shots.js <url> <outdir> [extra.json]
//  - 기본: pc(1920) / tablet(768) / mobile(390) / mobile-360-check(360) 전체 페이지
//  - extra.json: [{"name":"mobile-menu","w":390,"h":844,"click":"#menuBtn","full":false}, {"name":"pc-scrolled","w":1920,"h":1080,"scroll":900,"full":false}]
//  각 화면의 scrollWidth를 출력 → viewport보다 크면 가로 스크롤 있음
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [url, out, extraPath] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const shot = async ({ name, w, h, click, scroll, scrollTo, full = true }) => {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await p.goto(url, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    if (click) for (const sel of [].concat(click)) await p.click(sel);
    if (scroll) await p.evaluate(y => window.scrollTo(0, y), scroll);
    if (scrollTo) await p.evaluate(s => document.querySelector(s).scrollIntoView(), scrollTo);
    await p.waitForTimeout(600);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    console.log(`${name}\tviewport ${w}\tscrollWidth ${sw}${sw > w ? '\t<-- 가로 스크롤!' : ''}`);
    await p.screenshot({ path: `${out}/${name}.png`, fullPage: full });
    await p.close();
  };
  const base = [
    { name: 'pc', w: 1920, h: 1080 },
    { name: 'tablet', w: 768, h: 1024 },
    { name: 'mobile', w: 390, h: 844 },
    { name: 'mobile-360-check', w: 360, h: 800 },
  ];
  const extra = extraPath ? JSON.parse(fs.readFileSync(extraPath, 'utf8')) : [];
  for (const s of [...base, ...extra]) await shot(s);
  await b.close();
})();
