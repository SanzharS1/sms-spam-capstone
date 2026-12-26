export type Label = 'spam' | 'ham' | 'not_evaluated'
export interface Reason { feature: string; contribution: number; direction: 'spam' | 'ham'; spans: [number, number][] }
export interface Prediction {
  id: string; label: Label; probability: number | null; threshold: number
  explanation: Reason[]; language: string; language_evaluated: boolean; model_version: string
}
export interface HistoryItem { id: string; created_at: string; label: Label; probability: number | null; flagged_incorrect: boolean }

const URL = '/api/v1/predictions'

export async function predict(text: string): Promise<Prediction> {
  const r = await fetch(URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text }) })
  if (!r.ok) throw new Error(String(r.status))
  return r.json()
}
export const history = async (): Promise<HistoryItem[]> => (await fetch(URL)).json()
export const flag = (id: string) => fetch(`${URL}/${id}/flag`, { method: 'POST' })
