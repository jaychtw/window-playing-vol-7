// Run from the web root with Playwright installed and a local HTTP server running.
// node tests/play.cjs [http://127.0.0.1:8717/]
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const url = process.argv[2] || 'http://127.0.0.1:8717/';
async function check(browser, touch) {
  const viewport = touch ? { width: 390, height: 844 } : { width: 1366, height: 820 };
  const page = await browser.newPage({ hasTouch: touch, viewport, isMobile: touch });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('response', r => { if (!r.ok() && r.status() >= 400) errors.push(r.url()) });
  const get = expr => page.evaluate(expr);
  const button = id => page.locator('#' + id);
  const click = id => touch ? button(id).tap() : button(id).click();
  try {
    await page.goto(url);
    await page.waitForFunction(() => document.getElementById('loading').hidden);
    assert.equal(await get('Object.keys(bones).length'), 47);
    assert.equal(await page.locator('.tile').count(), 6);
    assert.ok(await get('[...document.images].every(el => el.complete && el.naturalWidth > 0)'));
    assert.ok(await get('document.documentElement.scrollWidth <= innerWidth'));
    for (let i = 0; i < 6; i++) {
      const el = page.locator('.tile').nth(i);
      if (touch) await el.tap(); else await el.click();
      await page.waitForFunction(() => document.getElementById('pause').hidden);
      assert.ok(await get('Object.values(pose).every(Number.isFinite)'));
      if (i === 5) assert.equal(await get('pose.hatch'),100);
    }
    await click('reset');
    await page.waitForFunction(() => document.getElementById('pause').hidden);
    assert.equal(await get('pose.hatch'),0);
    await click('pose');
    await page.waitForSelector('[data-bone="Shoulder.L"]');
    const box = await page.locator('[data-bone="Shoulder.L"]').boundingBox();
    const x = box.x + box.width/2, y = box.y + box.height/2;
    if (touch) {
      const session = await page.context().newCDPSession(page);
      const send = (type, touchPoints) => session.send('Input.dispatchTouchEvent', {type, touchPoints});
      await send('touchStart',[{x,y}]);
      await send('touchMove',[{x:x+8,y:y-34}]);
      await send('touchEnd',[]);
    } else {
      await page.mouse.move(x,y);
      await page.mouse.down();
      await page.mouse.move(x+8,y-34, {steps:3});
      await page.mouse.up();
    }
    assert.ok(await get('pose.armL>1'), 'Shoulder drag');
    await click('copy');
    assert.ok(await get('pose.armL===pose.armR'));
    await page.locator('select').selectOption('knee');
    await page.locator('input[type=range]').first().focus();
    await page.keyboard.press('ArrowRight');
    assert.equal(await get('pose.kneeL'), 1);
    await click('lights');
    await click('all');
    assert.ok(await get('zones.every(z=>!lights[z])'));
    for(const z of ['eyes','reactor','palms','knees','back','pilot']) {
      await click(z);
      assert.equal(await get('lights.' + z), true);
    }
    await click('dim');
    assert.ok(await get('document.body.classList.contains("dim")'));
    await click('plus');
    assert.ok(await get('view.zoom>1'));
    await click('fit');
    assert.equal(await get('view.zoom'),1);
    await click('lang');
    assert.equal(await get('document.documentElement.lang'),'zh-Hant');
    assert.deepEqual(errors,[]);
    console.log(touch ? 'Touch checks passed' : 'Desktop checks passed');
  } finally { await page.close() }
}
(async()=>{
 const browser = await chromium.launch({executablePath:process.env.CHROME || undefined, args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try { for(const touch of [false,true]) await check(browser,touch) }
 finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1});

