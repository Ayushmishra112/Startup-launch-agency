# Route Map Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Ship the approved route-map design in the Next.js frontend.

**Architecture:** Pure functions turn the existing store state into route and verdict models; React components only draw them.

**Tech Stack:** Next.js 15, React 19, Zustand, Tailwind 4 (base only) plus plain CSS, Vitest.

**Spec:** docs/superpowers/specs/2026-12-26-route-map-redesign-design.md

## Global Constraints
- No backend changes, no new dependencies.
- Overpass via `next/font/google`; body text at least 14px.

## Review Focus
- The reviewer sends back a stop other than the MVP: it gets its own return line.
- A run is stopped or fails partway: the stop that was working shows an error, nothing keeps animating, Retry is offered.
- A finished report has no `Decision:` line: the screen still shows the summary and highlights.
- A 5000-character idea: it is clamped with a way to read all of it.
- A narrow phone: no sideways scrolling.

---

### Task 1: Route model
**Files:** Create `frontend/features/engagement/route.ts`, `route.test.ts`
**Produces:** `STOPS`, `EDGES`, `RETURN_PATHS`, `stopState(id, view)`, `edgeState(from, to, view)`, `returnTargets(view)`, `followStop(view)`, `activityLine(view)`, `sectionFor(id, view)`
- [ ] Write failing tests; run `npm test`; implement; run again; commit.

### Task 2: Verdict model
**Files:** Create `frontend/features/engagement/verdict.ts`, `verdict.test.ts`
**Produces:** `parseVerdict(section) -> { decision, actions, decisions, risks }`
- [ ] Write failing tests; run; implement; run; commit.

### Task 3: Screens
**Files:** Create `components/route/{route-map,stop-document}.tsx`, `components/discussion/discussion-list.tsx`, `components/report/{verdict-panel,full-report}.tsx`, `components/engagement/{app-header,workspace}.tsx`. Rewrite `brief-intake.tsx`, `app/globals.css`, `app/layout.tsx`; update `live-dashboard.tsx`. Delete the roster, feed, old report and shell components.
- [ ] Build; `npm run typecheck && npm run build`; drive the real app in a browser at 1440px and 390px; commit.

### Task 4: README
**Files:** `README.md`, `docs/screenshot.png`
- [ ] Replace the screenshot and the two lines that describe the old layout; commit.
