import React, { useEffect, useMemo, useRef, useState } from 'react'
import Plot from 'react-plotly.js'

const MODULES = [
  { id: 1, label: '📊 1. Executive Dashboard', title: 'Executive Dashboard', color: '#C084FC' },
  { id: 2, label: '📈 2. Monthly Sales Revenue', title: 'Monthly Sales Revenue Analysis', color: '#22D3EE' },
  { id: 3, label: '🏆 3. Top Products & Countries', title: 'Top Products and Countries', color: '#F472B6' },
  { id: 4, label: '🎯 4. RFM Customer Segmentation', title: 'RFM Customer Segmentation', color: '#34D399' },
  { id: 5, label: '🥧 5. Revenue by Segment', title: 'Revenue Contribution by Segment', color: '#FB923C' },
  { id: 6, label: '🔮 6. 3-Month Moving Avg Forecast', title: 'Three-Month Moving Average (3-MMA) Revenue Forecast', color: '#C084FC' },
  { id: 7, label: '📏 7. Forecast Accuracy (MAE & MAPE)', title: 'Forecast Accuracy Evaluation (MAE & MAPE)', color: '#FBBF24' },
  { id: 8, label: '💡 8. Business Recommendations', title: 'Data-Driven Business Recommendations', color: '#34D399' },
]

const SEG_COLORS = {
  Champions: '#34D399',
  'Loyal Customers': '#22D3EE',
  'Potential Loyalists': '#C084FC',
  'Other Customers': '#FB923C',
  'At Risk': '#FBBF24',
  Hibernating: '#F472B6',
}

const fmtCur = (v) => {
  if (Math.abs(v) >= 1e6) return `£${(v / 1e6).toFixed(2)}M`
  if (Math.abs(v) >= 1e3) return `£${(v / 1e3).toFixed(1)}K`
  return `£${Number(v).toFixed(2)}`
}

const baseLayout = (title, titleColor = '#22D3EE', height = 420) => ({
  title: { text: title, font: { color: titleColor, size: 18 } },
  height,
  paper_bgcolor: '#202124',
  plot_bgcolor: '#202124',
  font: { size: 14, color: '#D4D4D8' },
  xaxis: { gridcolor: 'rgba(255,255,255,0.08)' },
  yaxis: { gridcolor: 'rgba(255,255,255,0.08)' },
  margin: { t: 55, r: 20, b: 50, l: 65 },
  autosize: true,
})

const Module4Scatter = React.memo(function Module4Scatter({ scatter }) {
  const plotData = useMemo(
    () =>
      Object.keys(SEG_COLORS).map((seg) => {
        const pts = scatter.filter((p) => p.Segment === seg)
        return {
          x: pts.map((p) => p.Recency),
          y: pts.map((p) => p.Frequency),
          mode: 'markers',
          type: 'scattergl',
          name: seg,
          marker: { color: SEG_COLORS[seg], size: 7 },
        }
      }),
    [scatter]
  )
  const plotLayout = useMemo(() => baseLayout('Recency vs. Frequency', '#22D3EE', 400), [])
  return <Plot data={plotData} layout={plotLayout} useResizeHandler style={{ width: '100%' }} />
})

function SearchableCountrySelect({ countries, value, onChange }) {
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [hi, setHi] = useState(0)
  const options = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = ['All Countries', ...(countries || [])]
    return q ? list.filter((c) => c.toLowerCase().includes(q)) : list
  }, [countries, query])

  const selectItem = (item) => {
    onChange(item === 'All Countries' ? '' : item)
    setQuery('')
    setOpen(false)
  }

  return (
    <div className="combo-wrap">
      <div className="combo-input-row">
        <input
          className="filter-input"
          placeholder={value || 'All Countries (type to search...)'}
          value={open ? query : (value || '')}
          onFocus={() => { setOpen(true); setHi(0) }}
          onBlur={() => setTimeout(() => setOpen(false), 150)}
          onChange={(e) => { setQuery(e.target.value); setOpen(true); setHi(0) }}
          onKeyDown={(e) => {
            if (!open) return
            if (e.key === 'ArrowDown') { e.preventDefault(); setHi((h) => Math.min(h + 1, options.length - 1)) }
            else if (e.key === 'ArrowUp') { e.preventDefault(); setHi((h) => Math.max(h - 1, 0)) }
            else if (e.key === 'Enter' && options[hi]) { e.preventDefault(); selectItem(options[hi]) }
            else if (e.key === 'Escape') { setOpen(false) }
          }}
        />
        {value && (
          <button type="button" className="combo-clear" title="Clear country" onClick={() => selectItem('All Countries')}>×</button>
        )}
      </div>
      {open && (
        <div className="combo-menu">
          {options.map((c, idx) => (
            <div key={c} className={`combo-item${idx === hi ? ' hi' : ''}`} onMouseDown={() => selectItem(c)}>
              {c}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function KpiCards({ cards }) {
  return (
    <div className="kpi-grid">
      {cards.map(([c, ico, lbl, val]) => (
        <div key={lbl} className={`kpi-card kpi-${c}`}>
          <div className="kpi-header">
            <span className="kpi-icon">{ico}</span>
            <span className="kpi-label">{lbl}</span>
          </div>
          <div className="kpi-val">{val}</div>
        </div>
      ))}
    </div>
  )
}

export default function App() {
  const [meta, setMeta] = useState(null)
  const [activeMod, setActiveMod] = useState(1)
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [selectedCountry, setSelectedCountry] = useState('')
  const [selectedSegment, setSelectedSegment] = useState('')
  const [topN, setTopN] = useState(10)
  const [excludeUk, setExcludeUk] = useState(false)
  const cacheKey = useMemo(
    () => `${activeMod}|${startDate}|${endDate}|${selectedCountry}|${selectedSegment}|${topN}|${excludeUk}`,
    [activeMod, startDate, endDate, selectedCountry, selectedSegment, topN, excludeUk]
  )
  const [visited, setVisited] = useState({ 1: true })
  const [dataMap, setDataMap] = useState({})
  const cacheRef = useRef({})

  useEffect(() => {
    fetch('/api/meta')
      .then((r) => r.json())
      .then((m) => {
        setMeta(m)
        setStartDate(m.min_date)
        setEndDate(m.max_date)
      })
  }, [])

  useEffect(() => {
    setVisited((prev) => (prev[activeMod] ? prev : { ...prev, [activeMod]: true }))
  }, [activeMod])

  useEffect(() => {
    if (!startDate || !endDate) return
    if (cacheRef.current[cacheKey]) {
      setDataMap((prev) => ({ ...prev, [activeMod]: cacheRef.current[cacheKey] }))
      return
    }
    const params = new URLSearchParams({ start_date: startDate, end_date: endDate, top_n: String(topN), exclude_uk: String(excludeUk) })
    if (selectedCountry) params.set('countries', selectedCountry)
    if (selectedSegment) params.set('segments', selectedSegment)
    fetch(`/api/module/${activeMod}?${params.toString()}`)
      .then((r) => r.json())
      .then((res) => {
        cacheRef.current[cacheKey] = res
        setDataMap((prev) => ({ ...prev, [activeMod]: res }))
      })
  }, [activeMod, cacheKey, startDate, endDate, selectedCountry, selectedSegment, topN, excludeUk])

  const data = dataMap[activeMod] || null

  const modMeta = MODULES[activeMod - 1]

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sb-title">📊 Retail Intelligence</div>
        <div className="sb-sub">PDS Engineering Project</div>
        <hr className="divider" />
        <div className="nav-list">
          {MODULES.map((m) => (
            <button
              key={m.id}
              className={`nav-btn${activeMod === m.id ? ' active' : ''}`}
              onClick={() => setActiveMod(m.id)}
            >
              {m.label}
            </button>
          ))}
        </div>
        <hr className="divider" />
        <div className="filters-title">Interactive Filters</div>
        <div className="filter-group">
          <label className="filter-label">Start Date</label>
          <input className="filter-input" type="date" value={startDate} min={meta?.min_date} max={meta?.max_date} onChange={(e) => setStartDate(e.target.value)} />
        </div>
        <div className="filter-group">
          <label className="filter-label">End Date</label>
          <input className="filter-input" type="date" value={endDate} min={meta?.min_date} max={meta?.max_date} onChange={(e) => setEndDate(e.target.value)} />
        </div>
        <div className="filter-group">
          <label className="filter-label">Country (All if empty)</label>
          <SearchableCountrySelect countries={meta?.countries} value={selectedCountry} onChange={setSelectedCountry} />
        </div>
        <div className="filter-group">
          <label className="filter-label">Customer Segment (All if empty)</label>
          <select className="filter-select" value={selectedSegment} onChange={(e) => setSelectedSegment(e.target.value)}>
            <option value="">All Segments</option>
            {meta?.segments.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </aside>

      <main className="main">
        <h1 className="main-title">Retail Sales Intelligence & Business Insights</h1>
        <div className="main-cap">
          {data?.header
            ? `Showing ${data.header.transactions.toLocaleString()} transactions from ${data.header.start_date} to ${data.header.end_date} across ${data.header.countries} country/region labels.`
            : 'Loading...'}
        </div>

        <div className="mod-heading" style={{ color: modMeta.color, borderLeft: `4px solid ${modMeta.color}` }}>
          {modMeta.title}
        </div>

        {activeMod === 1 && data?.kpis && (
          <>
            <KpiCards cards={[
              ['purple', '💰', 'Total Revenue', fmtCur(data.kpis.total_rev)],
              ['pink', '🛒', 'Total Orders', data.kpis.total_orders.toLocaleString()],
              ['emerald', '📦', 'Units Sold', data.kpis.total_units.toLocaleString()],
              ['orange', '👥', 'Active Customers', data.kpis.active_customers.toLocaleString()],
              ['cyan', '💎', 'Avg Order Value', `£${data.kpis.aov.toFixed(2)}`],
            ]} />
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginBottom: '1rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.25rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.5, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> 1 December 2010 – 9 December 2011 &nbsp;|&nbsp;{' '}
                <b>Coverage:</b> {meta?.countries?.length ?? 38} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <span style={{ color: '#A1A1AA' }}>India is not included in this dataset.</span>
              </div>
            </div>
            <div className="grid-2-1">
              <div className="chart-box">
                <Plot
                  data={[{ x: data.monthly.map((d) => d.YearMonth), y: data.monthly.map((d) => d.Revenue), type: 'scatter', mode: 'lines', fill: 'tozeroy', line: { color: '#a855f7', width: 3 }, fillcolor: 'rgba(168,85,247,0.22)' }]}
                  layout={baseLayout('Monthly Revenue Trend', '#22D3EE', 420)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
              <div className="chart-box">
                <Plot
                  data={[{ x: data.top_countries.map((d) => d.TotalRevenue).reverse(), y: data.top_countries.map((d) => d.Country).reverse(), type: 'bar', orientation: 'h', marker: { color: '#F472B6' } }]}
                  layout={baseLayout('Top Countries by Revenue', '#F472B6', 420)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
            </div>
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 2 && data?.monthly && (
          <>
            <div className="chart-box">
              <Plot
                data={[{ x: data.monthly.map((d) => d.YearMonth), y: data.monthly.map((d) => d.Revenue), type: 'bar', marker: { color: data.monthly.map((d) => (d.IsComplete ? '#34D399' : '#FBBF24')) } }]}
                layout={baseLayout('Monthly Revenue (Complete vs. Incomplete Months)', '#22D3EE', 420)}
                useResizeHandler style={{ width: '100%' }}
              />
            </div>
            <div className="grid-2">
              <div className="chart-box">
                <Plot
                  data={[{ x: data.monthly.slice(1).map((d) => d.YearMonth), y: data.monthly.slice(1).map((d) => d['MoM_Growth_%']), type: 'bar', marker: { color: data.monthly.slice(1).map((d) => (d['MoM_Growth_%'] >= 0 ? '#34D399' : '#F472B6')) } }]}
                  layout={baseLayout('Month-over-Month Revenue Growth (%)', '#34D399', 380)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
              <div className="chart-box">
                <Plot
                  data={[{ x: data.dow.map((d) => d.DayName), y: data.dow.map((d) => d.TotalRevenue), type: 'bar', marker: { color: '#C084FC' } }]}
                  layout={baseLayout('Revenue by Day of Week', '#C084FC', 380)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
            </div>
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 3 && data?.top_prod_rev && (
          <>
            <KpiCards cards={[
              ['purple', '🏆', 'Top Product Revenue', fmtCur(data.top_prod_rev_val)],
              ['cyan', '📦', 'Max Units (Single SKU)', data.max_units.toLocaleString()],
              ['emerald', '🌍', 'Active Countries', data.header.countries.toLocaleString()],
              ['pink', '🛍️', 'Unique Products', data.unique_products.toLocaleString()],
            ]} />
            <div style={{ display: 'flex', gap: '1.5rem', marginBottom: '1rem', alignItems: 'center' }}>
              <label>Top N: <input type="range" min="5" max="25" value={topN} onChange={(e) => setTopN(Number(e.target.value))} /> {topN}</label>
              <label><input type="checkbox" checked={excludeUk} onChange={(e) => setExcludeUk(e.target.checked)} /> Exclude United Kingdom</label>
            </div>
            <div className="grid-2">
              <div className="chart-box">
                <Plot
                  data={[{ x: data.top_prod_rev.map((d) => d.Revenue).reverse(), y: data.top_prod_rev.map((d) => d.Description).reverse(), type: 'bar', orientation: 'h', marker: { color: '#C084FC' } }]}
                  layout={baseLayout(`Top ${topN} Products by Revenue`, '#C084FC', 420)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
              <div className="chart-box">
                <Plot
                  data={[{ x: data.top_prod_qty.map((d) => d.Units).reverse(), y: data.top_prod_qty.map((d) => d.Description).reverse(), type: 'bar', orientation: 'h', marker: { color: '#22D3EE' } }]}
                  layout={baseLayout(`Top ${topN} Products by Units Sold`, '#22D3EE', 420)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
            </div>
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 4 && data?.summary && (
          <>
            <KpiCards cards={[
              ['purple', '👥', 'Segmented Customers', data.kpis.count.toLocaleString()],
              ['cyan', '⏱️', 'Avg Recency (Days)', data.kpis.avg_recency.toFixed(1)],
              ['emerald', '🔁', 'Avg Frequency', data.kpis.avg_frequency.toFixed(1)],
              ['pink', '💎', 'Avg Monetary', `£${data.kpis.avg_monetary.toFixed(2)}`],
            ]} />
            <div className="grid-2">
              <div className="chart-box">
                <Plot
                  data={[{ x: data.summary.map((d) => d.Segment), y: data.summary.map((d) => d.Customers), type: 'bar', marker: { color: data.summary.map((d) => SEG_COLORS[d.Segment] || '#22D3EE') } }]}
                  layout={baseLayout('Customer Count by RFM Segment', '#34D399', 400)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
              <div className="chart-box">
                <Module4Scatter scatter={data.scatter} />
              </div>
            </div>
            <div className="dark-table-wrap">
              <table>
                <thead><tr><th>Segment</th><th>Customers</th><th>Avg Recency</th><th>Avg Frequency</th><th>Avg Monetary</th><th>Total Monetary</th></tr></thead>
                <tbody>
                  {data.summary.map((r) => (
                    <tr key={r.Segment}>
                      <td>{r.Segment}</td><td>{r.Customers}</td><td>{r.Avg_Recency.toFixed(1)}</td>
                      <td>{r.Avg_Frequency.toFixed(1)}</td><td>£{r.Avg_Monetary.toFixed(2)}</td><td>£{r.Total_Monetary.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 5 && data?.seg_rev && (
          <>
            <div className="grid-2">
              <div className="chart-box">
                <Plot
                  data={[{
                    labels: data.seg_rev.map((d) => d.Segment),
                    values: data.seg_rev.map((d) => d.Total_Revenue),
                    type: 'pie',
                    hole: 0.45,
                    marker: { colors: data.seg_rev.map((d) => SEG_COLORS[d.Segment] || '#22D3EE') },
                    texttemplate: '<b>%{percent}</b>',
                    textfont: { size: 15, color: '#FFFFFF' },
                    insidetextfont: { size: 15, color: '#FFFFFF' },
                    outsidetextfont: { size: 15, color: '#FFFFFF' },
                  }]}
                  layout={baseLayout('Revenue Share by Customer Segment', '#FB923C', 420)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
              <div className="chart-box">
                <Plot
                  data={[{ x: data.seg_rev.map((d) => d.Segment), y: data.seg_rev.map((d) => d.Total_Revenue), type: 'bar', marker: { color: data.seg_rev.map((d) => SEG_COLORS[d.Segment] || '#C084FC') } }]}
                  layout={baseLayout('Total Revenue by Segment', '#C084FC', 420)}
                  useResizeHandler style={{ width: '100%' }}
                />
              </div>
            </div>
            <div className="dark-table-wrap">
              <table>
                <thead><tr><th>Segment</th><th>Customers</th><th>Total Revenue</th><th>Avg Customer Value</th><th>Revenue Share %</th></tr></thead>
                <tbody>
                  {data.seg_rev.map((r) => (
                    <tr key={r.Segment}>
                      <td>{r.Segment}</td><td>{r.Customers}</td><td>£{r.Total_Revenue.toFixed(2)}</td>
                      <td>£{r.Avg_Customer_Value.toFixed(2)}</td><td>{r['Revenue_Share_%'].toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 6 && data?.complete && (
          <>
            <div className="chart-box">
              <Plot
                data={[
                  { x: data.complete.map((d) => d.YearMonth), y: data.complete.map((d) => d.Revenue), type: 'scatter', mode: 'lines+markers', name: 'Historical Revenue', line: { color: '#22D3EE', width: 3 } },
                  { x: data.eval.map((d) => d.YearMonth), y: data.eval.map((d) => d.Forecast_3MMA), type: 'scatter', mode: 'lines+markers', name: '3-MMA Forecast', line: { color: '#C084FC', width: 2.5, dash: 'dash' } },
                  ...(data.metrics.next_month ? [{ x: [data.metrics.next_month], y: [data.metrics.next_forecast], type: 'scatter', mode: 'markers', name: 'Next Month', marker: { color: '#F472B6', size: 14, symbol: 'star' } }] : []),
                ]}
                layout={baseLayout('Historical Revenue vs. 3-Month Moving Average Forecast', '#C084FC', 440)}
                useResizeHandler style={{ width: '100%' }}
              />
            </div>
            {data.metrics.next_month && (
              <KpiCards cards={[
                ['pink', '🔮', `Next-Month Forecast (${data.metrics.next_month})`, `£${data.metrics.next_forecast.toLocaleString(undefined, { maximumFractionDigits: 2 })}`],
                ['cyan', '📅', 'Complete Months Used', String(data.complete.length)],
              ]} />
            )}
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 7 && data?.eval && (
          <>
            <KpiCards cards={[
              ['cyan', '📏', 'Mean Absolute Error (MAE)', `£${data.metrics.mae.toFixed(2)}`],
              [data.metrics.mape < 20 ? 'emerald' : 'orange', '🎯', 'Mean Absolute % Error (MAPE)', `${data.metrics.mape.toFixed(2)}%`],
              ['purple', '📅', 'Evaluated Complete Months', String(data.metrics.eval_count)],
            ]} />
            <div className="dark-table-wrap">
              <table>
                <thead><tr><th>Month</th><th>Revenue</th><th>3-MMA Forecast</th><th>Error</th><th>Abs Error</th><th>APE %</th></tr></thead>
                <tbody>
                  {data.eval.map((r) => (
                    <tr key={r.YearMonth}>
                      <td>{r.YearMonth}</td><td>£{r.Revenue.toFixed(2)}</td><td>£{r.Forecast_3MMA.toFixed(2)}</td>
                      <td>£{r.Error.toFixed(2)}</td><td>£{r.AbsError.toFixed(2)}</td><td>{r['APE_%'].toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="section-note" style={{ borderLeftColor: '#22D3EE', marginTop: '0.25rem' }}>
              <div style={{ fontWeight: 700, color: '#22D3EE', marginBottom: '0.35rem' }}>Dataset Information</div>
              <div style={{ fontSize: '0.88rem', lineHeight: 1.55, color: '#D4D4D8' }}>
                <b>Dataset:</b> Online Retail &nbsp;|&nbsp;{' '}
                <b>Date range:</b> {meta?.min_date} – {meta?.max_date} &nbsp;|&nbsp;{' '}
                <b>Geographical coverage:</b> {meta?.countries?.length ?? 0} unique country/region labels, including Unspecified &nbsp;|&nbsp;{' '}
                <b>Data type:</b> Historical retail transactions
                <div style={{ marginTop: '0.3rem', color: '#A1A1AA' }}>
                  Sales are limited to the markets represented in this dataset. India is not included.
                </div>
              </div>
            </div>
          </>
        )}

        {activeMod === 8 && data?.metrics && (
          <div className="grid-2">
            <div className="kpi-card kpi-emerald">
              <div className="kpi-header"><span className="kpi-icon">🌟</span><span className="kpi-label" style={{ color: '#34D399' }}>Positive Opportunity — Champions</span></div>
              <p>The <b>Champions</b> segment accounts for <b style={{ color: '#34D399' }}>{data.champ_share.toFixed(1)}%</b> of segmented customer revenue.</p>
            </div>
            <div className="kpi-card kpi-orange">
              <div className="kpi-header"><span className="kpi-icon">⚠️</span><span className="kpi-label" style={{ color: '#FBBF24' }}>Market Caution — Geographic Concentration</span></div>
              <p><b>{data.top_country}</b> generates <b style={{ color: '#FBBF24' }}>{data.top_country_share.toFixed(1)}%</b> of total revenue.</p>
            </div>
            <div className="kpi-card kpi-pink">
              <div className="kpi-header"><span className="kpi-icon">🚨</span><span className="kpi-label" style={{ color: '#F472B6' }}>Retention Risk — At-Risk & Hibernating</span></div>
              <p>There are <b style={{ color: '#F472B6' }}>{data.at_risk.toLocaleString()} At Risk</b> and <b style={{ color: '#F472B6' }}>{data.hibernating.toLocaleString()} Hibernating</b> customers.</p>
            </div>
            <div className="kpi-card kpi-purple">
              <div className="kpi-header"><span className="kpi-icon">🔮</span><span className="kpi-label" style={{ color: '#C084FC' }}>Strategic Plan — 3-MMA Forecasting</span></div>
              <p>3-MMA achieves a <b style={{ color: '#C084FC' }}>MAPE of {data.metrics.mape.toFixed(2)}%</b> (MAE: <b style={{ color: '#22D3EE' }}>£{data.metrics.mae.toFixed(2)}</b>).</p>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
