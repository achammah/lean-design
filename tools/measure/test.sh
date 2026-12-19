#!/bin/bash
# Proves the measurer and the hook. Run: bash tools/measure/test.sh   (needs node, python3, WebKit via playwright-core)
# Env: LEAN_PLAYWRIGHT as for measure.mjs. Work files go to tools/measure/evidence/work/.
HERE="$(cd "$(dirname "$0")" && pwd)"
HOOK="$HERE/../../hooks/check-measures.py"
W="$HERE/evidence/work"
PY="$(command -v python3)"
rm -rf "$W" && mkdir -p "$W" && cp "$HERE"/fixtures/*.html "$W"/ || exit 2
PASS=0; FAILN=0
ok()  { PASS=$((PASS+1)); echo "ok   $1"; }
bad() { FAILN=$((FAILN+1)); echo "FAIL $1"; }
jq_() { "$PY" -I -c "import json,sys; j=json.load(open(sys.argv[1])); sys.exit(0 if ($2) else 1)" "$3"; }
chk() { if jq_ "$1" "$2" "$3"; then ok "$1"; else bad "$1"; fi; }
hook() { echo "{\"tool_input\":{\"file_path\":\"$1\"}}" | "${@:2}" "$PY" "$HOOK"; }
C() { echo "next(c for c in j['checks'] if c['id']=='$1')"; }

echo "== measurer on the fixtures"
node "$HERE/measure.mjs" "$W/before.html" > "$W/before.table.txt" 2>&1; BX=$?; cat "$W/before.table.txt"
[ "$BX" = 1 ] && ok "before exits 1" || bad "before exits 1 (got $BX)"
node "$HERE/measure.mjs" "$W/after.html" > "$W/after.table.txt" 2>&1; AX=$?; cat "$W/after.table.txt"
[ "$AX" = 0 ] && ok "after exits 0" || bad "after exits 0 (got $AX)"
chk "before fails exactly spacing, emoji, title-style, hues" "j['summary']['failed']==['spacing','emoji','title-style','hues']" "$W/before.measures.json"
chk "before counts 5 hues (magenta, amber, teal, violet, pink)" "$(C hues)['values']['count']==5" "$W/before.measures.json"
chk "before off-scale values are 9,13,21,26" "$(C spacing)['values']['offScale']==[9,13,21,26]" "$W/before.measures.json"
chk "before has 3 emoji, 1 in a heading" "$(C emoji)['values']['count']==3 and $(C emoji)['values']['inHeadings']==1" "$W/before.measures.json"
chk "before has 5 fill colours" "$(C fill-colours)['values']['count']==5" "$W/before.measures.json"
chk "before title has 2 colours" "len($(C title-style)['values']['titles'][0]['colors'])==2" "$W/before.measures.json"
chk "after passes all, only gap is 16" "j['summary']['failed']==[] and $(C spacing)['values']['gaps']==[16]" "$W/after.measures.json"

echo "== other checks on a bad page and the config"
cat > "$W/bad.html" <<'HTML'
<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0}body{font-family:Arial,sans-serif;background:#fff;padding:16px}
.g{background:linear-gradient(#f00,#00f);color:#fff;font-size:16px;padding:16px;box-shadow:0 0 20px #f0f;backdrop-filter:blur(4px)}
.s{color:#bbb;font-size:14px;margin-top:16px}.b{width:16px;height:16px;margin-top:16px}
.p{margin-top:16px;width:1100px;font-size:14px;color:#222}
</style></head><body><h1>Plain <em>slanted</em></h1>
<div class="g">on a gradient</div><div class="s">pale grey on white</div>
<button class="b" style="display:block">x</button>
<p class="p">One long paragraph that is deliberately wider than eighty characters so that the line length check has to fail on it, because the box is very wide.</p>
</body></html>
HTML
echo '{"effects":{"gradients":"off","shadows":"off","blur":"off"}}' > "$W/bad.design.json"
node "$HERE/measure.mjs" "$W/bad.html" > "$W/bad.table.txt" 2>&1; cat "$W/bad.table.txt"
chk "bad page: contrast fails on pale grey" "any(c['id']=='contrast' and not c['pass'] for c in j['checks'])" "$W/bad.measures.json"
chk "bad page: tap target 16x16 fails" "any(c['id']=='tap-targets' and not c['pass'] for c in j['checks'])" "$W/bad.measures.json"
chk "bad page: line length fails" "any(c['id']=='line-length' and not c['pass'] for c in j['checks'])" "$W/bad.measures.json"
chk "bad page: italic mixed with upright in h1 fails" "any(c['id']=='title-style' and not c['pass'] for c in j['checks'])" "$W/bad.measures.json"
chk "bad page: gradient, shadow, blur fail when config sets them off" "all(any(c['id']==i and not c['pass'] for c in j['checks']) for i in ('gradients','shadows','blur'))" "$W/bad.measures.json"
chk "bad page: text on a gradient is skipped, not scored" "$(C contrast)['values']['skipped']>=1" "$W/bad.measures.json"
for G in "FAF7F2 cream" "F7F5F3 warm-grey" "F5F5F5 neutral" "FFFFFF white" "EEF3FB cool" "1B2B4A navy"; do
  set -- $G
  sed "s/body{width:1280px;/body{background:#$1;width:1280px;/" "$W/after.html" > "$W/g-$2.html"
  grep -q "#$1" "$W/g-$2.html" || bad "ground fixture $2 holds #$1"
  node "$HERE/measure.mjs" "$W/g-$2.html" > "$W/g-$2.table.txt" 2>&1
  case $2 in cream|warm-grey) want=False;; *) want=True;; esac
  chk "cream-ground on #$1 ($2) passes=$want" "$(C cream-ground)['pass']==$want" "$W/g-$2.measures.json"
done
cp "$W/after.html" "$W/limits.html"; echo '{"limits":{"sizes":2},"scale":[16]}' > "$W/limits.design.json"
node "$HERE/measure.mjs" "$W/limits.html" > "$W/limits.table.txt" 2>&1
chk "config limit sizes=2 fails type-sizes; scale [16] fails padding 8" "set(j['summary']['failed'])=={'type-sizes','spacing'}" "$W/limits.measures.json"
cp "$W/after.html" "$W/def.html"
node "$HERE/measure.mjs" "$W/def.html" --config "$W/limits.design.json" > "$W/def.table.txt" 2>&1
chk "--config path is used" "j['config']=='limits.design.json' and 'type-sizes' in j['summary']['failed']" "$W/def.measures.json"

echo "== the six checks of a finance dashboard review: filled labels, hues, initials, gradient surfaces, proportion"
cat > "$W/six-bad.html" <<'HTML'
<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0}body{font-family:Arial,sans-serif;background:#fff;color:#222;padding:16px}
.cta{background:#06B6D4;color:#0B1220;padding:8px 16px;border:0;font-size:14px}
.tag{display:inline-block;padding:4px 8px;font-size:12px;color:#fff}
.av{display:inline-block;width:32px;height:32px;border-radius:16px;color:#fff;font-size:12px;line-height:32px;text-align:center}
.ring{width:64px;height:64px;border-radius:32px;background:conic-gradient(#22C55E 70%,#E5E7EB 0)}
.card{padding:16px;background:linear-gradient(135deg,#1D4ED8,#7C3AED);color:#fff}
.glow{width:48px;height:16px;background:#0F172A;box-shadow:0 0 24px rgba(236,72,153,.8)}
.bar{display:flex;width:300px;height:8px}.bar div{height:8px}
</style></head><body>
<button class="cta">Send reminders</button>
<div><span class="tag" style="background:#B91C1C">Late</span><span class="tag" style="background:#047857">Paid</span><span class="tag" style="background:#6D28D9">VIP</span></div>
<div class="who"><span class="av" style="background:#1D4ED8">AB</span><span class="av" style="background:#B45309">CD</span><span class="av" style="background:#BE185D">EF</span></div>
<div class="ring"></div><div class="card">Revenue</div><div class="glow"></div>
<div class="bar" data-chart><div data-value="10" style="width:100px;background:#111"></div><div data-value="30" style="width:100px;background:#666"></div><div data-value="60" style="width:100px;background:#aaa"></div></div>
</body></html>
HTML
cat > "$W/six-good.html" <<'HTML'
<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0}body{font-family:Arial,sans-serif;background:#fff;color:#222;padding:16px}
.cta{background:#1E3A8A;color:#fff;padding:8px 16px;border:0;font-size:14px}
.soft{display:inline-block;padding:4px 8px;font-size:12px;background:#DBEAFE;color:#1E3A8A}
.av{display:inline-block;width:32px;height:32px;border-radius:16px;background:#E5E7EB;color:#111;font-size:12px;line-height:32px;text-align:center}
.ring{width:64px;height:64px;border-radius:32px;background:conic-gradient(#1E3A8A 70%,#E5E7EB 0)}
.late{color:#B91C1C}
.bar{display:flex;width:300px;height:8px}.bar div{height:8px}
</style></head><body>
<button class="cta">Send reminders</button>
<p><span class="soft">Due soon</span> <span style="color:#3B82F6">blue at another lightness</span></p>
<ul><li><span class="av">AB</span> Ana Berg, owes 1,200 EUR, <span class="late">12 days late</span></li><li><span class="av">CD</span> Carl Dunn, owes 300 EUR</li></ul>
<div class="ring"></div>
<p>Paid share by month, one bar part per month:</p>
<div class="bar" data-chart><div data-value="10" style="width:30px;background:#111"></div><div data-value="30" style="width:90px;background:#666"></div><div data-value="60" style="width:180px;background:#aaa"></div></div>
</body></html>
HTML
node "$HERE/measure.mjs" "$W/six-bad.html" > "$W/six-bad.table.txt" 2>&1; cat "$W/six-bad.table.txt"
node "$HERE/measure.mjs" "$W/six-good.html" > "$W/six-good.table.txt" 2>&1; cat "$W/six-good.table.txt"
F() { echo "next(c for c in j['checks'] if c['id']=='$1')['pass']"; }
chk "filled-labels: dark text on a cyan fill fails" "not $(F filled-labels) and 'button.cta' in $(C filled-labels)['failed'][0]" "$W/six-bad.measures.json"
chk "filled-labels: white text on a deep blue fill, and a pale soft label, pass" "$(F filled-labels)" "$W/six-good.measures.json"
chk "hues: cyan, red, green, violet, blue, amber, pink fail the limit of 4" "not $(F hues) and $(C hues)['values']['count']>=6" "$W/six-bad.measures.json"
chk "hues: one blue at three lightnesses and one red count as 2" "$(F hues) and $(C hues)['values']['count']==2" "$W/six-good.measures.json"
chk "initials: three discs with no name fail" "not $(F initials) and len($(C initials)['values']['alone'])==3" "$W/six-bad.measures.json"
chk "initials: discs beside names pass" "$(F initials) and $(C initials)['values']['count']==2" "$W/six-good.measures.json"
chk "gradient-surfaces: a ring, a gradient card and a pink glow count 3, over the limit of 1" "not $(F gradient-surfaces) and $(C gradient-surfaces)['values']['count']==3" "$W/six-bad.measures.json"
chk "gradient-surfaces: one ring passes" "$(F gradient-surfaces) and $(C gradient-surfaces)['values']['count']==1" "$W/six-good.measures.json"
chk "proportion: three equal parts for 10, 30 and 60 fail" "not $(F proportion) and len($(C proportion)['values']['off'])>=2" "$W/six-bad.measures.json"
chk "proportion: parts at 30, 90 and 180 px for 10, 30 and 60 pass" "$(F proportion) and $(C proportion)['values']['charts']==1" "$W/six-good.measures.json"
chk "proportion: a page with no data-value is not failed" "$(F proportion) and $(C proportion)['values']['charts']==0" "$W/after.measures.json"
cp "$W/six-bad.html" "$W/six-set.html"; echo '{"limits":{"hues":8,"gradientSurfaces":3}}' > "$W/six-set.design.json"
node "$HERE/measure.mjs" "$W/six-set.html" > "$W/six-set.table.txt" 2>&1
chk "a picked setting raises the bounds: hues 8 and gradient surfaces 3 pass" "$(F hues) and $(F gradient-surfaces)" "$W/six-set.measures.json"

echo "== hook"
hook "$W/before.html" > "$W/hook-before.out" 2>&1; cat "$W/hook-before.out"; echo
chk "hook blocks the before page" "j['decision']=='block'" "$W/hook-before.out"
chk "hook names spacing with values, emoji and title-style" "all(k in j['reason'] for k in ('- spacing:','- emoji:','- title-style:','26'))" "$W/hook-before.out"
hook "$W/after.html" > "$W/hook-after.out" 2>&1
[ ! -s "$W/hook-after.out" ] && ok "hook passes the after page silently" || bad "hook passes the after page silently"
cp "$W/before.html" "$W/ex.html"; echo '{"exceptions":{"spacing":"owner: tight on purpose","emoji":"owner: keep the rocket","hues":"owner: five chip colours on purpose","title-style":""}}' > "$W/ex.design.json"
hook "$W/ex.html" > "$W/hook-ex-empty.out" 2>&1
chk "exception with empty words is ignored (title-style blocks, others waived)" "j['decision']=='block' and '- title-style:' in j['reason'] and '- spacing:' not in j['reason'] and 'owner: keep the rocket' in j['reason']" "$W/hook-ex-empty.out"
echo '{"exceptions":{"spacing":"owner: tight on purpose","emoji":"owner: keep the rocket","hues":"owner: five chip colours on purpose","title-style":"owner: brand colour"}}' > "$W/ex.design.json"
hook "$W/ex.html" > "$W/hook-ex.out" 2>&1
chk "all four exceptions with words: no block" "'decision' not in j and 'owner exceptions' in j['hookSpecificOutput']['additionalContext']" "$W/hook-ex.out"
hook "$W/before.html" env PATH="" > "$W/hook-nonode.out" 2>&1
chk "node missing: says so, does not block" "'decision' not in j and 'node is not installed' in j['hookSpecificOutput']['additionalContext']" "$W/hook-nonode.out"
hook "$W/before.html" env LEAN_PLAYWRIGHT=/nonexistent/playwright-core/index.js > "$W/hook-nobrowser.out" 2>&1
chk "browser module missing: says so, does not block" "'decision' not in j and 'skipped' in j['hookSpecificOutput']['additionalContext'] and 'exit 3' in j['hookSpecificOutput']['additionalContext']" "$W/hook-nobrowser.out"
echo '{"tool_input":{"file_path":"'"$W"'/before.table.txt"}}' | "$PY" "$HOOK" > "$W/hook-nonhtml.out" 2>&1
[ ! -s "$W/hook-nonhtml.out" ] && ok "non-html file is ignored" || bad "non-html file is ignored"

echo "== $PASS passed, $FAILN failed"
[ "$FAILN" = 0 ]
