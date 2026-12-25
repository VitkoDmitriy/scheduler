// Experiment 1: DST spring-forward, fall-back, UTC key uniqueness, and forward-vs-backward (next vs prev) consistency
// Candidates: cron-parser 5.12.0, croner 11.2.1 (single-value & no-wildcard), cron-schedule 8.0.1
import { CronExpressionParser } from './pkg/node_modules/cron-parser/dist/index.js'
import { Cron as Croner } from './pkg/node_modules/croner/dist/croner.js'
import { parseCronExpression } from './pkg/node_modules/cron-schedule/dist/index.js'

const WINDOWS = [
  // Europe/Berlin 2026: spring forward Sun Mar 29 02:00->03:00 (+01->+02), fall back Sun Oct 25 03:00->02:00 (+02->+01)
  { name: 'Berlin-spring', tz: 'Europe/Berlin', start: '2026-03-29T00:00:00Z', end: '2026-03-29T04:00:00Z' },
  { name: 'Berlin-fall', tz: 'Europe/Berlin', start: '2026-10-24T23:00:00Z', end: '2026-10-25T04:00:00Z' },
  // America/New_York 2026: spring forward Sun Mar 8 02:00->03:00 (-05->-04), fall back Sun Nov 1 02:00->01:00 (-04->-05)
  { name: 'NY-spring', tz: 'America/New_York', start: '2026-03-08T05:30:00Z', end: '2026-03-08T09:30:00Z' },
  { name: 'NY-fall', tz: 'America/New_York', start: '2026-11-01T04:30:00Z', end: '2026-11-01T08:30:00Z' },
  // Australia/Lord_Howe 2026: 30-min DST! Fall back Sun Apr 5 02:00->01:30 (+11->+10:30), spring forward Sun Oct 4 02:00->02:30 (+10:30->+11)
  { name: 'LordHowe-fall30', tz: 'Australia/Lord_Howe', start: '2026-04-04T14:00:00Z', end: '2026-04-04T17:00:00Z' },
  { name: 'LordHowe-spring30', tz: 'Australia/Lord_Howe', start: '2026-10-03T14:30:00Z', end: '2026-10-03T17:30:00Z' },
  // America/Havana 2026: midnight DST! Spring forward Sun Mar 8 00:00->01:00 (-05->-04), fall back Sun Nov 1 01:00->00:00 (-04->-05)
  { name: 'Havana-spring00', tz: 'America/Havana', start: '2026-03-08T03:30:00Z', end: '2026-03-08T07:30:00Z' },
  { name: 'Havana-fall00', tz: 'America/Havana', start: '2026-11-01T03:30:00Z', end: '2026-11-01T07:30:00Z' },
]

const EXPRS = [
  { id: 'fixed-0230', expr: '30 2 * * *' },          // single fixed time in Berlin/NY spring gap & Berlin fall overlap
  { id: 'fixed-0130', expr: '30 1 * * *' },          // NY fall overlap & LordHowe 30m fall overlap
  { id: 'fixed-0215', expr: '15 2 * * *' },          // LordHowe 30m spring gap (02:00-02:30)
  { id: 'fixed-0030', expr: '30 0 * * *' },          // Havana midnight spring gap (00:00-01:00) & fall overlap
  { id: 'list-gap-edge', expr: '30 2,3 * * *' },     // list spanning gap + next hour (tests collision if 02:30 shifts to 03:30!)
  { id: 'list-in-gap', expr: '15,45 2 * * *' },      // two times inside gap (tests collision if both shift to 03:00!)
  { id: 'hourly', expr: '0 * * * *' },               // every hour
  { id: 'every-2h', expr: '0 */2 * * *' },           // every 2 hours (does NOT match every hour!)
  { id: 'every-15m', expr: '*/15 * * * *' },         // sub-hourly step
]

const ADAPTERS = {
  'cron-parser': {
    forward(expr, tz, startMs, endMs) {
      const it = CronExpressionParser.parse(expr, { currentDate: new Date(startMs), tz })
      const out = []
      for (let i = 0; i < 500; i++) {
        const d = it.next().toDate().getTime()
        if (d > endMs) break
        out.push(d)
      }
      return out
    },
    prev(expr, tz, refMs) {
      const it = CronExpressionParser.parse(expr, { currentDate: new Date(refMs), tz })
      return it.prev().toDate().getTime()
    },
  },
  'croner-single': {
    forward(expr, tz, startMs, endMs) {
      const job = new Croner(expr, { timezone: tz, mode: '5-part', fixedTimeRule: 'single-value' })
      const out = []
      let cur = new Date(startMs)
      for (let i = 0; i < 500; i++) {
        const n = job.nextRun(cur)
        if (!n || n.getTime() > endMs) break
        out.push(n.getTime())
        cur = n
      }
      return out
    },
    prev(expr, tz, refMs) {
      const job = new Croner(expr, { timezone: tz, mode: '5-part', fixedTimeRule: 'single-value' })
      const p = job.previousRuns(1, new Date(refMs))
      return p.length ? p[0].getTime() : null
    },
  },
  'croner-nowild': {
    forward(expr, tz, startMs, endMs) {
      const job = new Croner(expr, { timezone: tz, mode: '5-part', fixedTimeRule: 'no-wildcard' })
      const out = []
      let cur = new Date(startMs)
      for (let i = 0; i < 500; i++) {
        const n = job.nextRun(cur)
        if (!n || n.getTime() > endMs) break
        out.push(n.getTime())
        cur = n
      }
      return out
    },
    prev(expr, tz, refMs) {
      const job = new Croner(expr, { timezone: tz, mode: '5-part', fixedTimeRule: 'no-wildcard' })
      const p = job.previousRuns(1, new Date(refMs))
      return p.length ? p[0].getTime() : null
    },
  },
  'cron-schedule': {
    forward(expr, tz, startMs, endMs) {
      const c = parseCronExpression(expr, { timezone: tz })
      const out = []
      let cur = new Date(startMs)
      for (let i = 0; i < 500; i++) {
        const n = c.getNextDate(cur)
        if (n.getTime() > endMs) break
        out.push(n.getTime())
        cur = n
      }
      return out
    },
    prev(expr, tz, refMs) {
      const c = parseCronExpression(expr, { timezone: tz })
      return c.getPrevDate(new Date(refMs)).getTime()
    },
  },
}

const fmt = ms => new Date(ms).toISOString()
const results = []
const anomalies = []

for (const w of WINDOWS) {
  const sMs = Date.parse(w.start), eMs = Date.parse(w.end)
  for (const ex of EXPRS) {
    const row = { window: w.name, tz: w.tz, expr: ex.expr, id: ex.id, libs: {} }
    for (const [lname, ad] of Object.entries(ADAPTERS)) {
      let fwd, err = null
      try {
        fwd = ad.forward(ex.expr, w.tz, sMs, eMs)
      } catch (e) {
        err = e.message
        fwd = []
      }
      // Check monotonicity & duplicate UTC keys!
      const dupes = []
      const nonMono = []
      for (let i = 1; i < fwd.length; i++) {
        if (fwd[i] === fwd[i - 1]) dupes.push(fmt(fwd[i]))
        if (fwd[i] < fwd[i - 1]) nonMono.push([fmt(fwd[i - 1]), fmt(fwd[i])])
      }
      // Check forward-vs-backward consistency: for every due time d in fwd, prev(d + 1000ms) MUST equal d,
      // and prev(endMs + 1000ms) MUST equal fwd.at(-1) if fwd is non-empty!
      const prevMismatches = []
      for (let i = 0; i < fwd.length; i++) {
        const d = fwd[i]
        const probe = (i + 1 < fwd.length) ? Math.min(d + 1000, Math.floor((d + fwd[i + 1]) / 2)) : d + 1000
        try {
          const got = ad.prev(ex.expr, w.tz, probe)
          if (got !== d) prevMismatches.push({ probe: fmt(probe), want: fmt(d), got: got ? fmt(got) : null })
        } catch (e) {
          prevMismatches.push({ probe: fmt(probe), want: fmt(d), err: e.message })
        }
      }
      // Also check prev at endMs + 1000 vs last element of fwd (if fwd non-empty)
      if (fwd.length) {
        try {
          const gotEnd = ad.prev(ex.expr, w.tz, eMs + 1000)
          if (gotEnd !== fwd[fwd.length - 1]) {
            prevMismatches.push({ probe: fmt(eMs + 1000), want: fmt(fwd[fwd.length - 1]), got: gotEnd ? fmt(gotEnd) : null, atEnd: true })
          }
        } catch (e) {
          prevMismatches.push({ probe: fmt(eMs + 1000), want: fmt(fwd[fwd.length - 1]), err: e.message, atEnd: true })
        }
      }
      // Also check if prev(endMs + 1000) returns a time strictly inside (sMs, eMs] that forward MISSED!
      if (!err) {
        try {
          const pEnd = ad.prev(ex.expr, w.tz, eMs + 1000)
          if (pEnd !== null && pEnd > sMs && pEnd <= eMs && !fwd.includes(pEnd)) {
            prevMismatches.push({ probe: fmt(eMs + 1000), forwardMissed: fmt(pEnd) })
          }
        } catch (e) {
          prevMismatches.push({ probe: fmt(eMs + 1000), err: e.message, checkMissed: true })
        }
      }

      row.libs[lname] = {
        count: fwd.length,
        times: fwd.map(fmt),
        dupes,
        nonMono,
        prevMismatches,
        err,
      }
      if (dupes.length || nonMono.length || prevMismatches.length || err) {
        anomalies.push({ lib: lname, window: w.name, expr: ex.expr, id: ex.id, dupes, nonMono, prevMismatches, err })
      }
    }
    results.push(row)
  }
}

console.log(JSON.stringify({ total_checks: results.length * Object.keys(ADAPTERS).length, anomaly_count: anomalies.length, anomalies, results }, null, 2))
