# Council Table Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Replace the route-map screens with the approved council table.

**Architecture:** `features/engagement/council.ts` holds the pure rules (seating, pacing, what is on the table at each turn). Art is baked to static images. Components only place them.

**Spec:** docs/superpowers/specs/2026-12-26-council-table-design.md

## Global Constraints
- No backend changes, no new runtime dependencies.
- The Docker image must contain `public/`.

## Review Focus
- Messages arriving faster than they can be read: playback keeps advancing and does not skip.
- A send-back to any specialist: the worried face and the marked page go to that person.
- A stopped or failed run: nobody appears to be working, and Retry is offered.
- Long text from a real model: the bubble and verdict scroll inside the picture.
- Phone width: no sideways scrolling; the speaker is in view.

---

### Task 1: Council rules
**Files:** `frontend/features/engagement/council.ts`, `council.test.ts`
- [ ] Failing tests, implement, pass, commit. Retires `route.ts`.

### Task 2: Artwork
**Files:** `frontend/scripts/bake-council.mjs`, `frontend/public/council/*`, `frontend/Dockerfile`
- [ ] Bake, check sizes, copy `public` in the image, commit.

### Task 3: Screens
**Files:** `frontend/components/council/*`, engagement components, `app/globals.css`, `app/layout.tsx`
- [ ] Build; drive the real app at desktop and phone widths, served the way the Docker image serves it; commit.

### Task 4: README
- [ ] New screenshot and wording.
