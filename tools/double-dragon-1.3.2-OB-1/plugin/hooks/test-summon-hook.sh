#!/bin/sh
# Tests for summon-sound.sh. Run: sh plugins/double-dragon/hooks/test-summon-hook.sh
# Uses a fake afplay on PATH that records its argument, so nothing plays.

HERE=$(cd "$(dirname "$0")" && pwd)
HOOK="$HERE/summon-sound.sh"
ROOT=$(cd "$HERE/.." && pwd)
TMP=$(mktemp -d "${TMPDIR:-/tmp}/dd-hook-test.XXXXXX")
trap 'rm -rf "$TMP"' EXIT

PASS=0
FAIL=0
ok()  { PASS=$((PASS + 1)); echo "ok   - $1"; }
bad() { FAIL=$((FAIL + 1)); echo "FAIL - $1"; }

# A bin dir holding only the tools the hook needs, plus a fake afplay.
make_bin() { # $1 dir, $2 sleep seconds or "none" for no afplay
  mkdir -p "$1"
  for t in cat tr sed grep uname nohup sleep; do
    ln -sf "$(command -v "$t")" "$1/$t"
  done
  if [ "$2" != none ]; then
    cat > "$1/afplay" <<EOF
#!/bin/sh
sleep $2
echo "\$1" >> "$TMP/played"
EOF
    chmod +x "$1/afplay"
  fi
}
make_bin "$TMP/bin-fast" 0
make_bin "$TMP/bin-slow" 5
make_bin "$TMP/bin-none" none

# run_hook <bin dir> <stdin>; sets OUT, ERR, CODE, MS
run_hook() {
  rm -f "$TMP/played" "$TMP/out" "$TMP/err"
  t0=$(perl -MTime::HiRes=time -e 'printf "%d", time*1000')
  printf '%s' "$2" | env -i PATH="$1" CLAUDE_PLUGIN_ROOT="$ROOT" /bin/sh "$HOOK" >"$TMP/out" 2>"$TMP/err"
  CODE=$?
  t1=$(perl -MTime::HiRes=time -e 'printf "%d", time*1000')
  MS=$((t1 - t0))
  OUT=$(cat "$TMP/out"); ERR=$(cat "$TMP/err")
}

# wait up to 2 s for the fake afplay to record
played() {
  i=0
  while [ $i -lt 20 ]; do
    [ -s "$TMP/played" ] && return 0
    sleep 0.1; i=$((i + 1))
  done
  return 1
}

clean() { # name
  if [ "$CODE" -eq 0 ] && [ -z "$OUT" ] && [ -z "$ERR" ]; then ok "$1: exit 0, silent"
  else bad "$1: exit=$CODE stdout=[$OUT] stderr=[$ERR]"; fi
}

expect_play() { # name stdin
  run_hook "$TMP/bin-fast" "$2"; clean "$1"
  if played && [ "$(cat "$TMP/played")" = "$ROOT/assets/summon.mp3" ]; then ok "$1: played summon.mp3"
  else bad "$1: expected play of $ROOT/assets/summon.mp3, got [$(cat "$TMP/played" 2>/dev/null)]"; fi
}

expect_silent() { # name stdin
  run_hook "$TMP/bin-fast" "$2"; clean "$1"
  sleep 0.5
  if [ -e "$TMP/played" ]; then bad "$1: played but should not"; else ok "$1: did not play"; fi
}

skill_json() {
  printf '{"session_id":"s","hook_event_name":"PreToolUse","tool_name":"Skill","tool_input":{"skill":"%s","args":"fix x"},"tool_use_id":"t1"}' "$1"
}
prompt_json() {
  printf '{"session_id":"s","hook_event_name":"UserPromptSubmit","prompt":"%s"}' "$1"
}

expect_play   "Skill double-dragon"                 "$(skill_json double-dragon)"
expect_play   "Skill double-dragon:double-dragon"   "$(skill_json double-dragon:double-dragon)"
expect_play   "Skill pretty-printed JSON" '{
  "hook_event_name": "PreToolUse",
  "tool_name": "Skill",
  "tool_input": { "skill": "double-dragon" }
}'
expect_silent "Skill signoff"                       "$(skill_json signoff)"
expect_silent "Skill double-dragonfly"              "$(skill_json double-dragonfly)"
expect_silent "Skill other, args mention dd"        '{"hook_event_name":"PreToolUse","tool_name":"Skill","tool_input":{"skill":"signoff","args":"{\"skill\": \"double-dragon\"}"}}'
expect_play   "Prompt /double-dragon fix x"         "$(prompt_json '/double-dragon fix x')"
expect_play   "Prompt /double-dragon:double-dragon" "$(prompt_json '/double-dragon:double-dragon')"
expect_play   "Prompt /double-dragon then newline"  "$(prompt_json '/double-dragon\nfix x')"
expect_silent "Prompt mentions mid-sentence"        "$(prompt_json 'please use /double-dragon for this')"
expect_silent "Prompt /double-dragonfly"            "$(prompt_json '/double-dragonfly')"
expect_silent "Prompt plain text"                   "$(prompt_json 'double-dragon fix x')"
expect_play   "Prompt naming PreToolUse"            "$(prompt_json '/double-dragon fix the PreToolUse hook')"
expect_play   "Skill with cwd naming UserPromptSubmit" '{"session_id":"s","cwd":"/tmp/UserPromptSubmit","hook_event_name":"PreToolUse","tool_name":"Skill","tool_input":{"skill":"double-dragon"}}'
expect_silent "Garbage stdin"                      'not json at all {{{'
expect_silent "Empty stdin"                         ''

# Missing afplay: silent, exit 0
run_hook "$TMP/bin-none" "$(skill_json double-dragon)"; clean "Missing afplay"

# Missing sound file: silent, exit 0, no play
rm -f "$TMP/played"
printf '%s' "$(skill_json double-dragon)" | env -i PATH="$TMP/bin-fast" CLAUDE_PLUGIN_ROOT="$TMP/nowhere" /bin/sh "$HOOK" >"$TMP/out" 2>"$TMP/err"
CODE=$?; OUT=$(cat "$TMP/out"); ERR=$(cat "$TMP/err"); clean "Missing sound file"
sleep 0.5; if [ -e "$TMP/played" ]; then bad "Missing sound file: played"; else ok "Missing sound file: did not play"; fi

# Slow afplay: hook still returns at once
run_hook "$TMP/bin-slow" "$(skill_json double-dragon)"; clean "Slow afplay"
if [ "$MS" -lt 1000 ]; then ok "Slow afplay: returned in ${MS} ms"; else bad "Slow afplay: took ${MS} ms"; fi

echo "passed $PASS, failed $FAIL"
[ "$FAIL" -eq 0 ]
