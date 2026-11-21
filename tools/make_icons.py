"""Resvés feature icons (What's included box, Location cards): the client's own icons from
resvescowork.pt where they have one (CLIENT), otherwise a line drawing over a slanted colour block
in the same language, on a 48 grid.

Writes <symbol id="wi-*"> into pages/private-offices.html between the markers
<!-- wi-icons:start --> / <!-- wi-icons:end --> (inserted once after #b-parking).
usage: python3 tools/make_icons.py pages/private-offices.html
"""
import re, sys

Y, G, S = 'var(--icon-tint-sun)', 'var(--icon-tint-sage)', 'var(--icon-tint-sand)'   # tokens.css

def blk(x, y, w, h, k=4, c=Y):                    # slanted block: top edge shifted right by k
    return f'<path style="fill:{c}" stroke="none" d="M{x + k} {y}h{w}l-{k} {h}h-{w}z"/>'

ICONS = {
  'desk': blk(17, 9, 15, 13, 3, Y) + '<rect x="15" y="8" width="18" height="12" rx="2"/><path d="M24 20v4M6 24h36M10 24v16M38 24v16M28 24v7h10"/><path d="M31 28h4"/>',
  'layout': blk(25, 23, 15, 17, 4, G) + '<rect x="7" y="7" width="15" height="15" rx="2"/><rect x="26" y="7" width="15" height="11" rx="2"/><rect x="26" y="22" width="15" height="19" rx="2"/><rect x="7" y="26" width="15" height="15" rx="2" stroke-dasharray="3 3"/>',
  'wifi': blk(26, 14, 10, 26, 5, S) + '<path d="M11.3 23.3a18 18 0 0 1 25.4 0M15.5 27.5a12 12 0 0 1 17 0M19.8 31.8a6 6 0 0 1 8.4 0"/><circle cx="24" cy="36" r="2" fill="currentColor"/>',
  'bolt': blk(6, 22, 14, 18, 4, G) + '<path d="M15 9s-8 9.5-8 16a8 8 0 0 0 16 0c0-6.5-8-16-8-16z"/><path d="M34 7l-8 17h7l-3 17 11-21h-7z"/>',
  'clean': blk(25, 22, 10, 20, 4, G) + '<rect x="16" y="9" width="12" height="7" rx="1.5"/><path d="M28 12.5h5l-2 4M20 16v4M25 16v4M15 22.5a2.5 2.5 0 0 1 2.5-2.5h9a2.5 2.5 0 0 1 2.5 2.5V40a2 2 0 0 1-2 2H17a2 2 0 0 1-2-2z"/><path d="M38 9.5h.01M41.5 12.5h.01M38 15.5h.01M42 7h.01" stroke-width="2.6"/>',
  'clock': blk(24, 8, 14, 18, 4, Y) + '<path d="M38.4 18A15 15 0 1 1 33 11"/><path d="M33 5.5V11h-5.5"/><path d="M24 15v10l6 4"/>',
  'coffee': blk(25, 16, 12, 22, 4, S) + '<path d="M10 20h22v9a9 9 0 0 1-9 9h-4a9 9 0 0 1-9-9z"/><path d="M32 23h2.5a4.5 4.5 0 0 1 0 9H31.5M7 42h28M17 7c-2 3 2 5 0 8M24 7c-2 3 2 5 0 8"/>',
  'users': blk(24, 20, 14, 20, 4, G) + '<circle cx="17" cy="16" r="5.5"/><path d="M6 38a11 11 0 0 1 22 0"/><circle cx="33" cy="18" r="4.5"/><path d="M28.5 28.6A9 9 0 0 1 42 36.5M5 42h38"/>',
  'phone': blk(22, 26, 18, 14, 4, S) + '<path d="M10 9h19a3 3 0 0 1 3 3v11a3 3 0 0 1-3 3H17l-6 5v-5h-1a3 3 0 0 1-3-3V12a3 3 0 0 1 3-3z"/><path d="M13 15.5h13M13 20h8"/><path d="M36 19.5h2a3 3 0 0 1 3 3V32a3 3 0 0 1-3 3h-1v5l-6-5h-8a3 3 0 0 1-3-3v-2"/>',
  'print': blk(28, 8, 12, 9, 3, Y) + '<path d="M14 17V7h20v10"/><rect x="7" y="17" width="34" height="15" rx="3"/><path d="M14 27h20v14H14zM18 32h12M18 36h8"/><circle cx="35" cy="22" r="1.2" fill="currentColor"/>',
  'support': blk(26, 8, 14, 16, 4, S) + '<circle cx="24" cy="18" r="7"/><path d="M14 20v-2a10 10 0 0 1 20 0v2"/><rect x="11.5" y="17" width="4" height="7" rx="2"/><rect x="32.5" y="17" width="4" height="7" rx="2"/><path d="M34.5 24v1a4 4 0 0 1-4 4H27M10 42a14 14 0 0 1 28 0"/>',
  'mail': blk(28, 7, 14, 12, 4, Y) + '<rect x="6" y="13" width="36" height="25" rx="3"/><path d="m7.5 15.5 16.5 12 16.5-12M7.5 36l12-10M40.5 36l-12-10"/>',
  'calendar': blk(8, 28, 14, 12, 4, G) + '<rect x="7" y="10" width="34" height="31" rx="3"/><path d="M7 18h34M15 6v8M33 6v8"/><path d="m29 25 1.6 3.3 3.6.5-2.6 2.5.6 3.6-3.2-1.7-3.2 1.7.6-3.6-2.6-2.5 3.6-.5z"/><path d="M13 26h6M13 32h6"/>',
  'globe': blk(18, 17, 12, 14, 3, Y) + '<circle cx="24" cy="24" r="5"/><circle cx="9" cy="10" r="3"/><circle cx="39" cy="9" r="3"/><circle cx="41" cy="33" r="3"/><circle cx="11" cy="38" r="3"/><circle cx="27" cy="42" r="2.5"/><path d="M11.2 12.2 20.4 20.6M36.7 11.2 27.6 20.7M38.3 31.8 28.8 25.6M13.3 36 20.6 27.6M25.8 39.6 25 29"/>',
  'tag': blk(6, 8, 14, 14, 4, S) + '<path d="M7 22V10a3 3 0 0 1 3-3h12l19 19-15 15z"/><circle cx="15" cy="15" r="3"/><path d="M21 31l10-10"/><circle cx="21.5" cy="23.5" r="1.6"/><circle cx="29" cy="31" r="1.6"/>',
  'metro': blk(26, 9, 12, 22, 4, Y) + '<rect x="12" y="6" width="24" height="28" rx="6"/><path d="M12 19h24M18 34l-5 8M30 34l5 8M15.5 39h17M20 11h8"/><circle cx="18" cy="27" r="1.5" fill="currentColor"/><circle cx="30" cy="27" r="1.5" fill="currentColor"/>',
  'pin': blk(25, 7, 11, 27, 5, Y) + '<path d="M24 41S11 29.4 11 19.5a13 13 0 0 1 26 0C37 29.4 24 41 24 41z"/><circle cx="24" cy="19.5" r="4.5"/><path d="M14 43h20"/>',
  'parking': blk(24, 24, 15, 15, 4, G) + '<rect x="8" y="8" width="32" height="32" rx="7"/><path d="M19 33V15h7a5.5 5.5 0 0 1 0 11h-7"/>',
}

# The client's own icons (resvescowork.pt, wp-content/uploads/2022/02/resves_icons_*.png; originals in
# media-from-site/icons, exported to pages/img/icons/*.webp at 192 px). Where the client has an icon for
# the same thing it is used as is; the drawings above stay only for what their set does not cover
# (layout, water + electricity, virtual office, perks, metro, parking), drawn in the same language.
CLIENT = {
  'desk': 'table-chair', 'wifi': 'internet', 'clean': 'cleaning', 'clock': 'hours', 'coffee': 'coffee',
  'pin': 'location', 'print': 'print', 'phone': 'meeting-room', 'users': 'lounge', 'globe': 'community',
  'support': 'staff', 'calendar': 'art-culture',
}

def build():   # after a rebuild run tools/icons_normalize.py (it adds vector-effect + the shared stroke style)
    out = ['<!-- wi-icons:start -->']
    for k, body in ICONS.items():
        if k in CLIENT:
            out.append(f'  <symbol id="wi-{k}" viewBox="0 0 192 192"><image href="img/icons/{CLIENT[k]}.webp" width="192" height="192"/></symbol>')
            continue
        out.append(f'  <symbol style="stroke-width:var(--icon-stroke)" id="wi-{k}" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">{body}</symbol>')
    out.append('  <!-- wi-icons:end -->')
    return '\n'.join(out)

def main(p):
    s = open(p).read()
    block = build()
    if '<!-- wi-icons:start -->' in s:
        s = re.sub(r'<!-- wi-icons:start -->.*?<!-- wi-icons:end -->', lambda m: block, s, flags=re.S)
    else:
        i = s.index('\n', s.index('<symbol id="b-parking"'))
        s = s[:i + 1] + '  ' + block + '\n' + s[i + 1:]
    # the box's list uses the new set; Location keeps its small round b-* icons
    s = re.sub(r'(<svg class="wi__ic" aria-hidden="true"><use href="#)b-', r'\1wi-', s)
    open(p, 'w').write(s)

if __name__ == '__main__':
    main(sys.argv[1])
