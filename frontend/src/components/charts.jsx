// Chart.js charts styled from the design tokens. Only the parts used are registered.
import { useEffect, useState } from 'react'
import { BarElement, CategoryScale, Chart as ChartJS, Legend, LinearScale, Tooltip } from 'chart.js'
import { Bar } from 'react-chartjs-2'

ChartJS.register(BarElement, CategoryScale, LinearScale, Tooltip, Legend)

// Mix a #rrggbb colour toward white by `amount` (0 to 1), for soft gradients
function lighten(hex, amount) {
  const n = parseInt(hex.replace('#', ''), 16)
  const mix = (c) => Math.round(c + (255 - c) * amount)
  return `rgb(${mix((n >> 16) & 255)}, ${mix((n >> 8) & 255)}, ${mix(n & 255)})`
}

// Read token values so charts follow the light or dark theme
function useTokens() {
  const read = () => {
    const css = getComputedStyle(document.documentElement)
    const v = (name) => css.getPropertyValue(name).trim()
    return {
      text: v('--text-secondary'),
      faint: v('--text-tertiary'),
      border: v('--border'),
      track: v('--bg-selected'),
      petrol: v('--chart-petrol'),
      sky: v('--chart-sky'),
      sand: v('--chart-sand'),
      rest: v('--chart-rest'),
      accent: v('--accent'),
      good: v('--good'),
      surface: v('--bg-surface'),
      action: v('--action'),
      actionOn: v('--action-on'),
      sans: v('--font-sans'),
    }
  }
  const [tokens, setTokens] = useState(read)
  useEffect(() => {
    const observer = new MutationObserver(() => setTokens(read()))
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
    return () => observer.disconnect()
  }, [])
  return tokens
}

/**
 * Hours per day this week: study time available (light track), planned and done.
 * `days` = [{ label, available, planned, done, isToday }]
 */
export function WeekHoursChart({ days }) {
  const t = useTokens()
  // Petrol for done, warm sand for still planned, a quiet grey for free time.
  // Each segment is rounded with a soft vertical gradient and a thin gap.
  const fade = (color) => (ctx) => {
    const { chart } = ctx
    if (!chart.chartArea) return color
    const { top, bottom } = chart.chartArea
    const g = chart.ctx.createLinearGradient(0, top, 0, bottom)
    g.addColorStop(0, color)
    g.addColorStop(1, lighten(color, 0.28))
    return g
  }
  const bar = {
    stack: 'study',
    borderRadius: 6,
    borderSkipped: false,
    borderWidth: 2,
    borderColor: t.surface,
    barPercentage: 0.6,
    categoryPercentage: 0.8,
    maxBarThickness: 30,
  }
  const data = {
    labels: days.map((d) => d.label),
    datasets: [
      { ...bar, label: 'Done', data: days.map((d) => d.done), backgroundColor: fade(t.petrol) },
      { ...bar, label: 'Planned', data: days.map((d) => Math.max(0, d.planned - d.done)), backgroundColor: fade(t.sand) },
      { ...bar, label: 'Free time', data: days.map((d) => Math.max(0, d.available - d.planned)), backgroundColor: t.rest },
    ],
  }
  // Write each day's planned hours above its bar, so the chart reads without hovering
  const totals = {
    id: 'dayTotals',
    afterDatasetsDraw(chart) {
      const { ctx } = chart
      ctx.save()
      ctx.textAlign = 'center'
      ctx.textBaseline = 'bottom'
      days.forEach((d, i) => {
        if (!d.planned) return
        const tops = [0, 1].map((k) => chart.getDatasetMeta(k).data[i]).filter((el) => el && el.height > 0)
        if (!tops.length) return
        const top = Math.min(...tops.map((el) => el.y))
        ctx.fillStyle = d.isToday ? t.action : t.text
        ctx.font = `${d.isToday ? 600 : 500} 11px ${t.sans}`
        ctx.fillText(`${d.planned} h`, tops[0].x, top - 4)
      })
      ctx.restore()
    },
  }
  const options = {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    layout: { padding: { top: 18 } },
    plugins: {
      legend: {
        position: 'bottom',
        align: 'start',
        labels: { usePointStyle: true, pointStyle: 'circle', boxWidth: 7, boxHeight: 7, color: t.text, font: { family: t.sans, size: 12 }, padding: 18 },
      },
      tooltip: {
        backgroundColor: t.action,
        titleColor: t.actionOn,
        bodyColor: t.actionOn,
        titleFont: { family: t.sans, weight: '600' },
        bodyFont: { family: t.sans },
        padding: 10,
        cornerRadius: 6,
        callbacks: { label: (ctx) => ` ${ctx.dataset.label}: ${ctx.parsed.y} h` },
      },
    },
    scales: {
      x: {
        stacked: true,
        grid: { display: false },
        border: { display: false },
        ticks: {
          color: (ctx) => (days[ctx.index]?.isToday ? t.action : t.faint),
          font: (ctx) => ({ family: t.sans, size: 12, weight: days[ctx.index]?.isToday ? '600' : '400' }),
        },
      },
      y: {
        stacked: true,
        beginAtZero: true,
        grid: { color: t.border, drawTicks: false },
        border: { display: false, dash: [3, 4] },
        ticks: { color: t.faint, font: { family: t.sans, size: 11 }, padding: 10, stepSize: 1, callback: (v) => `${v} h` },
      },
    },
  }
  return (
    <div className="chart-box" role="img" aria-label={days.map((d) => `${d.label}: ${d.done} of ${d.planned} hours done`).join('; ')}>
      <Bar data={data} options={options} plugins={[totals]} />
    </div>
  )
}
