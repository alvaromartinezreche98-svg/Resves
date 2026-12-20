#!/bin/bash
# Refresh the client-review copy at resves.vercel.app/private-offices-v2/ (+ PT) without touching the live pages.
# Builds landing-only, adds new assets only, copies landing/track JS under their own stamped names, commits as Alvaro.
set -e
SRC=/home/coder/resves; T=/home/coder/resves-deploy; L=${TMPDIR:-/tmp}/resves-stage-lp
cd "$SRC"; rm -rf "${L:?}"; python3 tools/stage.py "$L" | tail -1
ST=$(grep -o 'app\.[0-9]*\.css' "$L/private-offices/index.html" | head -1 | grep -o '[0-9]*')
cd "$L"; find . -type f ! -name '*.html' ! -name vercel.json ! -name robots.txt ! -name sitemap.xml | while read f; do
  if [ ! -e "$T/$f" ]; then mkdir -p "$T/$(dirname "$f")"; cp "$f" "$T/$f"; fi; done
cp "$L/assets/landing.js" "$T/assets/landing-v2.$ST.js"; cp "$L/assets/track.js" "$T/assets/track-v2.$ST.js"
python3 - "$L" "$T" "$ST" <<'PY'
import sys,re
L,T,ST=sys.argv[1:]
for src,dst in [('private-offices/index.html','private-offices-v2/index.html'),('pt/escritorios-privados/index.html','pt/escritorios-privados-v2/index.html')]:
    s=open(f'{L}/{src}').read()
    s=re.sub(r'/assets/landing\.js\?v=\d+',f'/assets/landing-v2.{ST}.js',s); s=re.sub(r'/assets/track\.js\?v=\d+',f'/assets/track-v2.{ST}.js',s)
    s=s.replace('/pt/escritorios-privados/','/pt/escritorios-privados-v2/').replace('/private-offices/','/private-offices-v2/')
    if 'noindex' not in s: s=s.replace('<head>','<head>\n<meta name="robots" content="noindex, nofollow">',1)
    open(f'{T}/{dst}','w').write(s)
PY
cd "$T"; git add -A
GIT_AUTHOR_NAME="Alvaro Martinez Reche" GIT_AUTHOR_EMAIL=alvaro.martinez.reche98@gmail.com GIT_COMMITTER_NAME="Alvaro Martinez Reche" GIT_COMMITTER_EMAIL=alvaro.martinez.reche98@gmail.com \
  git commit -q -m "${1:-Offices v2 review update} (stamp $ST)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git log -1 --format='%h %an|%cn'; GIT_SSH_COMMAND=ssh git push origin main 2>&1 | tail -1; echo "STAMP $ST"
