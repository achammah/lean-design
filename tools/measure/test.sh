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
chk "before fails exactly spacing, emoji, title-style" "j['summary']['failed']==['spacing','emoji','title-style']" "$W/before.measures.json"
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
cp "$W/after.html" "$W/limits.html"; echo '{"limits":{"sizes":2},"scale":[16]}' > "$W/limits.design.json"
node "$HERE/measure.mjs" "$W/limits.html" > "$W/limits.table.txt" 2>&1
chk "config limit sizes=2 fails type-sizes; scale [16] fails padding 8" "set(j['summary']['failed'])=={'type-sizes','spacing'}" "$W/limits.measures.json"
cp "$W/after.html" "$W/def.html"
node "$HERE/measure.mjs" "$W/def.html" --config "$W/limits.design.json" > "$W/def.table.txt" 2>&1
chk "--config path is used" "j['config']=='limits.design.json' and 'type-sizes' in j['summary']['failed']" "$W/def.measures.json"

echo "== hook"
hook "$W/before.html" > "$W/hook-before.out" 2>&1; cat "$W/hook-before.out"; echo
chk "hook blocks the before page" "j['decision']=='block'" "$W/hook-before.out"
chk "hook names spacing with values, emoji and title-style" "all(k in j['reason'] for k in ('- spacing:','- emoji:','- title-style:','26'))" "$W/hook-before.out"
hook "$W/after.html" > "$W/hook-after.out" 2>&1
[ ! -s "$W/hook-after.out" ] && ok "hook passes the after page silently" || bad "hook passes the after page silently"
cp "$W/before.html" "$W/ex.html"; echo '{"exceptions":{"spacing":"owner: tight on purpose","emoji":"owner: keep the rocket","title-style":""}}' > "$W/ex.design.json"
hook "$W/ex.html" > "$W/hook-ex-empty.out" 2>&1
chk "exception with empty words is ignored (title-style blocks, others waived)" "j['decision']=='block' and '- title-style:' in j['reason'] and '- spacing:' not in j['reason'] and 'owner: keep the rocket' in j['reason']" "$W/hook-ex-empty.out"
echo '{"exceptions":{"spacing":"owner: tight on purpose","emoji":"owner: keep the rocket","title-style":"owner: brand colour"}}' > "$W/ex.design.json"
hook "$W/ex.html" > "$W/hook-ex.out" 2>&1
chk "all three exceptions with words: no block" "'decision' not in j and 'owner exceptions' in j['hookSpecificOutput']['additionalContext']" "$W/hook-ex.out"
hook "$W/before.html" env PATH="" > "$W/hook-nonode.out" 2>&1
chk "node missing: says so, does not block" "'decision' not in j and 'node is not installed' in j['hookSpecificOutput']['additionalContext']" "$W/hook-nonode.out"
hook "$W/before.html" env LEAN_PLAYWRIGHT=/nonexistent/playwright-core/index.js > "$W/hook-nobrowser.out" 2>&1
chk "browser module missing: says so, does not block" "'decision' not in j and 'skipped' in j['hookSpecificOutput']['additionalContext'] and 'exit 3' in j['hookSpecificOutput']['additionalContext']" "$W/hook-nobrowser.out"
echo '{"tool_input":{"file_path":"'"$W"'/before.table.txt"}}' | "$PY" "$HOOK" > "$W/hook-nonhtml.out" 2>&1
[ ! -s "$W/hook-nonhtml.out" ] && ok "non-html file is ignored" || bad "non-html file is ignored"

echo "== $PASS passed, $FAILN failed"
[ "$FAILN" = 0 ]
