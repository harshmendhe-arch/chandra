# SELENE — Planetary Rover Mission Control (Frontend)

A **Next.js 14 (App Router) + TypeScript + Tailwind CSS** frontend for the
planetary-rover mission-control backend (FastAPI). The UI is a SCADA-style
dark dashboard inspired by industrial monitoring layouts, tailored to the
backend's capabilities: DEM terrain analysis, landing-site selection, DFSAR
radar / ice detection, rover path planning, live telemetry and report
generation.

## ✨ Pages

| Route        | Backend module(s)                          | Description |
|--------------|--------------------------------------------|-------------|
| `/`          | `rover.py`, `terrain.py`, `landing.py`     | Mission overview KPIs, power/signal trend, hazards, top landing sites |
| `/terrain`   | `terrain.py`, `dem.py`, `slope_map.py`, `terrain_hazards.py` | DEM viewer, slope distribution, hazard catalog |
| `/landing`   | `landing.py`, `landing_site.py`, `landing_site_selector.py` | Ranked candidate sites, suitability radar, approve flow |
| `/radar`     | `radar.py`, `dfsar.py`, `ice_detection.py`, `cpr_calculator.py`, `dop_calculator.py` | CPR/DOP polarimetric scatter, ice probability map, scan log |
| `/rover`     | `rover.py`, `path_planner.py`              | Slope-aware traverse map, plan list, distance/ETA stats |
| `/telemetry` | `scada/websocket`, `scada/telemetry`       | Live WebSocket telemetry stream (REST + simulated fallback) |
| `/reports`   | `reports.py`, `generate_report.py`         | Report library, generate & download |

## 🔌 Backend integration

All data flows through `src/lib/api.ts`, which maps directly onto the backend
route groups in `app/api/*.py`:

```
/api/terrain/*   -> terrain.py
/api/landing/*   -> landing.py
/api/radar/*     -> radar.py
/api/rover/*     -> rover.py
/api/reports/*   -> reports.py
/ws/telemetry    -> app/scada/websocket
```

- During development, `next.config.mjs` proxies `/api/*` to `API_PROXY_TARGET`
  (default `http://localhost:8000`).
- Every page calls the real endpoint first and **gracefully falls back to
  simulated demo data** (`src/lib/mock.ts`) when the backend is unreachable,
  so the UI is always renderable. A banner indicates when mock data is shown.

## 🚀 Getting started

```bash
npm install
cp .env.example .env        # point API_PROXY_TARGET at your FastAPI server
npm run dev                 # http://localhost:3000
```

Run the FastAPI backend separately (e.g. `uvicorn app.main:app --port 8000`).

## 🧱 Tech stack

- Next.js 14 (App Router, client components)
- TypeScript
- Tailwind CSS (custom SCADA dark theme)
- Recharts (area / bar / scatter / radar / line charts)
- lucide-react (icons)

## 📁 Structure

```
src/
├── app/
│   ├── layout.tsx            # Root layout + sidebar
│   ├── globals.css           # Tailwind + theme
│   ├── page.tsx              # Mission overview
│   ├── terrain/page.tsx
│   ├── landing/page.tsx
│   ├── radar/page.tsx
│   ├── rover/page.tsx
│   ├── telemetry/page.tsx
│   └── reports/page.tsx
├── components/
│   ├── Sidebar.tsx
│   ├── Header.tsx
│   ├── PageShell.tsx
│   └── ui.tsx                # Card, StatCard, Badge, ProgressBar, etc.
└── lib/
    ├── api.ts                # Typed API client + endpoints
    ├── mock.ts               # Fallback demo data
    └── useApi.ts             # Fetch hook with mock fallback
```
