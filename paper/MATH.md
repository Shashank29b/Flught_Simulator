# SkyNav Sim: maths used in the paper, with worked examples

Each result below is calculated by hand, and the simulator produces the same value (`paper/data/validation.json`).
Units: ft, kt (knots), NM (nautical miles), degrees. 1 NM = 1852 m = 6076.12 ft; 1 kt = 0.514444 m/s = 101.2687 ft/min.

---

## 1. Local reference frame
x = 60 (λ − λ₀) cos φ₀ and y = 60 (φ − φ₀), in NM east and north of the origin (φ₀, λ₀).
Bearing from A to B: β = atan2(x_B − x_A, y_B − y_A).
The frame is re-centred on the aircraft every 40 NM, so the flat-earth error stays small.

**Example.** With origin (13.0° N, 77.6° E), the point (13.1° N, 77.6° E) is y = 60 × 0.1 = **6.000 NM north**, and (13.0° N, 77.7° E) is x = 60 × 0.1 × cos 13° = **5.846 NM east**.

## 2. International Standard Atmosphere (ICAO Doc 7488)
T₀ = 288.15 K, p₀ = 101 325 Pa, L = 0.0065 K/m, R = 287.05287 J/(kg·K), g = 9.80665 m/s², g/(RL) = 5.25588.
- Troposphere: T = T₀ − L·h, p = p₀ (T/T₀)^5.25588
- Above 11 km: T = 216.65 K, p = p₁₁ exp[−g (h − 11 000)/(R T₁₁)]
- Density: ρ = p/(R T); speed of sound: a = √(γ R T), with γ = 1.4

**Example (10 000 ft = 3048 m).**
- T = 288.15 − 0.0065 × 3048 = **268.338 K** (−4.81 °C)
- p = 101 325 × (268.338/288.15)^5.25588 = **69 681.6 Pa**
- ρ = 69 681.6 / (287.05287 × 268.338) = **0.9046 kg/m³**, so σ = 0.9046/1.225 = 0.7385

## 3. Calibrated to true airspeed (compressible flow)
q_c = p₀[(1 + 0.2 (V_C/a₀)²)^3.5 − 1], M = √(5[(q_c/p + 1)^(2/7) − 1]), V_T = M·a, where a₀ = 661.48 kt.

**Example (120 kt CAS at 10 000 ft).**
- V_C/a₀ = 120/661.48 = 0.18141
- q_c = 101 325 × [(1 + 0.2 × 0.032910)^3.5 − 1] = 101 325 × 0.023227 = 2353.5 Pa
- q_c/p = 2353.5/69 681.6 = 0.033775
- M = √(5 × [(1.033775)^(2/7) − 1]) = √(5 × 0.0095355) = **0.2184**
- a = √(1.4 × 287.05287 × 268.338) = 328.38 m/s = 638.33 kt
- V_T = 0.2184 × 638.33 = **139.38 kt**

The same 120 kt CAS is 127.07 kt TAS at 3900 ft and 120.00 kt at sea level.

## 4. Altimetry
The altimeter shows the pressure altitude of p × 1013.25/K, where K is the Kollsman (baro) setting.

**Example.** At a true altitude of 3000 ft with QNH 1003 hPa, but the altimeter left on STD (1013.25), it reads **3275.3 ft**. That is about 27 ft per hPa × 10.25 hPa ≈ 275 ft too high ("from high to low, look out below"). With QNH set, it reads exactly 3000 ft.

Density altitude: h_D = (T₀/L)(1 − σ^(1/(5.25588 − 1))).

## 5. Flight model (point mass, 60 Hz)
- Roll rate 15 δ_a °/s (|φ| ≤ 35°); pitch rate 5 δ_e °/s (−15° ≤ θ ≤ 20°)
- Turn rate: ψ̇ = g tan φ / V_T (+ 3 δ_r °/s from the rudder)
- Vertical speed: ḣ = V_T sin θ
- Ground velocity = true-airspeed vector + wind vector
- Stall: below 0.9 V_S the speed is held at that value and the nose drops, so the aircraft glides. V_S = V_S0 (1 − 0.3 δ_f/30°).

**Example (turn rate).** 100 kt CAS at 3900 ft gives V_T = 105.91 kt = 54.484 m/s.
ψ̇ = 9.80665 × tan 15° / 54.484 = 0.048229 rad/s = **2.763 °/s**, just under the standard rate of 3 °/s.

**Example (climb rate).** 120 kt CAS at 3900 ft gives V_T = 127.07 kt; with 5° pitch, ḣ = 127.07 × 101.2687 × sin 5° = **1121.5 ft/min**.

**Example (wind triangle).** Heading 000°, V_T = 105.91 kt, wind from 270° at 20 kt.
Track = atan(20/105.91) = **10.69°**; ground speed = √(105.91² + 20²) = **107.78 kt**.

## 6. VOR / DVOR
- Radial: r = θ + A sin 2θ, where θ is the true bearing from the station. Site error amplitude A = 1.5° (CVOR) or 0.3° (DVOR).
- Let d = wrap₁₈₀(OBS − r). FROM if |d| < 90°, with deviation d. TO otherwise, with deviation −wrap₁₈₀(d − 180°). OFF within 3° of abeam.
- CDI deflection = deviation / 10°, limited to ±1 (5 dots of 2° each side).

**Example.** Aircraft on radial 280°, OBS 090°: d = wrap₁₈₀(90 − 280) = 170°, so **TO**. Deviation = −wrap₁₈₀(170 − 180) = **+10°**: full deflection right (the course is to the right).

**Example (site error).** At θ = 45°: CVOR shows 45 + 1.5 sin 90° = **46.5°**; DVOR shows **45.3°**.

## 7. DME and radio line of sight
- Slant range ρ = √(d² + ((h − h_f)/6076.12)²) NM
- Radio horizon d_LOS = 1.23 √h_AGL NM (h_AGL in ft)

**Examples.**
- 3 NM ground distance at 24 304 ft (4 NM) above the station: ρ = √(9 + 16) = **5 NM**. Directly overhead, the DME shows the height (4 NM), not zero.
- At 10 000 ft AGL: d_LOS = 1.23 × 100 = **123 NM**.

## 8. ADF
Relative bearing = wrap₃₆₀(bearing to the NDB − heading).

**Example.** NDB 10 NM due north, heading 090°: relative bearing = 0 − 90 = **270°** (needle points left).

## 9. ILS localiser, glide slope and markers
- Localiser: ε_LOC = wrap₁₈₀(bearing from LOC to aircraft − (runway heading + 180°)). Full scale is 2.5°; positive means fly right. Valid within ±35°.
- Glide slope: η_GS = 3° − atan((h − h_f)/D). Full scale is 0.7°; positive means fly up.
- Marker beacon: active when the horizontal distance ≤ max(0.05, 0.7 × height in NM).

**Example (localiser).** 10 NM out on the approach to runway 090°, 0.17455 NM north of the centreline:
bearing = atan2(−10, 0.17455) = 271.0°; ε = 271.0 − 270 = **+1.0°** = 0.4 of full scale (fly right).
The same 323 m offset at 2 NM would be 5°, which shows why the ILS becomes more sensitive near the runway.

**Example (glide slope).** 3 NM from the antenna (D = 18 228 ft) at 1500 ft:
atan(1500/18 228) = 4.704°; η = 3 − 4.704 = **−1.704°**, full scale fly down.
On the path at 3 NM the height is 18 228 × tan 3° = **955 ft**.

## 10. Autopilot (MCP modes)
- Bank command φ_c = sat₂₅°(2 · wrap₁₈₀(ψ_c − ψ)); aileron δ_a = sat((φ_c − φ)/10)
- Pitch command θ_c = asin(ḣ_c/V_T); elevator δ_e = sat((θ_c − θ)/5)
- NAV: ψ_c = OBS + sat₃₀°(4 ε_VOR). APP: ψ_c = ψ_rwy + sat₃₀°(12 ε_LOC). Capture when |deflection| < 0.9.
- ALT: ḣ_c = sat(4 (h_c − h)) ft/min (±1500 for the trainer). G/S: ḣ_c = −V_g tan 3° + 400 η_GS. A/THR: δ_t = V_c/V_max.

**Example (glide-slope descent rate).** At 140 kt ground speed: ḣ = −140 × 101.2687 × tan 3° = **−743 ft/min**.

## 11. Automatic journey guidance
- Intermediate fix: P_IF = threshold − n_IF · u (n_IF = 15 NM jet, 12 NM trainer)
- Course law: ψ_c = ψ_rwy − sat(k · e_xt), with k = 25 °/NM on approach and 40 °/NM on final
- Glide path: h_GP = h_f + 50 + D · 6076.12 · tan 3°; on final, ḣ_c = −V_g tan 3° + 3 (h_GP − h)
- Top of descent when the distance to the IF ≤ (h − h_IF) V_g / (60 ḣ_des) + 5 NM. Flare below 40 ft at −150 ft/min.

**Example (top of descent, jet).** From FL350 to h_IF = 392 + 4000 ft, at V_g ≈ 470 kt and 2000 ft/min:
(35 000 − 4392) × 470 / (60 × 2000) + 5 ≈ **125 NM** before the IF.

## 12. INS, GPS and blending
- INS error: ë = b + σn, so ‖e‖ ≈ ½ b t²
- Blend at each 1 Hz GPS fix: ê ← ê + K (z − ê), where z = e_INS − e_GPS and K = 0.3. Frozen during a GPS outage.
- Tracking lag for a steadily growing INS error ≈ ė (1 − K)/K.

**Example.** b = 0.01 m/s², t = 100 s: e = ½ × 0.01 × 100² = **50 m**. After 300 s it is 450 m, while the blended error stays under 15 m.

## 13. Touchdown judgement and landing score
A landing counts if |y| ≤ w/2, 0 ≤ x ≤ L, |ḣ| ≤ 900 ft/min, |φ| ≤ 10° and the gear is down.

S = 40·max(0, 1 − |y|/80) + 30·f(|ḣ|) + 30·(1 − min(1, mean |LOC deflection|)), where f = 1 up to 300 ft/min, falling linearly to 0 at 900 ft/min.

**Example.** y = 20 m gives 40 × 0.75 = 30. ḣ = 600 ft/min gives 30 × 0.5 = 15. A mean LOC deflection of 0.2 gives 30 × 0.8 = 24. **Total = 69/100.**

## 14. Fuel
Burn = 100/(3600 E) × δ_t % per second, with endurance E = 14 h (jet) or 6 h (trainer).

**Example.** Jet at 80 % throttle for 1 h: 100 × 0.8 / 14 = **5.7 %**. Bengaluru–Paris (9.6 h) used 54 %, leaving 46 %.
