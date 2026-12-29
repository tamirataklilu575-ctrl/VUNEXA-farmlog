export const CATEGORIES = {
  expense: { seeds: 'ዘር', fertilizer: 'ማዳበሪያ', pesticide: 'ፀረ-ተባይ', labor: 'ጉልበት', meals: 'ምግብ', transport: 'መጓጓዣ',
    irrigation: 'መስኖ', equipment: 'መሣሪያ', land_rent: 'የመሬት ኪራይ', feed: 'መኖ', veterinary: 'የእንስሳት ሕክምና', other: 'ሌላ' },
  income: { crop_sales: 'የሰብል ሽያጭ', livestock_sales: 'የእንስሳት ሽያጭ', livestock_product_sales: 'የእንስሳት ተዋጽኦ',
    equipment_rental: 'የመሣሪያ ኪራይ', other: 'ሌላ' },
}
const KEY = 'farmlog-records-v1'
export function load() {
  try { return { records: JSON.parse(localStorage.getItem(KEY) || '[]'), ok: true } }
  catch { return { records: [], ok: false } }
}
export function store(records) {
  try { localStorage.setItem(KEY, JSON.stringify(records)); return true } catch { return false }
}
export const isComplete = r => Boolean(CATEGORIES[r.record_type]?.[r.category]) && Number(r.amount) > 0
export const sum = (records, type) => records.filter(r => r.record_type === type).reduce((t, r) => t + Math.round(r.amount * 100), 0) / 100

export function downloadCsv(records) {
  const cols = ['date', 'record_type', 'category', 'amount', 'currency', 'description']
  const cell = v => {
    let s = String(v ?? '')
    if (/^[=+\-@]/.test(s)) s = "'" + s // stop spreadsheet formulas
    return `"${s.replaceAll('"', '""')}"`
  }
  const text = [cols.join(','), ...records.map(r => cols.map(c => cell(r[c])).join(','))].join('\r\n')
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob(['\ufeff' + text], { type: 'text/csv;charset=utf-8' }))
  a.download = 'farmlog.csv'
  a.click()
  URL.revokeObjectURL(a.href)
}
