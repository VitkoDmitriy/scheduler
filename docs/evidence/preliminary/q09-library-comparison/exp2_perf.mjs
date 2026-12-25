// Experiment 2: 1-year outage (2026, Europe/Berlin) backward lookup prev() speed,
// full-year forward count & agreement across libraries (including DST transitions).
import { CronExpressionParser } from './pkg/node_modules/cron-parser/dist/index.js'
import { Cron as Croner } from './pkg/node_modules/croner/dist/croner.js'
import { parseCronExpression } from './pkg/node_modules/cron-schedule/dist/index.js'

const TZ = 'Europe/Berlin'
const START = Date.parse('2026-01-01T00:00:00Z')
const END = Date.parse('2027-01-01T00:00:00Z')
const CASES = [
  { name: 'every-minute-1y', expr: '* * * * *', start: START, end: END },
  { name: 'every-5min-1y', expr: '*/5 * * * *', start: START, end: END },
  { name: 'hourly-1y', expr: '0 * * * *', start: START, end: END },
  { name: 'daily-0230-1y', expr: '30 2 * * *', start: START, end: END },
  { name: 'every-2h-1y', expr: '0 */2 * * *', start: START, end: END },
]

function bench(name, fn) {
  const t0 = performance.now()
  const res = fn()
  const ms = +(performance.now() - t0).toFixed(2)
  return { ms, ...res }
}

const out = []
for (const c of CASES) {
  const row = { case: c.name, expr: c.expr }

  // 1. cron-parser 5.12.0
  row['cron-parser'] = {
    prev: bench('prev', () => {
      const it = CronExpressionParser.parse(c.expr, { currentDate: new Date(c.end + 1000), tz: TZ })
      return { latest: it.prev().toDate().toISOString() }
    }),
    count: bench('count', () => {
      const it = CronExpressionParser.parse(c.expr, { currentDate: new Date(c.start), tz: TZ })
      let n = 0, first = null, last = null
      for (;;) {
        const d = it.next().toDate().getTime()
        if (d > c.end) break
        if (!first) first = d
        last = d
        n++
      }
      return { n, first: first && new Date(first).toISOString(), last: last && new Date(last).toISOString() }
    }),
  }

  // 2. croner 11.2.1 (single-value)
  row['croner-11'] = {
    prev: bench('prev', () => {
      const job = new Croner(c.expr, { timezone: TZ, mode: '5-part', fixedTimeRule: 'single-value' })
      const p = job.previousRuns(1, new Date(c.end + 1000))
      return { latest: p[0]?.toISOString() ?? null }
    }),
    count: bench('count', () => {
      const job = new Croner(c.expr, { timezone: TZ, mode: '5-part', fixedTimeRule: 'single-value' })
      let n = 0, first = null, last = null
      for (const d of job.enumerate(new Date(c.start))) {
        const ms = d.getTime()
        if (ms > c.end) break
        if (!first) first = ms
        last = ms
        n++
      }
      return { n, first: first && new Date(first).toISOString(), last: last && new Date(last).toISOString() }
    }),
  }

  // 3. cron-schedule 8.0.1
  row['cron-schedule'] = {
    prev: bench('prev', () => {
      const cs = parseCronExpression(c.expr, { timezone: TZ })
      return { latest: cs.getPrevDate(new Date(c.end + 1000)).toISOString() }
    }),
    count: bench('count', () => {
      const cs = parseCronExpression(c.expr, { timezone: TZ })
      let n = 0, first = null, last = null
      for (const d of cs.getNextDatesIterator(new Date(c.start), new Date(c.end))) {
        const ms = d.getTime()
        if (!first) first = ms
        last = ms
        n++
      }
      return { n, first: first && new Date(first).toISOString(), last: last && new Date(last).toISOString() }
    }),
  }

  out.push(row)
}

console.log(JSON.stringify(out, null, 2))
