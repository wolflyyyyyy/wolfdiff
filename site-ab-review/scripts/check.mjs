// Run from a project with Playwright installed. No network service required.
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const require = createRequire(resolve('package.json'))
const {chromium} = require('playwright')
const browser = await chromium.launch(process.env.CHROME_CHANNEL ? {channel:process.env.CHROME_CHANNEL} : {})
try {
  for (const width of [1400,390]) {
    const page = await browser.newPage({viewport:{width,height:840}, reducedMotion:'reduce'})
    const errors=[]
    page.on('pageerror', e=>errors.push(e.message))
    page.setDefaultTimeout(4500)
    await page.goto(pathToFileURL(resolve(process.argv[2], 'index.html')).href)
    const groups = await page.evaluate(()=>pages)
    const items = groups.flatMap(group=> (group.items||[]).map(item=>({group,item})))
    assert.equal(await page.locator('.updateList [data-id]').count(),items.length)
    if(width>760) await page.click('[data-mode=both]')
    for(const {group,item} of items){
      for(const side of Object.keys(group.paths)){
        if(width<761)await page.click('[data-mode='+side+']')
        await page.click('.openUpdates')
        await page.click('.updateList [data-id="'+item.id+'"]')
        const frame=page.frameLocator('[data-side='+side+'] iframe')
        const sel=item.targets?.[side]||item.target
        const node=frame.locator(sel).first()
        await node.evaluate(el=>el.tagName)
        await page.waitForFunction(({id,side})=>selected.id===id && !document.querySelector('[data-side='+side+']').hidden,{id:group.id,side})
        const handle=await node.elementHandle()
        const owner=await handle.ownerFrame()
        await owner.waitForFunction(el=>el.hasAttribute('data-review-focus') && el.getBoundingClientRect().bottom>0 && el.getBoundingClientRect().top<innerHeight,handle)
      }
    }
    await page.click('#feedback')
    await page.locator('#items select').first().selectOption({index:1})
    await page.click('#show-summary')
    const decision=await page.locator('#summary').innerText()
    assert.ok(decision.includes(items.at(-1).group.label))
    await page.reload()
    assert.ok((await page.locator('#feedback').innerText()).includes('1'))
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    assert.deepEqual(errors,[])
    console.log(width,items.length,'changes, feedback OK')
    await page.close()
  }
} finally {await browser.close()}
