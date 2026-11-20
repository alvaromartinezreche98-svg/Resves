# Location: "stair" design (v1) — saved idea

Saved on 2026-11-19 (landing build v=193) before the Location section was redesigned.
Re-implement this when asked for "the Location stair design" / "طراحی پله‌ای لوکیشن".

## What it is
- Lives inside the pinned What's included stage (`.wi`, 1000svh). Scene map `SEG` in `landing.js`:
  `o0 0.66 → o1 0.96` is the Location window (three scroll steps).
- Three photos move like stairs (`[data-og-pic]`): next (small, below-right of the frame)
  → frame (centre, 0.34W wide, header+24 to bottom 48) → previous (small, above-left) → out.
  One stair step ≈ 1.2 s, time-based (`stairGo` / `stairTick`, `inOut` easing).
- Three text panels (`[data-og-panel]`, right column at `67% + 2rem`), one per step:
  1. label "Central Lisbon · Easy access · Local lifestyle", title "Work in the heart of Lisbon" (Lisbon yellow), lead.
  2. label "Campo de Ourique", big paragraph, text.
  3. "Find us here", address with pin, four bullet facts, "Open in Google Maps".
  Panel items enter from +56px right, staggered, on `.og__panel.is-current`.
- Counter bottom-left: `LOCATION 01 / 03`.
- Thumbs sit 2rem from the frame: next on the copy column's left edge, previous 2rem left of the frame.
- The pricing photo (`.wi__zoom`) grows into the frame (SEG b); the frame photo later flies into the
  Community title slot (`renderFly`).

## Files
- `location-markup.html` — the `.og` block as it was.
- `location-stair.js` — `stairRects`, `mix`, `renderStair`, `stairTick`, `stairGo` (and the fly-to-Community code).
- `location-rules.css` — every CSS line that styled it.
- `snapshot/` — full copies of `private-offices.html`, `landing.css`, `landing.js`, `tokens.css` at v193.
  Restoring those four files brings the whole page back to this exact state.
