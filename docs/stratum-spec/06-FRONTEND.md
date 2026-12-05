# Frontend and UI/UX standards

The interface should look like a product built by a careful product team: calm, dense where data demands it, and consistent. It must not look generated.

## Stack rules
- Next.js App Router, TypeScript `strict`, no `any`, no non-null assertions without a comment-free guard.
- Pages in `src/app` are thin: fetch via a feature hook, compose feature components. Logic lives in `src/features/<name>/`.
- Server state through TanStack Query. URL state (dataset, period, filters) lives in search params so views are shareable. Local component state only for transient UI.
- API client types are generated from the backend OpenAPI schema (`openapi-typescript`) and wrapped by one typed fetch helper in `lib/api-client.ts`. No hand-written response types.
- Forms: react-hook-form with zod schemas. Tables: TanStack Table. Charts: Recharts behind wrappers in `components/charts/`.
- Components are small, named by role (`VarianceBridgeChart`, `ScenarioControls`), props typed, no prop drilling past two levels (use composition).

## Design system
All visual values come from tokens in `styles/tokens.css` as CSS variables, exposed to Tailwind. No raw hex or pixel values in components.

- **Colour:** one neutral scale (cool grey) plus a single accent. Semantic colours for positive, negative, warning used only to carry meaning, never decoration. Chart series use a fixed ordered palette with sufficient contrast; never rely on colour alone (add labels or patterns).
- **Dark mode:** supported through the same tokens via `prefers-color-scheme` and a user toggle persisted in a cookie.
- **Typography:** one sans family via `next/font` (Inter or Geist). Sizes from a fixed scale. Numbers use `font-variant-numeric: tabular-nums` everywhere in tables, KPIs and axes.
- **Spacing and radius:** 4px base grid, a short radius scale, soft layered shadows for elevation. Prefer spacing and subtle background steps over borders. Not every block is a bordered card, and cards never nest.
- **Icons:** `lucide-react`, one stroke width, only where they aid scanning. Icons never replace data.

## Layout
- Fixed left sidebar (about 232px) with grouped navigation: Data, Analysis, Decisions, Output. Collapsible on small screens.
- Page header: title, dataset switcher, period selector, primary action. Content in a max-width container with consistent gutters.
- Dense tables are the default for data; KPI strips use at most four figures.
- Responsive from 1024px up as the primary target; usable down to tablet. Charts resize with their container.

## Content and copy
- Plain, specific labels ("Labour cost, last 30 days"), sentence case. No marketing language inside the app. No "Welcome back", no filler.
- Money formatted with `Intl.NumberFormat("en-IN")` and a compact lakh/crore formatter for axes and KPIs (`₹2.4 Cr`, `₹18.6 L`). Dates as `5 Dec 2026`. One implementation in `lib/format.ts`, unit-tested.
- Every number that is an assumption carries an "Assumption" tag; every synthetic-cost figure carries "Synthetic". Every finding shows its method and limitation in a disclosure.

## States (all required for every data view)
- **Loading:** skeletons that match the final layout. No spinners over empty pages.
- **Empty:** one sentence on why and the next action.
- **Error:** message from the API envelope, retry action, no stack traces.
- **Unavailable:** when a capability is missing, show what is needed (for example "Needs revenue data. Add receipts or contract values to enable profit analysis.") with the action to fix it.

## Motion
Motion is functional and rare. Decide per element: how often is it seen, and what is its purpose.
- No animation on anything used repeatedly (tab switches, table sorting, keyboard actions, filter changes).
- Allowed: button press feedback (`scale(0.97)`, 120ms), popover and dialog entry (opacity plus `scale(0.96 -> 1)`, 150 to 200ms, `ease-out`), toast entry, chart first paint (single 300ms draw, off when reduced motion).
- Easing `cubic-bezier(0.23, 1, 0.32, 1)` for entrances; never `ease-in`; never `transition: all`; animate only `transform` and `opacity`.
- Respect `prefers-reduced-motion`: keep opacity changes, drop movement.

## Interaction and accessibility
- Every interactive element has hover, focus-visible, active and disabled states. Focus rings visible and consistent.
- Full keyboard operation, semantic HTML, labelled inputs, ARIA only where native semantics fall short. Dialogs trap focus.
- Colour contrast meets WCAG AA. Hit targets at least 32px on desktop.
- Charts have an accessible summary (text) and a data table toggle.
- Scenario controls (sliders and numeric inputs) update results on commit with debounce, show the previous value delta, and have a reset action.

## Page inventory
| Route | Content |
| --- | --- |
| `/login`, `/register` | Minimal forms |
| `/demo` | Demo workspace, no auth, read-only |
| `/datasets` | List, create (upload wizard: file, mapping, quality review, import; or generate the synthetic dataset) |
| `/datasets/[id]/overview` | KPI strip, trend chart, breakdown |
| `/datasets/[id]/diagnosis` | Pareto, variance bridge, profit bridge (if revenue), findings list |
| `/datasets/[id]/forecast` | Target and horizon controls, forecast chart with interval, model comparison table, baseline verdict |
| `/datasets/[id]/anomalies` | Ranked table with reasons, filters, drill to record |
| `/datasets/[id]/scenarios` | Controls, result panel, tornado chart, saved scenario comparison |
| `/datasets/[id]/optimization` | Budget and workforce tabs: assumptions form, plan versus baseline |
| `/datasets/[id]/risk` | Controls, distribution histogram, probability readouts |
| `/datasets/[id]/reports` | Preview and download PDF and Excel |

## Quality gates
`tsc --noEmit`, `eslint` (with `eslint-plugin-jsx-a11y`), `prettier --check`, unit tests for formatters and hooks with Vitest, Playwright smoke tests for the demo flow. Lighthouse accessibility score of at least 95 on the main pages. Verify visually by running the app and screenshotting each page in light and dark before closing a phase.

## Avoid (the tells of generated UI)
Gradient hero blocks, glassmorphism, emoji as icons, a bordered card around everything, tick-mark bullet lists as layout, centred oversized empty-state illustrations, rainbow chart palettes, placeholder lorem text, default framework blue left untouched, `transition: all`, animation on every hover.
