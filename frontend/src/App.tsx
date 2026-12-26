import { useState } from 'react'
import { flag, history, predict, type HistoryItem, type Prediction, type Reason } from './api'
import { strings, type Lang } from './i18n'

/** Splits the message into plain and highlighted parts. Rendered as text, never as HTML. */
function Highlighted({ text, reasons }: { text: string; reasons: Reason[] }) {
  // The API counts Unicode code points, so index by code point, not by UTF-16 unit.
  const chars = Array.from(text)
  const mark: ('' | 'spam' | 'ham')[] = chars.map(() => '')
  for (const r of [...reasons].reverse())
    for (const [s, e] of r.spans) mark.fill(r.direction, s, e)
  const parts: { t: string; m: string }[] = []
  chars.forEach((c, i) => {
    const last = parts[parts.length - 1]
    if (last && last.m === mark[i]) last.t += c
    else parts.push({ t: c, m: mark[i] })
  })
  return <p className="message">{parts.map((p, i) => (p.m ? <mark key={i} className={p.m}>{p.t}</mark> : p.t))}</p>
}

/** Never shows 0% or 100%: a linear model on short text is not that certain. */
const percent = (p: number) => (p > 0.99 ? '>99%' : p < 0.01 ? '<1%' : `${Math.round(p * 100)}%`)

export default function App() {
  const [lang, setLang] = useState<Lang>('en')
  const [text, setText] = useState('')
  const [checked, setChecked] = useState('')
  const [result, setResult] = useState<Prediction | null>(null)
  const [items, setItems] = useState<HistoryItem[]>([])
  const [state, setState] = useState<'idle' | 'busy' | 'error'>('idle')
  const t = strings[lang]

  async function submit() {
    setState('busy')
    try {
      const r = await predict(text)
      setResult(r); setChecked(text); setItems(await history()); setState('idle')
    } catch { setResult(null); setState('error') }
  }
  async function report(id: string) { await flag(id); setItems(await history()) }

  return (
    <main lang={lang}>
      <header>
        <h1>{t.title}</h1>
        <nav aria-label="Language">
          {(['en', 'ru', 'kk'] as Lang[]).map(l => (
            <button key={l} aria-pressed={l === lang} onClick={() => setLang(l)}>{{ en: 'EN', ru: 'RU', kk: 'KZ' }[l]}</button>
          ))}
        </nav>
      </header>
      <p>{t.intro}</p>
      <label htmlFor="sms">{t.input}</label>
      <textarea id="sms" rows={4} maxLength={1000} value={text} onChange={e => setText(e.target.value)} />
      <div className="row">
        <button className="primary" disabled={!text.trim() || state === 'busy'} onClick={submit}>
          {state === 'busy' ? t.checking : t.check}
        </button>
        <small>{t.privacy}</small>
      </div>
      <div aria-live="polite">
        {state === 'error' && <p role="alert" className="warn">{t.error}</p>}
        {result && (
          <section className="result">
            <h2 data-label={result.label}>{t[result.label]}</h2>
            {result.probability === null ? <p className="warn">{t.notEvaluated}</p> : (<>
              <p>{t.probability}: <strong>{percent(result.probability)}</strong></p>
              <Highlighted text={checked} reasons={result.explanation} />
              <h3>{t.why}</h3>
              <ul>{result.explanation.map(r => (
                <li key={r.feature}><b>{r.feature}</b> <span>{r.direction === 'spam' ? t.toSpam : t.toHam}</span></li>
              ))}</ul>
            </>)}
            <small>{t.note}</small>
          </section>
        )}
      </div>
      {items.length > 0 && (
        <section>
          <h3>{t.history}</h3>
          <ul className="history">{items.map(i => (
            <li key={i.id}>
              <time>{new Date(i.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time>
              <span>{t[i.label]}{i.probability !== null && `, ${percent(i.probability)}`}</span>
              {i.flagged_incorrect ? <em>{t.reported}</em> : <button onClick={() => report(i.id)}>{t.wrong}</button>}
            </li>
          ))}</ul>
        </section>
      )}
    </main>
  )
}
