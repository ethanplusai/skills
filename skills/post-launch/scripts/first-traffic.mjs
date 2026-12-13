// Read-only analysis of two English Search Console Queries exports.
import { readFileSync } from 'node:fs'
import { parseCsv } from '../../launch-audit/scripts/lib/csv.mjs'

function read(file) {
  const [header = [], ...rows] = parseCsv(readFileSync(file, 'utf8'))
  const key = header.includes('Top queries') ? 'Top queries' : 'Query'
  const fields = [key, 'Clicks', 'Impressions', 'Position']
  if (!fields.every(k => header.includes(k)) || new Set(header).size !== header.length ||
      header.some(k => ['Page', 'Top pages'].includes(k))) {
    throw Error(file + ': expected a Queries CSV with Clicks, Impressions and Position')
  }
  const result = new Map()
  for (const [i, row] of rows.entries()) {
    const [query, clicks, impressions, position] = fields.map(k => row[header.indexOf(k)]?.trim())
    if (row.length !== header.length || !query || result.has(query) ||
        ![clicks, impressions].every(s => /^\d+$/.test(s) && Number.isSafeInteger(+s)) ||
        !/^\d+(\.\d+)?$/.test(position) || !Number.isFinite(+position) || +position < 1) {
      throw Error(file + ': invalid or duplicate query record ' + (i + 2))
    }
    result.set(query, { query, clicks: +clicks, impressions: +impressions, position: +position })
  }
  return result
}

function report(before, after, terms) {
  // Literal names including punctuation, with Unicode boundaries to avoid "art" in "cart".
  const escape = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const brand = new RegExp('(?:^|[^\\p{L}\\p{N}])(?:' + terms.map(escape).join('|') +
    ')(?=$|[^\\p{L}\\p{N}])', 'iu')
  const segment = q => brand.test(q) ? 'brand' : 'nonBrand'
  const range = r => r.position >= 11 && r.position <= 30
  function summary(data) {
    const totals = () => ({ queries: 0, clicks: 0, impressions: 0, positions11to30: 0 })
    const out = { brand: totals(), nonBrand: totals() }
    for (const row of data.values()) {
      const group = out[segment(row.query)]
      group.queries++
      group.clicks += row.clicks
      group.impressions += row.impressions
      if (range(row)) group.positions11to30++
    }
    return out
  }
  function reconcile(label) {
    let matched = 0, gains = 0, losses = 0, beforeOnlyClicks = 0, afterOnlyClicks = 0
    for (const row of before.values()) {
      if (segment(row.query) !== label) continue
      const next = after.get(row.query)
      if (!next) { beforeOnlyClicks += row.clicks; continue }
      matched++
      const delta = next.clicks - row.clicks
      gains += Math.max(0, delta)
      losses += Math.max(0, -delta)
    }
    for (const row of after.values()) {
      if (segment(row.query) === label && !before.has(row.query)) afterOnlyClicks += row.clicks
    }
    return { matched, gains, losses, beforeOnlyClicks, afterOnlyClicks,
      matchedClickDelta: matched ? gains - losses : null,
      visibleClickDelta: gains - losses + afterOnlyClicks - beforeOnlyClicks }
  }
  const cohort = [...before.values()].filter(range)
  const missing = cohort.filter(r => !after.has(r.query))
  const moved = cohort.filter(r => after.get(r.query)?.position <= 10)
  const current = [...after.values()].sort((a, b) => b.impressions - a.impressions)
  const show = rows => rows.slice(0, 20).map(r => ({ ...r, segment: segment(r.query) }))
  return {
    visibleBefore: summary(before), visibleAfter: summary(after),
    clickChange: { brand: reconcile('brand'), nonBrand: reconcile('nonBrand') },
    prior11to30: {
      total: cohort.length, matched: cohort.length - missing.length, missing: missing.length,
      movedToTop10: moved.length,
      matchedTop10Rate: cohort.length === missing.length ? null : moved.length / (cohort.length - missing.length),
      observedCoverage: cohort.length ? (cohort.length - missing.length) / cohort.length : null,
      examples: show(moved).map(r => ({ ...r, currentPosition: after.get(r.query).position })),
    },
    refreshCandidates: show(current.filter(range)),
    questions: show(current.filter(r => /^(who|what|why|how|when|where|is|can|does)\b/i.test(r.query))),
  }
}

try {
  const [before, after, ...names] = process.argv.slice(2)
  if (!names.length || names.some(n => !n.trim())) {
    throw Error('Usage: node first-traffic.mjs before.csv after.csv "Brand" ["Variant" ...]')
  }
  console.log(JSON.stringify(report(read(before), read(after), names.map(s => s.trim())), null, 2))
} catch (error) {
  console.error(error.message)
  process.exitCode = 1
}
