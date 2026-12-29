import { useState } from 'react'
import { CATEGORIES, load, store, isComplete, sum, downloadCsv } from './records.js'

const blank = { record_type: '', category: '', amount: '', currency: 'ETB', date: '', description: '' }
const money = n => `${n.toLocaleString('en-US')} ብር`

export default function App() {
  const [initial] = useState(load)
  const [records, setRecords] = useState(initial.records)
  const [text, setText] = useState('')
  const [drafts, setDrafts] = useState([])
  const [messages, setMessages] = useState([])
  const [busy, setBusy] = useState(false)

  const warn = am => setMessages([{ code: am, am, en: '' }])

  async function analyse() {
    setBusy(true); setDrafts([]); setMessages([])
    try {
      const res = await fetch('/api/extract', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text }),
      })
      if (!res.ok) throw new Error()
      const out = await res.json()
      setMessages(out.messages)
      // A rejected entry is never offered for saving
      if (out.decision !== 'reject') setDrafts(out.records.map(r => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, v ?? '']))))
    } catch { warn('ከserver ጋር መገናኘት አልተቻለም። Server not reachable.') }
    setBusy(false)
  }

  function update(next) {
    if (!initial.ok || !store(next)) { warn('ማስቀመጥ አልተቻለም። Could not save.'); return false }
    setRecords(next); return true
  }

  function confirm() {
    const added = drafts.map(d => ({ ...d, id: crypto.randomUUID(), amount: Number(d.amount), date: d.date || null }))
    if (update([...added, ...records])) { setDrafts([]); setMessages([]); setText('') }
  }

  const edit = (i, field, value) => setDrafts(drafts.map((d, j) =>
    j !== i ? d : { ...d, [field]: value, ...(field === 'record_type' ? { category: '' } : {}) }))

  const income = sum(records, 'income'), expense = sum(records, 'expense')

  return (
    <main>
      <h1>VUNEXA FarmLog</h1>
      <p>Smarter Farming. Stronger Africa.</p>

      <section>
        <label htmlFor="entry">ምን ገዙ ወይም ሸጡ? What did you buy or sell?</label>
        <textarea id="entry" rows="3" maxLength="500" value={text} placeholder="ዛሬ ለማዳበሪያ 3,500 ብር ከፈልኩ"
          onChange={e => { setText(e.target.value); setDrafts([]); setMessages([]) }} />
        <button onClick={analyse} disabled={busy || !text.trim()}>{busy ? '...' : 'ተንትን / Analyse'}</button>
        <button className="plain" onClick={() => setDrafts([...drafts, { ...blank }])}>በእጅ ጨምር / Add manually</button>
        {messages.map(m => <p className="note" key={m.code}>{m.am} {m.en}</p>)}

        {drafts.map((d, i) => (
          <fieldset key={i}>
            <legend>{d.description || 'አዲስ መዝገብ'}</legend>
            <select aria-label="type" value={d.record_type} onChange={e => edit(i, 'record_type', e.target.value)}>
              <option value="">ዓይነት?</option><option value="expense">ወጪ / Expense</option><option value="income">ገቢ / Income</option>
            </select>
            <select aria-label="category" value={d.category} onChange={e => edit(i, 'category', e.target.value)}>
              <option value="">ምድብ?</option>
              {Object.entries(CATEGORIES[d.record_type] || {}).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <input aria-label="amount" type="number" min="0" placeholder="ብር?" value={d.amount} onChange={e => edit(i, 'amount', e.target.value)} />
            <input aria-label="date" type="date" value={d.date} onChange={e => edit(i, 'date', e.target.value)} />
            <button className="plain" onClick={() => setDrafts(drafts.filter((_, j) => j !== i))}>አስወግድ</button>
          </fieldset>
        ))}
        {drafts.length > 0 && <button onClick={confirm} disabled={!drafts.every(isComplete)}>አረጋግጥ እና አስቀምጥ / Confirm and save</button>}
      </section>

      <section className="totals">
        <div>ገቢ<strong>{money(income)}</strong></div>
        <div>ወጪ<strong>{money(expense)}</strong></div>
        <div>የጥሬ ገንዘብ ሚዛን<strong>{money(Math.round((income - expense) * 100) / 100)}</strong></div>
      </section>
      <small>ይህ ትርፍ አይደለም፤ ብድር፣ ያልተከፈለ ሽያጭ እና ያልተሸጠ ምርት አይካተቱም። This is cash balance, not profit.</small>

      <section>
        <h2>ታሪክ / History</h2>
        {records.length === 0 && <p>እስካሁን መዝገብ የለም።</p>}
        <ul>
          {records.map(r => (
            <li key={r.id}>
              <span>{r.date || 'ቀን የለም'} · {CATEGORIES[r.record_type]?.[r.category]}</span>
              <b className={r.record_type}>{r.record_type === 'income' ? '+' : '−'}{money(r.amount)}</b>
              <button className="plain" onClick={() => window.confirm('ይሰረዝ? Delete?') && update(records.filter(x => x.id !== r.id))}>ሰርዝ</button>
            </li>
          ))}
        </ul>
        <button onClick={() => downloadCsv(records)} disabled={!records.length}>CSV አውርድ</button>
        <small>መዝገቦቹ የሚቀመጡት በዚህ browser ውስጥ ብቻ ነው።</small>
      </section>
    </main>
  )
}
