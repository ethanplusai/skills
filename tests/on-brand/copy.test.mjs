import test from 'node:test'
import assert from 'node:assert/strict'
import { mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'
const cli = fileURLToPath(new URL('../../skills/on-brand/scripts/check-copy.mjs', import.meta.url))
function check(rules, text) {
  const cwd = mkdtempSync(join(tmpdir(), 'brand-'))
  writeFileSync(join(cwd,'rules'), JSON.stringify(rules))
  writeFileSync(join(cwd,'copy'), text)
  return spawnSync(process.execPath,[cli,'rules','copy'],{cwd,encoding:'utf8'})
}
test('checks required copy despite case and line wraps without matching parts of words', () => {
  const rules = {required:['$12/month','Preview duplicates'], forbidden:['free','instant']}
  assert.equal(check(rules,'$12/month for freelancers. PREVIEW\nduplicates').status,0)
  const bad = check(rules,'$120/month. Instant savings. Delete now')
  assert.equal(bad.status,1)
  assert.deepEqual(JSON.parse(bad.stdout),{ok:false,missing:rules.required,forbidden:['instant']})
})
test('requires actual constraints and avoids partial price matches', () => {
  for (const rules of [{}, {require:['x']}, {required:null}, {forbidden:['']}]) {
    assert.equal(check(rules,'content').status,2)
  }
  for (const amount of ['$12.50','$120','$12,999']) assert.equal(check({required:['$12']}, amount).status,1)
})
