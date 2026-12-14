export function parseCsv(text) {
  const src = typeof text === 'string' ? text.replace(/^﻿/, '') : String(text ?? '')
  const rows = []
  let row = []
  let field = ''
  let quoted = false
  let started = false // this record has at least one field, even if that field is empty

  const endField = () => {
    row.push(field)
    field = ''
    started = true
  }
  const endRecord = () => {
    endField()
    // A record of one empty field is a blank line, which carries nothing.
    if (!(row.length === 1 && row[0] === '')) rows.push(row)
    row = []
    started = false
  }

  for (let i = 0; i < src.length; i++) {
    const ch = src[i]
    if (quoted) {
      if (ch !== '"') {
        field += ch
        continue
      }
      if (src[i + 1] === '"') {
        field += '"'
        i++
        continue
      }
      quoted = false
      continue
    }
    if (ch === '"' && field === '') {
      quoted = true
      started = true
      continue
    }
    if (ch === ',') {
      endField()
      continue
    }
    if (ch === '\r') {
      if (src[i + 1] === '\n') i++
      endRecord()
      continue
    }
    if (ch === '\n') {
      endRecord()
      continue
    }
    field += ch
  }

  // A file with no trailing newline still ends on a record.
  if (quoted || field !== '' || started) endRecord()

  return rows
}
