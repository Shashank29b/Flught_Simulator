"""Builds the IEEE figures from paper/data/*.json (exported by data.export.ts).
Run from the project root:  python3 paper/scripts/make_figures.py   → paper/images/*.pdf + *.png (300 dpi)."""
import json, math, os, shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
IMG = os.path.join(HERE, "..", "images")
os.makedirs(IMG, exist_ok=True)
COL, DBL = 3.5, 7.16  # IEEE single / double column width (in)
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 8, "axes.titlesize": 8,
                     "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "lines.linewidth": 1.1, "axes.grid": True, "grid.alpha": 0.3, "savefig.bbox": "tight",
                     "savefig.pad_inches": 0.02})
def load(n): return json.load(open(os.path.join(DATA, n + ".json")))
def save(fig, name):
    fig.savefig(os.path.join(IMG, name + ".pdf")); fig.savefig(os.path.join(IMG, name + ".png"), dpi=300); plt.close(fig)
    print("wrote", name)

# ---------- Fig. 1: system architecture
def architecture():
    fig, ax = plt.subplots(figsize=(DBL, 2.75)); ax.set_xlim(0, 104); ax.set_ylim(0, 46.5); ax.axis("off")
    def box(x, y, w, h, title, lines, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0", fc=fc, ec="black", lw=0.7))
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=6.8, weight="bold")
        ax.text(x + w / 2, y + h - 5.2, "\n".join(lines), ha="center", va="top", fontsize=5.6, linespacing=1.35)
    def arrow(x1, y1, x2, y2, label="", both=False, dy=1.2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<|-|>" if both else "-|>", mutation_scale=7, lw=0.7, color="k"))
        if label: ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, ha="center", fontsize=5.6, style="italic")
    ax.add_patch(FancyBboxPatch((0.4, 0.4), 65.8, 45.7, boxstyle="round,pad=0.2", fc="none", ec="0.45", lw=0.7, ls="--"))
    ax.text(1.6, 45.3, "Browser (Vue 3 / Nuxt client), simulation loop at 60 Hz", fontsize=6.5, weight="bold", va="top")
    W, H = 18.2, 15; X1, X2, X3 = 1.6, 24.3, 47.0  # 4.5-unit gaps leave room for double-headed arrows
    box(X1, 24.5, W, H, "Inputs", ["keyboard and", "on-screen controls", "MCP, radios, presets"], "#e8f0fe")
    box(X2, 24.5, W, H, "Simulation engine", ["point-mass model", "ISA air data", "wind, frame re-centring"], "#fde8e8")
    box(X3, 24.5, W, H, "Nav receivers", ["VOR/DVOR, DME, ADF", "ILS LOC/GS, markers", "INS, GPS, blend"], "#e6f4ea")
    box(X1, 2, W, H + 2, "World state", ["aircraft state", "stations, runways", "(local NM frame)", "objective"], "#f1f3f4")
    box(X2, 2, W, H + 2, "Guidance", ["MCP autopilot modes", "journey auto-flight", "touchdown judge"], "#fff4e5")
    box(X3, 2, W, H + 2, "Displays", ["six-pack, HSI, RMI", "PFD and ND", "OSM moving map", "recorder (5 Hz)"], "#f3e8fd")
    g = 0.45  # keep arrow tips clear of the rounded box padding
    arrow(X1 + W + g, 32, X2 - g, 32); arrow(X2 + W + g, 32, X3 - g, 32); arrow(X3 + W / 2, 24.0, X3 + W / 2, 19.6)
    arrow(X2 + W / 2, 19.6, X2 + W / 2, 24.0); arrow(X1 + W + g, 10.5, X2 - g, 10.5, both=True); arrow(X2 + W + g, 10.5, X3 - g, 10.5)
    SX, SW = 73.2, 30.0
    box(SX, 24.5, SW, 15, "Server (Nuxt Nitro API)", ["sessions (sealed cookie, bcrypt)", "airport/station search and bbox", "scenarios, flights, samples", "scoring, Zod validation"], "#e8f0fe")
    box(SX, 2, SW, 17, "PostgreSQL 17 + Prisma", ["48 082 airports", "28 708 runway ends", "13 831 nav aids (OurAirports)", "users, flights, samples, scores"], "#e6f4ea")
    arrow(66.7, 32, SX - 0.6, 32, "", True)
    ax.text((66.7 + SX - 0.6) / 2, 33.1, "REST\nJSON", ha="center", va="bottom", fontsize=5.6, style="italic", linespacing=1.1)
    arrow(SX + SW / 2, 24.0, SX + SW / 2, 19.6, "", True)
    save(fig, "fig01_architecture")

# ---------- Fig. 2: cockpit screenshot
def cockpit():
    src = os.path.join(HERE, "..", "..", "cockpit.png")
    if os.path.exists(src): shutil.copy(src, os.path.join(IMG, "fig02_cockpit_ui.png")); print("wrote fig02_cockpit_ui (screenshot)")

# ---------- Fig. 3: ISA
def isa():
    d = load("isa"); h = [p["h"] / 1000 for p in d["isa"]]
    fig, ax = plt.subplots(1, 3, figsize=(DBL, 2.2))
    ax[0].plot([p["T"] - 273.15 for p in d["isa"]], h, "k"); ax[0].set_xlabel("Temperature (°C)"); ax[0].set_ylabel("Altitude (1000 ft)"); ax[0].set_title("(a) ISA temperature")
    ax[1].plot([p["p"] / 101325 for p in d["isa"]], h, "k", label=r"$p/p_0$"); ax[1].plot([p["sigma"] for p in d["isa"]], h, "k--", label=r"$\sigma=\rho/\rho_0$")
    ax[1].set_xlabel("Ratio"); ax[1].legend(); ax[1].set_title("(b) Pressure and density ratio")
    ax[2].plot([p["tas120"] for p in d["isa"]], h, "k:", label="CAS 120 kt"); ax[2].plot([p["tas250"] for p in d["isa"]], h, "k", label="CAS 250 kt")
    ax[2].plot([p["tas250hot"] for p in d["isa"]], h, "k--", label="CAS 250 kt, ISA+15")
    ax[2].set_xlabel("True airspeed (kt)"); ax[2].legend(loc="lower right"); ax[2].set_title("(c) CAS→TAS (compressible)")
    for a in ax: a.set_ylim(0, 40)
    save(fig, "fig03_isa")

# ---------- Fig. 4: VOR
def vor():
    d = load("vor"); fig, ax = plt.subplots(1, 2, figsize=(DBL, 2.1))
    xs = [p["radial"] for p in d["cdi"]]
    ax[0].plot(xs, [max(-10, min(10, p["dev"])) for p in d["cdi"]], "k")
    for p in d["cdi"]:
        if p["toFrom"] == "OFF": ax[0].axvspan(p["radial"] - 0.5, p["radial"] + 0.5, color="0.8", lw=0)
    ax[0].axvspan(0, 0, color="0.8", label="OFF (abeam)")
    ax[0].set_xlabel("Aircraft radial (°)"); ax[0].set_ylabel("CDI deviation (°, clamped ±10)"); ax[0].set_xticks(range(0, 361, 45))
    ax[0].text(90, 8.5, "FROM", ha="center"); ax[0].text(270, 8.5, "TO", ha="center"); ax[0].set_title("(a) CDI response, OBS = 090°"); ax[0].legend(loc="lower left")
    t = [p["theta"] for p in d["site"]]
    ax[1].plot(t, [p["cvor"] for p in d["site"]], "k", label="CVOR (1.5° amplitude)"); ax[1].plot(t, [p["dvor"] for p in d["site"]], "k--", label="DVOR (0.3° amplitude)")
    ax[1].set_xlabel("True bearing from station (°)"); ax[1].set_ylabel("Site error (°)"); ax[1].set_xticks(range(0, 361, 90)); ax[1].legend(); ax[1].set_title("(b) Modelled site error")
    save(fig, "fig04_vor")

# ---------- Fig. 5: DME + LOS
def dme():
    d = load("dme"); fig, ax = plt.subplots(1, 2, figsize=(DBL, 2.0)); ls = ["k", "k--", "k:"]
    for s, st in zip(d["dme"], ls):
        ax[0].plot([p["d"] for p in s["pts"]], [p["slant"] for p in s["pts"]], st, label=f"{s['hAgl']:,} ft AGL")
    ax[0].plot([0, 30], [0, 30], color="0.6", lw=0.8, label="ground distance")
    ax[0].set_xlabel("Ground distance (NM)"); ax[0].set_ylabel("DME slant range (NM)"); ax[0].legend(); ax[0].set_title("(a) Slant-range error")
    ax[1].plot([p["hAgl"] / 1000 for p in d["los"]], [p["los"] for p in d["los"]], "k")
    ax[1].set_xlabel("Height above field (1000 ft)"); ax[1].set_ylabel("Radio horizon (NM)"); ax[1].set_title(r"(b) Line of sight $1.23\sqrt{h}$")
    save(fig, "fig05_dme_los")

# ---------- Fig. 6: ILS
def ils():
    d = load("ils"); fig, ax = plt.subplots(1, 2, figsize=(DBL, 2.1)); ls = ["k", "k--", "k:"]
    for s, st in zip(d["loc"], ls): ax[0].plot([p["yM"] for p in s["pts"]], [p["dev"] for p in s["pts"]], st, label=f"{s['d']} NM from LOC")
    for y in (2.5, -2.5): ax[0].axhline(y, color="0.5", lw=0.7, ls="-.")
    ax[0].text(-390, 2.6, "full scale ±2.5°", fontsize=6.5); ax[0].set_xlabel("Lateral offset (m, + = north)"); ax[0].set_ylabel("LOC deviation (°, + = fly right)")
    ax[0].legend(); ax[0].set_title("(a) Localiser, runway 090°")
    for s, st in zip(d["gs"], ls): ax[1].plot([p["hFt"] for p in s["pts"]], [p["dev"] for p in s["pts"]], st, label=f"{s['d']} NM from GS")
    for y in (0.7, -0.7): ax[1].axhline(y, color="0.5", lw=0.7, ls="-.")
    ax[1].set_ylim(-3, 3); ax[1].set_xlabel("Height above field (ft)"); ax[1].set_ylabel("GS deviation (°, + = fly up)"); ax[1].legend(); ax[1].set_title("(b) Glide slope, 3° path")
    save(fig, "fig06_ils")

# ---------- Fig. 7: turn rate
def turn():
    d = load("turn"); fig, ax = plt.subplots(figsize=(COL, 2.1)); ls = ["k", "k--", "k-.", "k:"]
    for s, st in zip(d["turn"], ls): ax.plot([p["bank"] for p in s["pts"]], [p["rate"] for p in s["pts"]], st, marker="o", ms=2.5, label=f"{s['ias']} kt IAS")
    ax.axhline(3, color="0.5", lw=0.8); ax.text(5, 3.15, "standard rate 3°/s", fontsize=6.5)
    ax.set_xlabel("Bank angle (°)"); ax.set_ylabel("Turn rate (°/s)"); ax.legend(); ax.set_title(r"Coordinated turn $\dot\psi = g\tan\phi / V_{TAS}$ (3900 ft)")
    save(fig, "fig07_turn_rate")

# ---------- Fig. 8: autopilot
def autopilot():
    d = load("autopilot"); fig, ax = plt.subplots(2, 2, figsize=(DBL, 3.6))
    t = [p["t"] for p in d["hdg"]]; a = ax[0][0]
    a.plot(t, [p["hdg"] for p in d["hdg"]], "k", label="heading"); a.axhline(90, color="0.6", ls="--", lw=0.8)
    a2 = a.twinx(); a2.plot(t, [p["bank"] for p in d["hdg"]], "k:", label="bank"); a2.set_ylabel("Bank (°)"); a2.grid(False)
    a.set_xlabel("Time (s)"); a.set_ylabel("Heading (°)"); a.set_title("(a) HDG mode: 000° → 090°")
    a.legend(handles=a.get_lines()[:1] + a2.get_lines(), loc="center right")
    t = [p["t"] for p in d["alt"]]; a = ax[0][1]
    a.plot(t, [p["alt"] for p in d["alt"]], "k", label="height"); a.axhline(4000, color="0.6", ls="--", lw=0.8)
    a2 = a.twinx(); a2.plot(t, [p["vs"] for p in d["alt"]], "k:", label="vertical speed"); a2.set_ylabel("V/S (fpm)"); a2.grid(False)
    a.set_xlabel("Time (s)"); a.set_ylabel("Height AGL (ft)"); a.set_title("(b) ALT mode: 3000 → 4000 ft"); a.legend(handles=a.get_lines()[:1] + a2.get_lines(), loc="center right")
    a = ax[1][0]
    a.plot([p["x"] for p in d["locCap"]], [p["y"] * 1852 for p in d["locCap"]], "k"); a.axhline(0, color="0.6", ls="--", lw=0.8)
    a.set_xlabel("Along-track position x (NM, threshold at 0)"); a.set_ylabel("Cross-track y (m)"); a.set_title("(c) APP mode: localiser capture from 30° intercept")
    a = ax[1][1]
    a.plot([p["x"] for p in d["gsCap"]], [p["h"] for p in d["gsCap"]], "k", label="aircraft"); a.plot([p["x"] for p in d["gsCap"]], [p["path"] for p in d["gsCap"]], "k--", label="3° glide path")
    a.set_xlabel("Along-track position x (NM)"); a.set_ylabel("Height AGL (ft)"); a.set_title("(d) APP mode: glide-slope capture from below"); a.legend()
    fig.tight_layout(); save(fig, "fig08_autopilot")

# ---------- Fig. 9: journey
def journey():
    d = load("journey"); tr = d["track"]; fig = plt.figure(figsize=(DBL, 4.2)); gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
    a = fig.add_subplot(gs[0, 0]); a.plot([p["lon"] for p in tr], [p["lat"] for p in tr], "k")
    a.plot([77.686], [13.207], "ko", ms=4); a.plot([2.553], [48.996], "ks", ms=4)
    a.text(78.5, 12.2, "VOBL 09L", fontsize=7); a.text(4, 48.2, "LFPG 08L", fontsize=7)
    a.set_xlabel("Longitude (°E)"); a.set_ylabel("Latitude (°N)"); a.set_title(f"(a) Ground track, {d['distanceNm']:,.0f} NM")
    a = fig.add_subplot(gs[0, 1]); t = [p["t"] for p in tr]
    a.plot(t, [p["alt"] / 1000 for p in tr], "k", label="altitude"); a.set_xlabel("Time (h)"); a.set_ylabel("Altitude (1000 ft)")
    a2 = a.twinx(); a2.plot(t, [p["tas"] for p in tr], "k--", label="TAS"); a2.plot(t, [p["ias"] for p in tr], "k:", label="IAS"); a2.set_ylabel("Speed (kt)"); a2.grid(False)
    a.legend(handles=a.get_lines() + a2.get_lines(), loc="lower center", ncol=3); a.set_title(f"(b) Profile: {d['hours']:.2f} h, fuel left {d['fuelEnd']:.0f} %")
    f = [p for p in d["final"] if p.get("phase") in ("APPROACH", "FINAL", "FLARE", "ROLLOUT", "ARRIVED")]; a = fig.add_subplot(gs[1, 0])
    a.plot([p["d"] for p in f], [p["h"] for p in f], "k", label="aircraft"); a.plot([p["d"] for p in f], [p["path"] for p in f], "k--", label="3° path (TCH 50 ft)")
    a.invert_xaxis(); a.set_xlim(16, -1); a.set_ylim(0, 5000); a.set_xlabel("Distance to threshold (NM)"); a.set_ylabel("Height (ft)"); a.legend(); a.set_title("(c) Final approach, vertical")
    a = fig.add_subplot(gs[1, 1]); a.plot([p["d"] for p in f], [p["xteM"] for p in f], "k"); a.axhline(0, color="0.6", ls="--", lw=0.8)
    a.invert_xaxis(); a.set_xlim(16, -1); a.set_xlabel("Distance to threshold (NM)"); a.set_ylabel("Cross-track (m)")
    td = d["touchdown"]; a.set_title(f"(d) Final approach, lateral (touchdown {td['xteM']:+.2f} m, {abs(td['vs']):.0f} fpm)")
    fig.tight_layout(); save(fig, "fig09_journey")

# ---------- Fig. 10: INS / GPS
def insgps():
    d = load("insgps")["ins"]; fig, ax = plt.subplots(figsize=(COL, 2.2)); t = [p["t"] for p in d]
    ax.axvspan(300, 420, color="0.85", lw=0, label="GPS outage")
    ax.plot(t, [p["ins"] for p in d], "k", label="INS only"); ax.plot(t, [p["blend"] for p in d], "k--", label="INS + GPS blend")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Position error (m)"); ax.legend(); ax.set_title("INS drift and complementary INS/GPS blending")
    save(fig, "fig10_ins_gps")

# ---------- Fig. 11: landing score
def score():
    d = load("score"); fig, ax = plt.subplots(figsize=(COL, 2.4))
    cs = ax.contourf(d["lat"], d["vs"], d["total"], levels=range(0, 101, 10), cmap="Greys")
    c2 = ax.contour(d["lat"], d["vs"], d["total"], levels=[50, 70, 90], colors="k", linewidths=0.7); ax.clabel(c2, fontsize=6)
    fig.colorbar(cs, ax=ax, label="Score (points)"); ax.set_xlabel("Centreline offset at touchdown (m)"); ax.set_ylabel("Sink rate at touchdown (fpm)")
    ax.set_title(r"Landing score, mean $|\mathrm{LOC}|$ = 0.1 full scale")
    save(fig, "fig11_landing_score")

# ---------- Fig. 12: journey auto-flight state machine
def statemachine():
    phases = ["Take-off roll", "Rotate", "Climb", "Cruise", "Descent", "Approach", "Final 3°", "Flare", "Rollout", "Arrived"]
    conds = [r"$V_{IAS}\geq V_R+5$", "AGL > 50 ft", r"$h \geq h_{cruise}$", "top of descent", "centreline capture", "on glide path", "AGL < 40 ft", "on ground", r"$V_{IAS}<3$ kt"]
    fig, ax = plt.subplots(figsize=(DBL, 1.25)); ax.set_xlim(0, 100); ax.set_ylim(0, 12); ax.axis("off")
    w, gap = 8.6, 1.4
    for i, p in enumerate(phases):
        x = 0.3 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, 5.5), w, 4.5, boxstyle="round,pad=0.2,rounding_size=0.8", fc="#f1f3f4", ec="k", lw=0.7))
        ax.text(x + w / 2, 7.75, p, ha="center", va="center", fontsize=6.4)
        if i < len(conds):
            ax.add_patch(FancyArrowPatch((x + w + 0.15, 7.75), (x + w + gap - 0.15, 7.75), arrowstyle="-|>", mutation_scale=7, lw=0.7))
            ax.text(x + w + gap / 2, 3.6 if i % 2 else 1.4, conds[i], ha="center", fontsize=5.6)
    save(fig, "fig12_autoflight_states")

for f in (architecture, cockpit, isa, vor, dme, ils, turn, autopilot, journey, insgps, score, statemachine): f()
