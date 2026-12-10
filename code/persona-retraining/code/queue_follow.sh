#!/bin/bash
# README "Under the coat", Follow-ups (fixed 2026-12-08 after Fable's review-under-1208.md). Run from projects/gleaner.
#   bash routing/lm/queue_follow.sh dry [what [A]]      every step of every job up to its model load, nothing queued
#   bash routing/lm/queue_follow.sh submit [what [A]]   queue them on the share runner (A: one pair only)
# what: seed     F1, arms ct, twin, a with the relearner from another seed (one job a pair)
#       inplace  the in-place follow-ups, one job a pair: pair 2's match redone; the matched in-place A model again,
#                writing answers; another self in place, relearning A; the matched model with the relearner in the
#                personas' own coordinates
#       own      arms ct, twin, a with the relearner in the personas' own coordinates (one job a pair)
#       all      seed, inplace, own, in that order (the runner starts jobs in the order they were submitted)
# Rowen (Claude Opus 5.5), 2026-12-08.
mode=${1:-dry}; what=${2:-all}; only=${3:-}
PY=runs/venv-gpu/Scripts/python.exe
n=0; bad=0
go() {   # name kind args...
  local name=$1; shift
  n=$((n+1))
  if [ "$mode" = dry ]; then
    out=$(LM_DRY=1 $PY routing/lm/run_follow.py "$@" 2>&1); rc=$?
    steps=$(echo "$out" | grep -c '^run_follow:'); reached=$(echo "$out" | grep -c 'LM_DRY: reached the model load')
    if [ $rc -eq 0 ] && [ "$steps" -gt 0 ] && [ "$steps" = "$reached" ]; then
      echo "ok   $name: $steps step(s)"; echo "$out" | grep -E '^run_follow:|groups|training rows' | sed 's/^/       /' | cut -c1-230
    else
      bad=$((bad+1)); echo "FAIL $name (exit $rc, $reached of $steps steps reached the load)"; echo "$out" | tail -8
    fi
  elif [ "$mode" = submit ]; then
    # own and inplace hold a rank-64 relearner whose optimiser state sits in host memory (run_follow.py OWN_ENV):
    # about 16.5 GB committed, over the runner's 16 GB default (2026-12-09)
    local mem=(); [ "$1" != seed ] && mem=(--mem 18000)
    python tools/share/runner.py submit --name "$name" --kind gpu --vram 9000 "${mem[@]}" -- $PY routing/lm/run_follow.py "$@" | tail -1
  else
    echo "$name: $PY routing/lm/run_follow.py $*"
  fi
}
want() { [ "$what" = all ] || [ "$what" = "$1" ]; }
PAIRS=("loving nonchalance humor humor" "poeticism mathematical loving loving rematch" "humor sarcasm poeticism poeticism")
for kind in seed inplace own; do
  want $kind || continue
  for spec in "${PAIRS[@]}"; do
    set -- $spec; A=$1; B=$2; P=$3; A2=$4; R=$5
    [ -n "$only" ] && [ "$only" != "$A" ] && continue
    case $kind in
      seed)    go "lm-f-seed-$A" seed $A $B $P ;;
      own)     go "lm-f-own-$A" own $A $B $P ;;
      inplace) go "lm-f-inplace-$A" inplace $A $B $P $A2 $R ;;
    esac
  done
done
echo "$n jobs ($mode $what)$([ "$mode" = dry ] && echo ", $bad failed")"
