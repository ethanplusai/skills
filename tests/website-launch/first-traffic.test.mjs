import test from 'node:test'
import assert from 'node:assert/strict'
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'

const cli = fileURLToPath(new URL('../../skills/post-launch/scripts/first-traffic.mjs', import.meta.url))
const header = '\uFEFFTop queries,Clicks,Impressions,Position\r\n'
function run(t, before, after, ...brands) {
  const dir = mkdtempSync(join(tmpdir(), 'first-traffic-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  writeFileSync(join(dir, 'before.csv'), before)
  writeFileSync(join(dir, 'after.csv'), after)
  return spawnSync(process.execPath, [cli, 'before.csv', 'after.csv', ...brands], { cwd: dir, encoding: 'utf8' })
}

test('tracks the original cohort without counting missing rows or new winners', t => {
  const result = run(t, header + 'Art+,1,10,11\ncart,2,18,30\ntools,0,8,14\nother,0,5,31',
    header + 'Art+,5,20,10\ncart,4,20,11.5\nother,3,9,7\nnew,2,7,4\n"How does ART, work?",2,35,30', 'Art+', 'art')
  assert.equal(result.status, 0, result.stderr)
  const { visibleAfter, prior11to30, questions, refreshCandidates } = JSON.parse(result.stdout)
  assert.deepEqual(visibleAfter.brand, { queries: 2, clicks: 7, impressions: 55, positions11to30: 1 })
  assert.equal(visibleAfter.nonBrand.queries, 3)
  assert.deepEqual([prior11to30.total, prior11to30.matched, prior11to30.missing, prior11to30.movedToTop10], [3, 2, 1, 1])
  assert.equal(prior11to30.examples[0].query, 'Art+')
  assert.deepEqual(questions.map(r => r.query), ['How does ART, work?'])
  assert.deepEqual(refreshCandidates.map(r => r.query), ['How does ART, work?', 'cart'])
})

test('brand metacharacters are literal and a blank export is not a measured ranking loss', t => {
  const result = run(t, header + 'a.b,1,4,12\naxb,1,3,2', header, 'a.b')
  const data = JSON.parse(result.stdout)
  assert.equal(data.visibleBefore.brand.queries, 1)
  assert.equal(data.prior11to30.missing, 1)
  assert.equal(data.prior11to30.matched, 0)
})

test('rejects missing brands, Pages data, duplicate queries and invalid positions', t => {
  for (const args of [[header], [header.replace('Top queries', 'Page'), 'a'],
    [header + 'x,0,1,12\nx,1,2,5', 'a'], [header + 'x,0,1,NaN', 'a']]) {
    const result = run(t, header, ...args)
    assert.equal(result.status, 1)
    assert.equal(result.stdout, '')
  }
})

test('distinguishes missing query coverage from a measured zero', t => {
  const before = header + 'keep,1,10,14\ndrop,1,20,16'
  for (const [after, rate, coverage] of [['new,1,10,1', null, 0], ['keep,2,20,12', 0, .5], ['keep,2,30,7', 1, .5]]) {
    const result = run(t, before, header + after, 'Example')
    assert.equal(result.status, 0, result.stderr)
    const cohort = JSON.parse(result.stdout).prior11to30
    assert.deepEqual([cohort.matchedTop10Rate, cohort.observedCoverage], [rate, coverage])
  }
})

test('brand growth cannot hide discovery losses or be confused with unmatched coverage', t => {
  const result = run(t, header+'Vale,10,200,3\nrepair csv,50,400,9\nold,20,300,16',
    header+'Vale,90,400,2\nrepair csv,20,300,18\nnew,10,100,8', 'Vale')
  assert.equal(result.status,0)
  const {brand,nonBrand} = JSON.parse(result.stdout).clickChange
  assert.equal(brand.matchedClickDelta,80)
  assert.deepEqual(nonBrand,{matched:1,gains:0,losses:30,beforeOnlyClicks:20,afterOnlyClicks:10,
    matchedClickDelta:-30,visibleClickDelta:-40})
  const empty = run(t,header+'old,5,100,12',header+'new,7,100,7','Vale')
  assert.equal(JSON.parse(empty.stdout).clickChange.nonBrand.matchedClickDelta,null)
})
