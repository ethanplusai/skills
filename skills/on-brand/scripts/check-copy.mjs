// Check explicit, owner-approved copy constraints locally. No inferred style rules.
import { readFileSync } from 'node:fs'

function phrases(values) {
  if (!Array.isArray(values) || values.some(v => typeof v !== 'string' || !v.trim())) {
    throw Error('Each rule list must contain nonempty strings')
  }
  return values
}
const normalize = value => value.normalize('NFKC').trim().replace(/\s+/gu, ' ').toLowerCase()
function contains(copy, phrase) {
  const text = normalize(phrase)
  const edge = /[\p{L}\p{N}]/u
  for (let at = copy.indexOf(text); at !== -1; at = copy.indexOf(text, at + 1)) {
    const left = Array.from(copy.slice(0, at)).at(-1) ?? ''
    const right = Array.from(copy.slice(at + text.length))[0] ?? ''
    if (edge.test(left) && edge.test(Array.from(text)[0])) continue
    if (edge.test(right) && edge.test(Array.from(text).at(-1))) continue
    if (/\d$/u.test(text) && /^[.,]\d/u.test(copy.slice(at+text.length))) continue
    return true
  }
  return false
}

try {
  const args = process.argv.slice(2)
  if (args.length !== 2) throw Error('Usage: node check-copy.mjs rules.json copy.txt')
  const rules = JSON.parse(readFileSync(args[0], 'utf8'))
  const copy = normalize(readFileSync(args[1], 'utf8'))
  if (!copy || !rules || typeof rules !== 'object' || Array.isArray(rules) ||
      Object.keys(rules).some(k => !['required', 'forbidden'].includes(k))) {
    throw Error('Expected nonempty copy and required or forbidden rules')
  }
  const required = phrases(rules.required === undefined ? [] : rules.required)
  const forbidden = phrases(rules.forbidden === undefined ? [] : rules.forbidden)
  if (!required.length && !forbidden.length) throw Error('No constraints supplied')
  const missing = required.filter(t => !contains(copy, t))
  const found = forbidden.filter(t => contains(copy, t))
  const ok = !missing.length && !found.length
  console.log(JSON.stringify({ok, missing, forbidden: found}))
  process.exitCode = ok ? 0 : 1
} catch (error) {
  console.error(error.message)
  process.exitCode = 2
}
