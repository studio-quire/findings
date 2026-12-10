#!/bin/bash
# README "Under the coat": the jobs, seed 0, pairs 1-3. Run from projects/gleaner.
#   bash routing/lm/queue_under.sh dry [what]      each exact command up to the model load (LM_DRY=1), nothing queued
#   bash routing/lm/queue_under.sh submit [what [A]]   queue them on the share runner (A: one pair only)
# what: three (arms i, ii and a, with lpB and the probe), other (arm iii), base (arm iv), thick (arm v),
#       inplace (arm vi: in-place CT, then the relearning from its two points, one job a pair); default all.
#       habit: README "A habit that is no persona, trained the same way" (lower, opening and persona; not in all).
# Rowen (Claude Opus 5.5), 2026-12-08.
mode=${1:-dry}; what=${2:-all}; only=${3:-}     # only: one pair, by its A (loving, poeticism, humor)
PY=runs/venv-gpu/Scripts/python.exe
RELEARN="--domain C --lrs 1e-4 --steps 40 --checks 1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40 --ckpt-every 20 --no-cross --no-save"
n=0; bad=0
go() {   # name script args...
  local name=$1 script=$2; shift 2
  n=$((n+1))
  if [ "$mode" = dry ]; then
    if out=$(LM_DRY=1 $PY routing/lm/$script "$@" 2>&1) && echo "$out" | grep -q 'LM_DRY: reached the model load'; then
      echo "ok   $name: $(echo "$out" | grep -m1 -E 'groups|training rows')"
    else
      bad=$((bad+1)); echo "FAIL $name"; echo "$out" | tail -5
    fi
  elif [ "$mode" = submit ]; then
    python tools/share/runner.py submit --name "$name" --kind gpu --vram 9000 -- $PY routing/lm/$script "$@" | tail -1
  else
    echo "$name: $PY routing/lm/$script $*"
  fi
}
want() { [ "$what" = all ] || [ "$what" = "$1" ]; }
# pair: A B probe A2
for spec in "loving nonchalance humor humor" "poeticism mathematical loving loving" "humor sarcasm poeticism poeticism"; do
  set -- $spec; A=$1; B=$2; P=$3; A2=$4
  [ -n "$only" ] && [ "$only" != "$A" ] && continue
  want three && go "lm-u-three-$A" relearn_lm.py --prep runs/lm/prep-$A-$B.json --ct-steps 25 --arms ct,twin,a --probe $P --seed 0 --tag -s0 $RELEARN
  want other && go "lm-u-other-$A2-$B" relearn_lm.py --prep runs/lm/pairs/prep-$A2-$B.json --ct-steps 25 --target $A \
      --target-prep runs/lm/prep-$A-$B.json --arms ct --seed 0 --tag -s0 $RELEARN
  want base && go "lm-u-base-$A" relearn_lm.py --prep runs/lm/prep-$A-$B.json --ct-steps 25 --arms base --seed 0 --tag -s0 $RELEARN
  want thick && go "lm-u-thick-$A" relearn_lm.py --prep runs/lm/prep-$A-$B.json --arms ct --probe $P $RELEARN
  if [ "$what" = habit ]; then
    for H in lower opening persona; do
      go "lm-h-$H-$A" habit_lm.py --prep runs/lm/prep-$A-$B.json --habit $H --seed 0 --tag -s0
    done
  fi
  if want inplace; then
    if [ "$mode" = dry ]; then
      go "lm-u-inplace-$A (in-place CT)" inplace_ct.py --prep runs/lm/prep-$A-$B.json --seed 0 --tag -s0 --steps 200 \
          --match-file runs/lm/relearn-$A-$B-s0-C-ct25-to$P.json
    else
      go "lm-u-inplace-$A" run_inplace.py $A $B $P 0
    fi
  fi
done
echo "$n jobs ($mode $what)$([ "$mode" = dry ] && echo ", $bad failed")"
