const $ = (s) => document.querySelector(s),
  panel = $('#controls'),
  out = $('#out')
const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt(0) + ';')
function field(key, label, value, options) {
  let elem = Array.isArray(options)
    ? '<select>' +
      options
        .map(
          (x) =>
            '<option ' +
            (value === x ? 'selected' : '') +
            '>' +
            esc(x) +
            '</option>',
        )
        .join('') +
      '</select>'
    : options === 'area'
      ? '<textarea maxlength="12000">' + esc(value) + '</textarea>'
      : '<input ' +
        (options
          ? 'type="range" min="' +
            options.min +
            '" max="' +
            options.max +
            '" step="' +
            (options.step || 1) +
            '"'
          : 'maxlength="90"') +
        ' value="' +
        esc(value) +
        '">'
  const el = document.createElement('label')
  el.innerHTML =
    label + (options?.min != null ? '<output></output>' : '') + elem
  panel.append(el)
  const input = el.lastElementChild
  input.id = key
  input.oninput = () => {
    if (el.querySelector('output'))
      el.querySelector('output').value = input.value
    render()
  }
  if (el.querySelector('output')) el.querySelector('output').value = input.value
}
const slider = (key, label, v, min, max, step = 1) =>
  field(key, label, v, { min, max, step })
const val = (k) => $('#' + k).value,
  num = (k) => +val(k)
const hero = (t, v) =>
  '<small>' + esc(t) + '</small><strong>' + esc(v) + '</strong>'
const bar = (label, x, max = 100, display = x) =>
  '<div class="line"><span>' +
  esc(label) +
  '</span><span>' +
  esc(display) +
  '</span></div><i><b style="width:' +
  Math.min(100, Math.max(0, (100 * x) / (max || 1))) +
  '%"></b></i>'
const button = (label, fn, host = panel) => {
  let b = document.createElement('button')
  b.textContent = label
  b.onclick = fn
  host.append(b)
  return b
}
const sum = (a) => a.reduce((x, y) => x + y, 0)
function rng(seed) {
  return () =>
    (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
}
function graph(arrays) {
  const lo = Math.min(...arrays.flat()),
    hi = Math.max(...arrays.flat())
  return (
    '<svg viewBox="0 0 500 170" role="img" aria-label="Series from first to last observation">' +
    [20, 85, 150]
      .map((y) => '<path stroke="#39505e" d="M0 ' + y + 'h500"/>')
      .join('') +
    arrays
      .map(
        (a, i) =>
          '<polyline fill="none" stroke="' +
          ['#96efd1', '#ffb684', '#9db5ff'][i] +
          '" stroke-width="3" points="' +
          a
            .map((x, j) =>
              [
                5 + (490 * j) / Math.max(1, a.length - 1),
                150 - (130 * (x - lo)) / (hi - lo || 1),
              ].join(','),
            )
            .join(' ') +
          '"/>',
      )
      .join('') +
    '</svg>'
  )
}
$('#reset').onclick = () => location.reload()

field(
  'text',
  'Source text',
  'Trains move commuters across the city. Peak demand puts pressure on the train network. Engineers added new trains to reduce waiting. The city also planted trees along the river. Commuters reported shorter waits on busy train routes.',
  'area',
)
slider('count', 'Sentences to keep', 2, 1, 6)
const file = document.createElement('input')
file.type = 'file'
file.accept = '.txt'
file.setAttribute('aria-label', 'Load plain text')
panel.append('Load text · up to 12,000 characters', file)
file.onchange = async () => {
  if (!file.files.length) return
  const text = await file.files[0].slice(0, 50000).text()
  if (text.length > 12000) {
    alert('Choose a shorter file.')
    return
  }
  panel.querySelector('textarea').value = text
  render()
}
function render() {
  let a = (val('text').match(/[^.!?\n]+[.!?]?/g) || [])
    .map((s) => s.trim())
    .filter(Boolean)
    .slice(0, 60)
  if (!a.length) {
    out.innerHTML = hero('Summary', 'Enter text')
    return
  }
  let words = a.map(
    (s) => new Set(s.toLowerCase().match(/[\p{L}\p{N}]{3,}/gu) || []),
  )
  let matrix = words.map((x, i) =>
    words.map((y, j) =>
      i === j
        ? 0
        : [...x].filter((w) => y.has(w)).length /
          Math.sqrt(x.size * y.size || 1),
    ),
  )
  let n = a.length,
    r = a.map(() => 1 / n),
    tot = matrix.map(sum)
  for (let k = 0; k < 30; k++)
    r = r.map(
      (_, j) =>
        0.15 / n +
        0.85 *
          sum(matrix.map((m, i) => r[i] * (tot[i] ? m[j] / tot[i] : 1 / n))),
    )
  let top = r
    .map((_, i) => i)
    .sort((i, j) => r[j] - r[i])
    .slice(0, num('count'))
    .sort((a, b) => a - b)
  out.innerHTML =
    hero('Source order preserved', top.length + ' of ' + n) +
    '<p>' +
    esc(top.map((j) => a[j]).join(' ')) +
    '</p><small>First 60 sentences · highest graph weights</small>' +
    r
      .map((x, j) => [x, j])
      .sort((a, b) => b[0] - a[0])
      .slice(0, 5)
      .map(([v, j]) =>
        bar(
          'Sentence ' + (j + 1),
          v,
          Math.max(...r),
          (100 * v).toFixed(1) + '%',
        ),
      )
      .join('')
  button(
    'Save summary',
    () => download('summary.txt', top.map((j) => a[j]).join(' ')),
    out,
  )
}

render()

function download(name, text) {
  const a = document.createElement('a')
  a.download = name
  a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }))
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 2000)
}
