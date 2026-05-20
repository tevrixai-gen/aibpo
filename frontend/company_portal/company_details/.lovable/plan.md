## Company Admin Portal — AI BPO Voice Platform

A premium multi-tenant admin portal frontend (Stripe / Linear / Vercel feel). Backend data is mocked in-app via React Query + a simulated WebSocket so the UI is production-ready and can later be wired to your REST APIs (`/company-settings`, `/voice-settings`, `/campaigns`, `/calls`, `/crm-integrations`).

### Design System
- Dark mode: bg `#09090B`, cards `#18181B`, borders `#27272A`
- Accent gradient: blue `#3B82F6` → purple `#8B5CF6`
- Glassmorphism header (backdrop blur), hover glow, pulse on live metrics
- Inter font, rounded-xl cards, semantic HSL tokens in `index.css` + `tailwind.config.ts`
- Framer Motion micro-interactions (card lift, number count-up, waveform pulse)

### App Shell
- Collapsible left sidebar (shadcn `Sidebar`, icon-collapse): Dashboard, Campaigns & Dialer, AI Voice Agent, Call Analytics, CRM Integrations, Compliance & DNC, Billing
- Top header: breadcrumb, live "System Latency: 120ms" pill (pulsing green dot), profile dropdown
- Lazy-loaded routes, skeleton loaders, virtualized tables, debounced filters

### Views

**1. Command Dashboard** — 4 metric cards (Active Calls live, Minutes Used vs Plan, Leads Today, Avg Latency), Recharts area chart (Inbound vs Outbound 7d), live calls table (Caller ID, Campaign, Intent, Sentiment badge, Status).

**2. Campaigns & Dialer** — Create Campaign dialog (name, type, max concurrent, timezone window, CSV drag-drop). Active campaigns list with progress bar, success rate, dial speed.

**3. AI Voice & Knowledge** — Provider select (ElevenLabs/Azure), speed/pitch/stability sliders. Playbook editor (objection → response). "Test Voice" with animated waveform.

**4. Call Analytics** — Date/status filters; virtualized table (Call ID, Duration, Status, Sentiment, Rejection Reason). Expand row → transcript + audio player.

**5. CRM Integrations** — Cards for Salesforce, Zoho, HubSpot, Shopify with mock OAuth, status badge, sync toggle.

**6. Compliance & DNC** — DNC list upload with auto-validation indicator; call-blocking rules editor.

**7. Billing** — Plan details, minutes used vs limit, overage cost, upgrade CTA.

### Mock Data & Realtime
- Realistic BPO domains: loan offers, EdTech leads, EMI plans
- `useMockSocket` hook emits live-call / latency / campaign-progress events on interval
- React Query for "server" state; Zustand for UI state (sidebar, filters)

### Technical Notes
- Existing stack: React 18 + Vite + TS + Tailwind + shadcn. Add: `zustand`, `framer-motion`, `recharts`, `@tanstack/react-virtual`, `react-dropzone`
- Routes added in `src/App.tsx` under shared `AppLayout` (SidebarProvider shell)
- Strict TS, route-level `React.lazy` + Suspense, skeletons per view
- Data hooks isolated in `src/api/*` so swapping mocks for real REST/WebSocket is a one-file change

### Out of Scope
Backend pieces (Celery, Redis, ClickHouse, SIP/STT/TTS pipeline, real CRM OAuth, real DNC enforcement) are not built — the UI plugs into your existing backend. If you want a Lovable Cloud backend (Postgres + edge functions + auth) added later, ask and I'll plan it.
