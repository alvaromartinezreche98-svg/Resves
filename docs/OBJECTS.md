# RESVÉS object system (v98)

> **Parked (21 Nov 2026, on request):** no object is placed on any page (`PLACE = False` in `tools/objects.py`).
> The library, styles and motion stay ready; objects go back only where the client asks.

The workspace objects of the preloader (the yellow cup, the green chair) grown into one family of six
reusable assets. Source: `tools/objects.py` (SVG symbols + placements, applied at build by `tools/stage.py`);
styles `landing.css` v98; motion `landing.js` "object system".

## Style rules
- Rounded geometric volumes in the logo's language; no outlines, no gradients.
- Soft 3D: every volume has a lit face, a shade face (right side; light from the upper left) and a highlight.
- Brand tokens only (green, sage, sun, clay, oak, ink). Cup = sun yellow, chair = deep green, as in the preloader.
- One canvas, `viewBox 0 0 120 140`, one ground line (y ≈ 128): any object fits any frame.
- An object always stands in **the preloader's arch** (round top, soft foot, oak ring offset around it).
  The same ring now also frames the site's arch photos (`.un__frame`, Location's first picture, 404).

## Meaning → placement (one object per place, never decoration)
| Object | Message | Where |
|---|---|---|
| chair  | your own office, ready to move in | hero of Home and Private offices (stands on the hero's rule) |
| laptop | work-ready: desks, internet, plans | hero of Memberships; Features heads (home + features page) |
| lamp   | focus, 24/7 access | hero of Features |
| books  | story, workshops, a new chapter | hero of About; offices' final call "Your next chapter starts here" |
| plant  | community, growing together | the seam into Community (section transition) |
| cup    | "come by for a coffee" | Contact call at the end of every page |

## Motion
- Entrance (once, when 35% visible): the arch fades/settles, the object rises and turns into place
  (the preloader's turn, in small). Hero objects wait for the intro to finish.
- One float "breath" after landing (4.8 s, then still: WCAG 2.2.2); paused off screen.
- Hero and seam objects drift ±16px with the scroll (`translate` only).
- Reduced motion: shown in place, no movement. Phones: hero object hidden; head/CTA objects sit in the flow above the label.

## Adding one
`tag(name, role, drift)` in `tools/objects.py`; roles: `hero`, `head`, `seam`, `cta`. Add a placement in `apply()`
only with a message that matches the object's meaning above.
