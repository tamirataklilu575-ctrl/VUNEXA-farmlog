import { useState } from 'react'
import { CATEGORIES, load, store, isComplete, sum, downloadCsv } from './records.js'

const blank = { record_type: '', category: '', amount: '', currency: 'ETB', date: '', description: '' }
const EXAMPLES = {
  'Two expenses': 'I paid 3,500 ETB for fertilizer and 1,200 ETB for labor today.',
  'Amharic': 'ዛሬ ለማዳበሪያ 3,500 ብር ከፈልኩ',
  'AI suggestion': 'I paid 900 birr for compost',
  'Missing amount': 'I bought seeds',
  'Loan (not recorded)': 'I received a 10,000 birr loan',
}
const money = n => `${n.toLocaleString('en-US')} ETB`

export default function App() {
  const [initial] = useState(load)
  const [records, setRecords] = useState(initial.records)
  const [text, setText] = useState('')
  const [drafts, setDrafts] = useState([])
  const [messages, setMessages] = useState([])
  const [busy, setBusy] = useState(false)

  const warn = en => setMessages([{ code: en, en }])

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
    } catch { warn('Cannot reach the server. Please try again.') }
    setBusy(false)
  }

  function update(next) {
    if (!initial.ok || !store(next)) { warn('Could not save in this browser.'); return false }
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
      <header>
        <h1><img src="/favicon.svg" alt="" width="32" height="32" style={{ verticalAlign: 'middle', marginRight: 10 }} />VUNEXA FarmLog</h1>
        <p>Smarter Farming. Stronger Africa.</p>
      </header>

      <section>
        <label htmlFor="entry">What did you buy or sell?</label>
        <div className="examples">
  <span>Try an example:</span>
  {Object.entries(EXAMPLES).map(([name, sample]) => (
    <button key={name} className="plain" onClick={() => { setText(sample); setDrafts([]); setMessages([]) }}>{name}</button>
  ))}
</div>
        <textarea id="entry" rows="3" maxLength="500" value={text} placeholder="I bought fertilizer for 3,500 ETB today."
          onChange={e => { setText(e.target.value); setDrafts([]); setMessages([]) }} />
        <button onClick={analyse} disabled={busy || !text.trim()}>{busy ? 'Analysing…' : 'Analyse'}</button>
        <button className="plain" onClick={() => setDrafts([...drafts, { ...blank }])}>Add Manually</button>
        <small>You can type in English or Amharic. Nothing is saved until you confirm.</small>
        {messages.map(m => <p className="note" key={m.code}>{m.en}</p>)}

        {drafts.map((d, i) => (
          <fieldset key={i}>
            <legend>{d.description || 'New record'}{d.ai_suggested && ' · AI suggested category, please check'}</legend>
            <select aria-label="Type" value={d.record_type} onChange={e => edit(i, 'record_type', e.target.value)}>
              <option value="">Type</option><option value="expense">Expense</option><option value="income">Income</option>
            </select>
            <select aria-label="Category" value={d.category} onChange={e => edit(i, 'category', e.target.value)}>
              <option value="">Category</option>
              {Object.entries(CATEGORIES[d.record_type] || {}).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <input aria-label="Amount in ETB" type="number" min="0" placeholder="Amount (ETB)" value={d.amount} onChange={e => edit(i, 'amount', e.target.value)} />
            <input aria-label="Date" type="date" value={d.date} onChange={e => edit(i, 'date', e.target.value)} />
            <button className="plain" onClick={() => setDrafts(drafts.filter((_, j) => j !== i))}>Remove</button>
          </fieldset>
        ))}
        {drafts.length > 0 && <button onClick={confirm} disabled={!drafts.every(isComplete)}>Confirm and Save</button>}
      </section>

      <section className="totals">
        <div>Income<strong className="income">{money(income)}</strong></div>
        <div>Expenses<strong className="expense">{money(expense)}</strong></div>
        <div>Cash Balance<strong>{money(Math.round((income - expense) * 100) / 100)}</strong></div>
      </section>
      <small>Cash balance is not profit. Loans, unpaid sales and unsold harvest are not included.</small>
      {records.some(r => r.record_type === 'expense') && (
  <section>
    <h2>Where the money went</h2>
    {Object.entries(CATEGORIES.expense).map(([key, name]) => {
      const total = sum(records.filter(r => r.category === key), 'expense')
      return total > 0 && (
        <div className="bar" key={key}>
          <span>{name}: {money(total)} ({Math.round(total / expense * 100)}%)</span>
          <i style={{ width: `${total / expense * 100}%` }} />
        </div>
      )
    })}
  </section>
)}

      <section>
        <h2>Transaction History</h2>
        {records.length === 0 && <p>No transactions yet.</p>}
        <ul>
          {records.map(r => (
            <li key={r.id}>
              <span>{r.date || 'No date'} · {CATEGORIES[r.record_type]?.[r.category]}</span>
              <b className={r.record_type}>{r.record_type === 'income' ? '+' : '−'}{money(r.amount)}</b>
              <button className="plain" onClick={() => window.confirm('Delete this transaction?') && update(records.filter(x => x.id !== r.id))}>Delete</button>
            </li>
          ))}
        </ul>
        <button onClick={() => downloadCsv(records)} disabled={!records.length}>Export CSV</button>
        <small>Records are stored only in this browser.</small>
      </section>
    </main>
  )
}
