(el) => {
  // Measure one horizontal, single-column text block after fonts load.
  // CSS px from Range boxes, not glyph ink. Empty lines and generated text
  // are omitted. Rotations, superscripts and overlapping lines can misgroup.
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT)
  const range = document.createRange()
  const rows = []
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    if (getComputedStyle(node.parentElement).visibility !== 'visible') continue
    let offset = 0
    for (const char of node.data) {
      range.setStart(node, offset)
      offset += char.length
      range.setEnd(node, offset)
      const rect = range.getBoundingClientRect()
      if (!rect.width || !rect.height) continue
      const y = rect.top + rect.height / 2
      let row = rows.at(-1)
      if (!row || Math.abs(y - row.y) > Math.max(row.height, rect.height) * 0.48) {
        row = {y, height: rect.height, text: '', left: Infinity, right: -Infinity}
        rows.push(row)
      }
      row.text += char
      if (char.trim()) {
        row.left = Math.min(row.left, rect.left)
        row.right = Math.max(row.right, rect.right)
      }
    }
  }
  const lines = rows.filter(r => r.right > r.left)
    .map(r => ({text: r.text.trim(), width: r.right - r.left}))
  const ratio = (a, b) => a && b ? Math.min(a.width, b.width) / Math.max(a.width, b.width) : null
  return {
    lines,
    firstPair: ratio(lines[0], lines[1]),
    lastPair: ratio(lines.at(-2), lines.at(-1)),
    fontSize: parseFloat(getComputedStyle(el).fontSize)
  }
}
