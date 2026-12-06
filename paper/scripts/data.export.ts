/**
 * Exports the datasets behind the paper's figures and tables, computed by the simulator's own code.
 * Run: npx vitest run -c paper/vitest.paper.config.ts   → writes paper/data/*.json
 */
import { writeFileSync } from 'node:fs'
import { it } from 'vitest'
import { atmosphereAt, casToTas, densityAltitudeFt, indicatedAltitudeFt } from '../../shared/utils/isa'
import { AIRPORT_ELEV_FT as E, NM_TO_FT, NM_TO_M, deg2rad, wrap180 } from '../../shared/utils/units'
import { REF, bearingDeg, toLatLon, toLocal } from '../../shared/utils/geo'
import { cdi, radialDeg } from '../../app/nav/vor'
import { slantNm } from '../../app/nav/dme'
import { losNm } from '../../app/nav/range'
import { glideSlopeDev, localiserDev } from '../../app/nav/ils'
import { DEFAULT_STATE, step } from '../../app/sim/flightModel'
import { JET, TRAINER } from '../../app/sim/aircraft'
import { REBASE_NM, createWorld, navPositions, rebaseWorld, simStep, type World } from '../../app/sim/engine'
import { apFromAircraft } from '../../app/systems/autopilot'
import { glidePathAltFt, journeyDistanceNm, runwayRel, type Journey, type JourneyEnd } from '../../app/sim/autoflight'
import { score } from '../../server/services/scoring.logic'
import { RWY09, SEED_STATIONS, air, station } from '../../tests/unit/helpers/fixtures'

const out = (name: string, data: unknown) => writeFileSync(new URL(`../data/${name}.json`, import.meta.url), JSON.stringify(data))
const r = (v: number, d = 4) => Math.round(v * 10 ** d) / 10 ** d

it('exports paper datasets', () => {
  // ---- 1. ISA atmosphere and airspeeds
  const isa = []
  for (let h = 0; h <= 40000; h += 500) {
    const a = atmosphereAt(h)
    isa.push({ h, T: r(a.tempK, 3), p: r(a.pressurePa, 1), rho: r(a.density, 5), sigma: r(a.sigma, 5), a: r(a.speedOfSoundKt, 2),
      tas120: r(casToTas(120, h).tasKt, 2), tas250: r(casToTas(250, h).tasKt, 2), mach250: r(casToTas(250, h).mach, 4),
      tas250hot: r(casToTas(250, h, { qnhHpa: 1013.25, isaDevC: 15 }).tasKt, 2) })
  }
  const alti = [990, 1000, 1013.25, 1025].map(q => ({ qnh: q, ind: [0, 2000, 4000, 6000, 8000, 10000].map(h => r(indicatedAltitudeFt(h, 1013.25, { qnhHpa: q, isaDevC: 0 }), 1)) }))
  const da = [-10, 0, 15, 30].map(dT => ({ dT, da: [0, 2000, 4000, 6000, 8000, 10000].map(h => r(densityAltitudeFt(h, { qnhHpa: 1013.25, isaDevC: dT }), 0)) }))
  out('isa', { isa, alti, da })

  // ---- 2. VOR: CDI response and CVOR/DVOR site error
  const vor = [] as { radial: number; dev: number; toFrom: string }[]
  for (let rad = 0; rad < 360; rad += 1) { const c = cdi(rad, 90); vor.push({ radial: rad, dev: r(c.cdiDevDeg, 3), toFrom: c.toFrom }) }
  const site = [] as { theta: number; cvor: number; dvor: number }[]
  for (let t = 0; t <= 360; t += 2) {
    const p = { x: Math.sin(deg2rad(t)) * 10, y: Math.cos(deg2rad(t)) * 10 }
    site.push({ theta: t, cvor: r(wrap180(radialDeg({ x: 0, y: 0 }, p, 'VOR') - t), 4), dvor: r(wrap180(radialDeg({ x: 0, y: 0 }, p, 'DVOR') - t), 4) })
  }
  out('vor', { cdi: vor, site })

  // ---- 3. DME slant range and radio line of sight
  const st = station({ type: 'DME' })
  const dme = [5000, 15000, 35000].map(hAgl => ({ hAgl, pts: Array.from({ length: 61 }, (_, i) => { const d = i * 0.5; return { d, slant: r(slantNm(st, air({ x: d, y: 0, altFt: E + hAgl })), 4) } }) }))
  const los = Array.from({ length: 81 }, (_, i) => { const h = i * 500; return { hAgl: h, los: r(losNm(E + h), 2) } })
  out('dme', { dme, los })

  // ---- 4. ILS deviations (LOC antenna at origin, runway heading 090; GS at origin)
  const loc = [2, 5, 10].map(d => ({ d, pts: Array.from({ length: 81 }, (_, i) => { const yM = -400 + i * 10; return { yM, dev: r(localiserDev({ x: 0, y: 0 }, 90, { x: -d, y: yM / NM_TO_M }), 4) } }) }))
  const gs = [1, 3, 6].map(d => ({ d, pts: Array.from({ length: 81 }, (_, i) => { const hFt = i * (d * 600 / 80); return { hFt: r(hFt, 1), dev: r(glideSlopeDev({ x: 0, y: 0 }, { x: -d, y: 0, altFt: E + hFt }), 4) } }) }))
  out('ils', { loc, gs })

  // ---- 5. Flight model: turn rate vs bank and speed (ISA, 3900 ft)
  const turn = [80, 120, 200, 280].map(ias => ({ ias, pts: [5, 10, 15, 20, 25, 30, 35].map(b => {
    const s = step({ ...DEFAULT_STATE, onGround: false, gearDown: false, altFt: 3900, iasKt: ias, throttle: ias / 350, bankDeg: b, hdgDeg: 0 }, { roll: 0, pitch: 0, throttle: ias / 350 }, null, 1, undefined, E, JET)
    return { bank: b, rate: r(s.hdgDeg, 4) }
  }) }))
  out('turn', { turn })

  // ---- 6. Autopilot closed-loop responses (trainer, 120 kt, synthetic field)
  const THR = 120 / 140
  const mk = (p: Parameters<typeof air>[0], ap: object, nav1 = 110.3) => {
    const ac = air({ iasKt: 120, throttle: THR, ...p })
    return createWorld({ profile: TRAINER, stations: SEED_STATIONS, runways: [RWY09], radios: { nav1MHz: nav1, obsDeg: 90 }, ac, ap: { ...apFromAircraft(ac), ...ap } })
  }
  const series = (w0: World, sec: number, dt: number, every: number, f: (w: World) => Record<string, number | null>, stop?: (w: World) => boolean) => {
    let w = w0; const res = []
    for (let i = 0; i <= sec / dt; i++) {
      if (i % every === 0) res.push({ t: r(i * dt, 2), ...f(w) })
      if (stop?.(w)) break
      w = simStep(w, { roll: 0, pitch: 0, throttle: THR }, dt)
    }
    return res
  }
  const hdg = series(mk({ hdgDeg: 0, altFt: E + 3000 }, { hdgDeg: 90, altFt: E + 3000 }), 60, 0.05, 10, w => ({ hdg: r(w.ac.hdgDeg, 3), bank: r(w.ac.bankDeg, 3) }))
  const alt = series(mk({ altFt: E + 3000 }, { altFt: E + 4000 }), 120, 0.05, 10, w => ({ alt: r(w.ac.altFt - E, 2), vs: r(w.ac.vsFpm, 1) }))
  const locCap = series(mk({ x: -12, y: 1.0, hdgDeg: 120, altFt: E + 2500 }, { lateral: 'APP', hdgDeg: 120, altFt: E + 2500 }), 240, 0.05, 20, w => ({ x: r(w.ac.x, 4), y: r(w.ac.y, 5), loc: w.nav.ils?.locValid ? r(w.nav.ils.locDevDeg, 4) : null }))
  const gsCap = series(mk({ x: -8, y: 0, hdgDeg: 90, altFt: E + 2000 }, { lateral: 'APP', hdgDeg: 90, altFt: E + 2000 }), 400, 0.05, 20,
    w => ({ x: r(w.ac.x, 4), h: r(w.ac.altFt - E, 2), path: r(Math.hypot(w.ac.x - 0.16, w.ac.y + 0.08) * NM_TO_FT * Math.tan(deg2rad(3)), 2), gs: w.nav.ils?.gsValid ? r(w.nav.ils.gsDevDeg, 4) : null }), w => w.ac.x >= -1)
  out('autopilot', { hdg, alt, locCap, gsCap })

  // ---- 7. Journey autopilot: VOBL 09L → LFPG 08L (real thresholds), jet
  const VOBL: JourneyEnd = { ident: 'VOBL', name: 'Bengaluru', elevationFt: 3000, runway: { ident: '09L', headingDeg: 90.5, lat: REF.lat, lon: REF.lon, lengthM: 4000 } }
  const CDG: JourneyEnd = { ident: 'LFPG', name: 'Paris CDG', elevationFt: 392, runway: { ident: '08L', headingDeg: 85.3, lat: 48.99570083618164, lon: 2.552740097045898, lengthM: 4215 } }
  const j: Journey = { from: VOBL, to: CDG, cruiseAltFt: 35000 }
  let w = createWorld({ ac: { ...DEFAULT_STATE, x: 0.05, hdgDeg: 90.5 }, groundElevFt: 3000, journey: j, auto: { phase: 'TAKEOFF_ROLL' } })
  const track = [] as Record<string, number | string>[]
  const final = [] as Record<string, number | string>[]
  let t = 0; let td: Record<string, number> | null = null
  const dt = 0.25
  while (t < 16 * 3600 && w.auto?.phase !== 'ARRIVED') {
    const prev = w
    w = simStep(w, { roll: 0, pitch: 0, throttle: 0 }, dt); t += dt
    if (Math.hypot(w.ac.x, w.ac.y) > REBASE_NM) w = rebaseWorld(w, toLatLon(w.ac, w.ref))
    if (Math.round(t / dt) % 240 === 0) { const ll = toLatLon(w.ac, w.ref); track.push({ t: r(t / 3600, 4), lat: r(ll.lat, 5), lon: r(ll.lon, 5), alt: r(w.ac.altFt, 0), ias: r(w.ac.iasKt, 1), tas: r(w.ac.tasKt, 1), mach: r(w.ac.mach, 3), fuel: r(w.ac.fuelPct, 2), phase: w.auto?.phase ?? '' }) }
    const rel = runwayRel(CDG, w.ac, w.ref)
    if (rel.distToThr < 16 && rel.distToThr > -1.5 && Math.round(t / dt) % 4 === 0) final.push({ d: r(rel.distToThr, 4), h: r(w.ac.altFt - CDG.elevationFt, 2), path: r(glidePathAltFt(CDG, rel.distToThr) - CDG.elevationFt, 2), xteM: r(rel.xte * NM_TO_M, 2), phase: w.auto?.phase ?? '' })
    if (!td && !prev.ac.onGround && w.ac.onGround && rel.distToThr < 2) td = { xteM: r(rel.xte * NM_TO_M, 3), alongM: r(rel.along * NM_TO_M, 1), vs: r(prev.ac.vsFpm, 1), t: r(t / 3600, 4) }
  }
  out('journey', { distanceNm: r(journeyDistanceNm(j), 1), hours: r(t / 3600, 3), fuelEnd: r(w.ac.fuelPct, 2), touchdown: td, track, final })

  // ---- 8. INS / GPS / blend (600 s straight flight, GPS outage 300–420 s)
  let wi = createWorld({ ac: air({ hdgDeg: 90 }) })
  const ins = []
  for (let k = 0; k <= 600 * 10; k++) {
    const tt = k / 10
    if (tt === 300) wi = { ...wi, insgps: { ...wi.insgps, outage: true } }
    if (tt === 420) wi = { ...wi, insgps: { ...wi.insgps, outage: false } }
    if (k % 10 === 0) {
      const p = navPositions(wi)
      ins.push({ t: tt, ins: r(Math.hypot(p.ins.x - p.truth.x, p.ins.y - p.truth.y) * NM_TO_M, 2), blend: r(Math.hypot(p.blend.x - p.truth.x, p.blend.y - p.truth.y) * NM_TO_M, 2), gps: wi.insgps.gps ? r(Math.hypot(...wi.insgps.gps), 2) : null })
    }
    wi = simStep(wi, { roll: 0, pitch: 0, throttle: 120 / 350 }, 0.1)
  }
  out('insgps', { ins })

  // ---- 9. Landing score surface
  const lat = Array.from({ length: 41 }, (_, i) => i * 2.5)
  const vs = Array.from({ length: 41 }, (_, i) => i * 25)
  out('score', { lat, vs, total: vs.map(v => lat.map(l => score('LANDED', { lateralM: l, vsFpm: -v, meanAbsLocFrac: 0.1 }).total)) })

  // ---- 10. Validation: contract vectors vs simulator output
  const P = (x: number, y: number) => ({ x, y })
  const v = (id: string, q: string, expected: number, got: number, tol: number, unit: string) => ({ id, q, expected, got: r(got, 4), err: r(Math.abs(got - expected), 5), tol, unit, pass: Math.abs(got - expected) <= tol })
  const p45 = P(Math.sin(Math.PI / 4) * 10, Math.cos(Math.PI / 4) * 10)
  const val = [
    v('IS1', 'ISA density at MSL', 1.225, atmosphereAt(0).density, 0.0001, 'kg/m³'),
    v('IS3', 'ISA pressure at 10 000 ft', 69681.6, atmosphereAt(10000).pressurePa, 1, 'Pa'),
    v('IS4', 'ISA temperature at 36 089 ft', 216.65, atmosphereAt(36089).tempK, 0.01, 'K'),
    v('AS2', 'TAS for 120 kt CAS at 10 000 ft', 139.384, casToTas(120, 10000).tasKt, 0.01, 'kt'),
    v('AS3', 'Mach for 250 kt CAS at FL300', 0.6681, casToTas(250, 30000).mach, 0.001, '–'),
    v('AL1', 'Indicated alt., 3000 ft, QNH 1003, STD set', 3275.3, indicatedAltitudeFt(3000, 1013.25, { qnhHpa: 1003, isaDevC: 0 }), 0.5, 'ft'),
    v('V3a', 'CVOR site error at θ = 45°', 1.5, radialDeg(P(0, 0), p45, 'VOR') - 45, 0.01, '°'),
    v('V3b', 'DVOR site error at θ = 45°', 0.3, radialDeg(P(0, 0), p45, 'DVOR') - 45, 0.01, '°'),
    v('C3', 'CDI deviation, radial 280, OBS 090 (TO)', 10, cdi(280, 90).cdiDevDeg, 1e-9, '°'),
    v('D1', 'DME slant range, 3 NM ground, 4 NM height', 5, slantNm(station({ type: 'DME' }), air({ x: 3, y: 0, altFt: E + 24304.48 })), 0.001, 'NM'),
    v('R1', 'Radio line of sight at 10 000 ft AGL', 123, losNm(E + 10000), 0.01, 'NM'),
    v('I1', 'LOC deviation, 10 NM out, 0.17455 NM left', 1, localiserDev(P(0, 0), 90, P(-10, 0.17455)), 0.01, '°'),
    v('S2', 'GS deviation, 3 NM, 1500 ft AGL', -1.704, glideSlopeDev(P(0, 0), { x: -3, y: 0, altFt: E + 1500 }), 0.01, '°'),
    v('F2', 'Turn rate, 100 kt IAS, 15° bank, 3900 ft', 2.763, step({ ...DEFAULT_STATE, onGround: false, gearDown: false, altFt: 3900, iasKt: 100, throttle: 100 / 140, bankDeg: 15, hdgDeg: 0 }, { roll: 0, pitch: 0, throttle: 100 / 140 }, null, 1).hdgDeg, 0.05, '°/s'),
    v('S1', 'Landing score (20 m, 600 fpm, 0.2)', 69, score('LANDED', { lateralM: 20, vsFpm: -600, meanAbsLocFrac: 0.2 }).total, 0, 'pts'),
    v('JY3', 'Journey VOBL→LFPG touchdown offset', 0, td?.xteM ?? 999, 30, 'm'),
  ]
  out('validation', val)

  // ---- 11. Performance: engine steps per second with a realistic station set
  const many = Array.from({ length: 1500 }, (_, i) => station({ id: i, type: (['VOR', 'DME', 'NDB'] as const)[i % 3], frequency: i % 3 === 2 ? 200 + (i % 500) : 108 + (i % 200) * 0.05, x: (i % 50) * 5 - 125, y: Math.floor(i / 50) * 5 - 75 }))
  let wp = createWorld({ stations: many, runways: [RWY09], ac: air({ hdgDeg: 90 }) })
  const N = 20000
  const t0 = performance.now()
  for (let i = 0; i < N; i++) wp = simStep(wp, { roll: 0, pitch: 0, throttle: 0.5 }, 1 / 60)
  const ms = performance.now() - t0
  out('performance', { stations: many.length, steps: N, msTotal: r(ms, 1), usPerStep: r((ms * 1000) / N, 2), stepsPerSec: Math.round(N / (ms / 1000)), realtimeFactorAt60Hz: r(N / (ms / 1000) / 60, 1) })

  // ---- misc numbers used in the text
  out('misc', { bearingCheck: bearingDeg(P(0, 0), P(10, 0)), vobl: REF, cdgLocal: toLocal({ lat: CDG.runway.lat, lon: CDG.runway.lon }, REF) })
})
