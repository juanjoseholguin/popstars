import '@fontsource/shrikhand'; import '@fontsource-variable/instrument-sans'; import './style.css'
import { createCream } from './cream.js'
const $ = (s) => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion: reduce)').matches
const F = [
  { id: 'strawberry', name: 'Strawberry', price: 3.5, bg: '#f4a9b1', ink: '#8d0c1f', text: 'Ripe strawberries, sweet cream and a ripple of jam we cook in the shop.' },
  { id: 'mango', name: 'Mango', price: 3.5, bg: '#ffcf70', ink: '#8a3b00', text: 'Mango blended into cream, with a sharp passion fruit ripple.' },
  { id: 'coconut', name: 'Coconut', price: 4, bg: '#f6e7d2', ink: '#4a2010', text: 'Coconut cream and cherry, with the top dipped in dark chocolate.' },
  { id: 'berry', name: 'Blackberry', price: 3.8, bg: '#cdb0df', ink: '#3d0f58', text: 'Wild blackberries folded in by hand, so every pop marbles its own way.' },
  { id: 'pistachio', name: 'Pistachio', price: 4, bg: '#cfdcaa', ink: '#2f4312', text: 'Roasted pistachio cream with the nuts left in, because you came for the nuts.' },
]
const money = (n) => '$' + (Number.isInteger(n) ? n : n.toFixed(2)), img = (f) => `/i/${f.id}.webp`
const store = { get() { try { return JSON.parse(localStorage.popstars2 || '[]').filter((i) => F[i]).slice(0, 6) } catch { return [] } }, set(v) { try { localStorage.popstars2 = JSON.stringify(v) } catch { /* private mode */ } } }
let cur = 0, box = store.get()

createCream($('#cream'), $('#smooth')).catch(() => $('.hero').classList.add('still'))

/* flavours */
$('#pick').innerHTML = F.map((f, i) => `<button role="radio" data-i="${i}" aria-label="${f.name}" style="--b:${f.bg}"><img src="${img(f)}" alt=""/></button>`).join('')
function show(i, dir = 1) {
  cur = (i + F.length) % F.length; const f = F[cur], s = $('#flavours'); s.style.setProperty('--bg', f.bg); s.style.setProperty('--ink', f.ink)
  $('#fn').textContent = f.name; $('#fd').textContent = f.text; $('#fp').textContent = money(f.price)
  document.querySelectorAll('#pick button').forEach((b, k) => { b.setAttribute('aria-checked', k === cur); b.tabIndex = k === cur ? 0 : -1 })
  const el = Object.assign(new Image(), { src: img(f), alt: `${f.name} cream pop`, draggable: false }), sp = $('#sp'), old = [...sp.children]; sp.append(el)
  if (calm) { old.forEach((o) => o.remove()); return }
  el.animate([{ transform: `translateX(${70 * dir}vw) rotate(${50 * dir}deg)` }, { transform: 'none' }], { duration: 750, easing: 'cubic-bezier(.2,1.25,.35,1)' })
  old.forEach((o) => { o.animate([{}, { transform: `translateX(${-70 * dir}vw) rotate(${-50 * dir}deg)` }], { duration: 420, easing: 'cubic-bezier(.5,0,.8,.4)', fill: 'forwards' }).onfinish = () => o.remove() })
}
$('#pick').onclick = (e) => { const b = e.target.closest('button'); if (b && +b.dataset.i !== cur) show(+b.dataset.i, +b.dataset.i > cur ? 1 : -1) }
$('#pick').onkeydown = (e) => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); show(cur + d, d); document.querySelectorAll('#pick button')[cur].focus() } }
let x0 = null; const sp = $('#sp'); sp.onpointerdown = (e) => { x0 = e.clientX; sp.setPointerCapture(e.pointerId) }
sp.onpointermove = (e) => { const im = sp.lastElementChild; if (x0 === null) { if (!calm) im.style.rotate = ((e.clientX / innerWidth - .5) * 14).toFixed(1) + 'deg'; return } im.style.translate = (e.clientX - x0) + 'px 0'; im.style.rotate = (e.clientX - x0) / 14 + 'deg' }
const up = (e) => { if (x0 === null) return; const d = e.clientX - x0, im = sp.lastElementChild; x0 = null; if (Math.abs(d) > 70) show(cur + (d < 0 ? 1 : -1), d < 0 ? 1 : -1); else { im.style.translate = ''; im.style.rotate = '' } }; sp.onpointerup = up; sp.onpointercancel = up
show(0); $('#add').onclick = () => put(cur, $('#sp').lastElementChild)

/* box */
$('#chips').innerHTML = F.map((f, i) => `<button data-i="${i}" style="--b:${f.bg};--k:${f.ink}"><img src="${img(f)}" alt=""/>${f.name}</button>`).join('')
$('#chips').onclick = (e) => { const b = e.target.closest('button'); if (b) put(+b.dataset.i, b.querySelector('img')) }
function put(i, from) {
  if (box.length >= 6) { $('#hint').textContent = 'The box is full. Take one out to swap it.'; $('#open').animate([{ transform: 'rotate(-4deg)' }, { transform: 'rotate(4deg)' }, {}], 220); return }
  box.push(i); draw(); const k = box.length - 1, a = from.getBoundingClientRect(), slot = $('#tray').children[k], t = slot.getBoundingClientRect(), seen = t.top < innerHeight && t.bottom > 0, b = seen ? t : $('#open').getBoundingClientRect()
  if (calm) return
  const g = Object.assign(new Image(), { src: img(F[i]), className: 'fly' }); Object.assign(g.style, { left: a.left + 'px', top: a.top + 'px', width: a.width + 'px', height: a.height + 'px' }); document.body.append(g); if (seen) slot.firstElementChild.style.opacity = 0
  const s = seen ? b.height / a.height : .06; g.animate([{ transform: 'none' }, { transform: `translate(${(b.left + b.width / 2 - a.left - a.width / 2) * .5}px,${(b.top + b.height / 2 - a.top - a.height / 2) * .5 - 90}px) rotate(20deg) scale(${(1 + s) / 2})` }, { transform: `translate(${b.left + b.width / 2 - a.left - a.width / 2}px,${b.top + b.height / 2 - a.top - a.height / 2}px) scale(${s})` }], { duration: 520, easing: 'cubic-bezier(.4,0,.3,1)' }).onfinish = () => { g.remove(); if (slot.firstElementChild) slot.firstElementChild.style.opacity = ''; $('#count').animate([{ transform: 'scale(1.5)' }, {}], 220) }
}
function draw() {
  store.set(box); $('#count').textContent = box.length + '/6'
  $('#tray').innerHTML = Array.from({ length: 6 }, (_, k) => box[k] === undefined ? '<span></span>' : `<button data-k="${k}" aria-label="Take out ${F[box[k]].name}"><img src="${img(F[box[k]])}" alt=""/></button>`).join('')
  $('#total').textContent = money(box.reduce((s, i) => s + F[i].price, 0)); $('#send').disabled = box.length < 6
  $('#hint').textContent = box.length < 6 ? `${6 - box.length} more to go.` : 'Ready to order.'
}
$('#tray').onclick = (e) => { const b = e.target.closest('button'); if (b) { box.splice(+b.dataset.k, 1); draw() } }
$('#mix').onclick = () => { const o = F.map((_, i) => i).sort(() => Math.random() - .5); box = [...o, o[0]]; draw() }
$('#open').onclick = () => $('#box').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' })
const now = new Date(), first = Math.ceil((now.getHours() * 60 + now.getMinutes() + 25) / 20) * 20, at = (m) => `${(Math.floor(m / 60) + 11) % 12 + 1}:${String(m % 60).padStart(2, '0')} ${m % 1440 < 720 ? 'am' : 'pm'}`
const open = first >= 660 && first <= 1180 ? first : 660; $('#slots').innerHTML = [0, 1, 2, 3].map((k) => `<label><input type="radio" name="s" value="${at(open + k * 20)}" ${k ? '' : 'checked'}/>${at(open + k * 20)}</label>`).join('')
if (first > 1180) $('#order legend').textContent = 'Pickup tomorrow'
$('#order').onsubmit = (e) => { e.preventDefault(); if (box.length < 6) return; const n = {}; box.forEach((i) => { n[F[i].name] = (n[F[i].name] || 0) + 1 })
  const m = `Hi Popstars! A box for ${$('#who').value.trim()}: ${Object.entries(n).map(([k, v]) => `${v} ${k}`).join(', ')}. ${$('#order legend').textContent} at ${new FormData($('#order')).get('s')}. Total ${$('#total').textContent}.`
  window.open('https://wa.me/?text=' + encodeURIComponent(m), '_blank', 'noopener'); $('#hint').textContent = 'WhatsApp opened with your order written. Send it to confirm.' }
draw()

/* photos drift a little */
if (!calm) { const P = [...document.querySelectorAll('.photo img')], H = [$('.h1'), $('.h2')]; let q = 0; const run = () => { q = 0; const h = innerHeight; P.forEach((p) => { const r = p.parentElement.getBoundingClientRect(); if (r.top < h && r.bottom > 0) p.style.translate = `0 ${((r.top + r.height / 2 - h / 2) / h * -7).toFixed(2)}%` }); if (scrollY < h) H.forEach((m, i) => { m.style.translate = `0 ${scrollY * (i ? -.28 : -.12)}px`; m.style.rotate = scrollY / h * (i ? -16 : 12) + 'deg' }) }; addEventListener('scroll', () => { q ||= requestAnimationFrame(run) }, { passive: true }); run() }
addEventListener('scroll', () => document.body.classList.toggle('past', scrollY > innerHeight * .8), { passive: true })

/* ingredients */
const IN = [
  ['Sliced fruit is set against the mould first, so you see it before you taste it.', ['Strawberries', 'Cream', 'Whole milk', 'Cane sugar', 'Lemon'], 'Contains milk.'],
  ['Cut in cubes and left chunky. The black dots are passion fruit seeds, and you can eat them.', ['Mango', 'Passion fruit', 'Cream', 'Cane sugar', 'Lime'], 'Contains milk.'],
  ['Frozen first, dipped second. That is why the chocolate cracks.', ['Coconut cream', 'Cherry', 'Dark chocolate', 'Grated coconut'], 'Contains coconut. May contain milk.'],
  ['The fruit goes in last and gets stirred twice. A third time and it all turns purple.', ['Blackberries', 'Cream', 'Whole milk', 'Cane sugar', 'Vanilla'], 'Contains milk.'],
  ['Roasted here, chopped by hand and pressed on while the cream is still soft.', ['Pistachios', 'Cream', 'Whole milk', 'Cane sugar', 'Sea salt'], 'Contains milk and nuts.'],
]
$('#itabs').innerHTML = F.map((f, i) => `<button role="tab" data-i="${i}"><span>${f.name}</span></button>`).join('')
function inside(i) { const f = F[i], s = $('#inside'); s.style.setProperty('--bg', f.bg); s.style.setProperty('--ink2', f.ink); $('#itx').textContent = IN[i][0]; $('#ili').innerHTML = IN[i][1].map((x) => `<li>${x}</li>`).join(''); $('#ial').textContent = IN[i][2]
  document.querySelectorAll('#itabs button').forEach((b, k) => b.setAttribute('aria-selected', k === i)); const p = $('#ipop'); p.src = img(f); p.alt = `${f.name} cream pop`; if (!calm) p.animate([{ transform: 'translateY(60px) rotate(26deg)', opacity: 0 }, {}], { duration: 520, easing: 'cubic-bezier(.2,1.3,.35,1)' }) }
$('#itabs').onclick = (e) => { const b = e.target.closest('button'); if (b) inside(+b.dataset.i) }; inside(3)
/* the trip home */
const trip = () => { const m = +$('#far').value; $('#mins').textContent = m + ' minutes'; $('#melt').textContent = m <= 15 ? 'You’re fine. The box keeps them hard for about twenty.' : m <= 35 ? 'Ask for the ice bag. It’s free and it buys you half an hour.' : 'Ice bag, and eat one on the way. We won’t tell the other five.' }
$('#far').oninput = trip; trip()
