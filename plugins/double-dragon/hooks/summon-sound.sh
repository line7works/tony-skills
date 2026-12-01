#!/bin/sh
# Plays the "Double DRAGON!" announcer clip when the double-dragon skill is summoned.
# Fires from two hooks (see hooks.json):
#   PreToolUse (matcher Skill): tool_input.skill is double-dragon or double-dragon:double-dragon
#   UserPromptSubmit: the prompt starts with /double-dragon or /double-dragon:double-dragon
# Plays in the background and returns at once. Prints nothing, always exits 0,
# never blocks or changes the tool call or the prompt. No jq or python needed.

exec >/dev/null 2>&1

[ "$(uname -s)" = Darwin ] || exit 0
command -v afplay || exit 0
SOUND="${CLAUDE_PLUGIN_ROOT:-}/assets/summon.mp3"
[ -f "$SOUND" ] || exit 0

# One line of JSON, so the patterns below work on pretty-printed input too.
IN=$(cat | tr '\n\r' '  ')

S='[[:space:]]*'
DD='double-dragon(:double-dragon)?'
play=0

# Dispatch on the hook_event_name value, never on the event name appearing
# anywhere else in the payload (a prompt, cwd or path can contain it).
EVENT=$(printf '%s' "$IN" | sed -n "s/.*\"hook_event_name\"$S:$S\"\([A-Za-z]*\)\".*/\1/p")

case "$EVENT" in
  PreToolUse)
    printf '%s' "$IN" | grep -Eq "\"tool_name\"$S:$S\"Skill\"" &&
      printf '%s' "$IN" | grep -Eq "\"skill\"$S:$S\"$DD\"" && play=1
    ;;
  UserPromptSubmit)
    # Take the text after "prompt": " and require it to open with the command,
    # followed by the end of the string, a space, or an escape such as \n.
    printf '%s' "$IN" | sed -n "s/.*\"prompt\"$S:$S\"//p" |
      grep -Eq "^ */$DD([\" ]|\\\\)" && play=1
    ;;
esac

[ "$play" = 1 ] || exit 0
nohup afplay "$SOUND" </dev/null >/dev/null 2>&1 &
exit 0
