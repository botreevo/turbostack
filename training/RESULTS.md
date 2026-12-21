# Experiment record

The primary metrics are points per 100 drops under continuous play and total points in a 100-piece countdown race. Always specify the horizon schedule, starting distribution, survivor replacement and score unit. Fixed 130-line historical games have a different objective.

## Zen training and pooling

| Self-play configuration | Completed seeds | Mean training time | Points/100 at 13–14 min | Final million decisions | Top-outs per final million |
|---|---:|---:|---:|---:|---:|
| Four disjoint bands | 16 | 14.9 min | 6,422 | 6,432 | 3,953 |
| 16 overlapping bands | 4 | 40.0 min | 6,540 | 6,526 | 4,022 |

[Per-seed measurements](results/stride.csv) come from live countdown training, 17 million decisions per seed. Two baseline attempts collapsed and were retried. Both use width 32. The stride-one pilot adds 1.5% in the final window at 2.69× elapsed time. Its four scores span 6,393–6,657. Changing stride also changes parameter count (4,993 to 17,281) and fan-in. The small sample does not isolate a stride effect. Next compare widths and shapes at equal elapsed time and equal decisions.

![Log-time learning curves](results/Zen-countdown-30m.png)

The 16 networks averaged 6,426 over their last minute. A different cohort of 64 averaged 6,439 with weights frozen for 100,000 more countdown decisions each from their final live states. The chart rounds their mean 28.2 minutes to 30. This is weak evidence for improvement after 15 minutes. The sharp early rise occurs at different times by seed. The [older pool](results/zen-64.csv) recorded only four checkpoints per network. Its [fixed-horizon re-evaluation](results/checkpoint-replay.csv) averaged 6,710, 6,787, 6,835 and 6,842 at updates 8k, 16k, 24k and 32k. One failed attempt was replaced. Do not compare those rolling scores directly to the countdown training curve.

## Network width

| Width | Seeds | Run time (relative) | Final 1,000 updates | SD | Range | Top-outs per final 1,000 updates | Collapse retries |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 16 | 0.37× | 6,112 | 319 | 5,422–6,453 | 4,764 | 1 |
| 16 | 16 | 0.53× | 6,386 | 163 | 5,935–6,580 | 4,023 | 0 |
| 32 | 16 | 1× | 6,413 | 90 | 6,259–6,587 | 3,832 | 0 |
| 64 | 16 | 2.66× | 6,429 | 96 | 6,264–6,566 | 3,804 | 1 |

Baseline configuration (four disjoint bands, 17,000 updates), changing only `WIDTH`. All four cohorts ran on one machine with four concurrent workers. Width 32 took 537 s per run there, so use the relative times, not the absolute times in the table above. [Per-seed data](results/width-sweep.csv) is reproducible with `make ARCH=native WIDTH=$w BUILD=build-w$w all` and then `COMPUTE_INPUT=build-w$w WORKERS=4 python3 tools/pool.py 16 17000`.

![Width sweep curves](results/width-sweep.png)

- Width 32 is enough. Width 64 adds 16 ± 33 points (standard error), so the difference is not distinguishable from zero, and costs 2.7× the time. The plateau near 5,500 and the slow climb to about 6,400 have the same shape at every width, so they are not a capacity limit.
- Narrow networks learn more per second but are less stable. Width 8 runs peak at a mean of about 6,330 in some 1,000-update window, and 13 of the 16 then lose ground. Runs 1, 9 and 15 lose 600 to 900 points. Width 16 has one weak seed (5,935).
- Wider networks jump earlier when counted in updates. The median run reaches a trailing-100 score of 5,000 at update 659 for width 8 and update 408 for width 64. Measured in seconds, the order reverses.
- At equal elapsed time, the narrowest width that has not degraded leads. That is width 16 until about 280 s and width 32 after that. Width 64 never leads within 17,000 updates.

## Horizon 500 at width 16

| Countdown horizon | Seeds | Final 1,000 updates | SD | SE | Range | Top-outs per final 1,000 updates | Collapse retries | Update to 5,000 (median) | Seconds per run |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 500 | 64 | 6,365 | 299 | 37 | 5,797–6,845 | 1,122 | 2 | 692 | 384 |
| 100 | 16 | 6,466 | 107 | 27 | 6,273–6,624 | 4,039 | 0 | 464 | 368 |

Width 16, four disjoint bands, 30,000 updates, otherwise baseline. Only `CAP` differs. Both pools ran on one 4-core machine with four workers, one pool after the other. Scores are points per 100 training pieces. [Per-seed data](results/horizon-500.csv).

![Horizon 500 vs 100 curves](results/horizon-500-v1.png)

- In training, horizon 500 scores 101 ± 46 (standard error) less than horizon 100, and tops out a quarter as often. The two scores measure different objectives.
- Horizon 500 is bimodal. 27 of 64 seeds finish above 6,450, at 6,455–6,845, and the best 15 beat every control. The rest finish at 5,797–6,396. The high group scores through Tetrises (46,700 against 41,100 per final 1,000 updates) and tops out no more often.
- Horizon 500 learns more slowly. After the first jump it falls back to about 4,700 for several thousand updates, where horizon 100 holds about 5,500. The median run reaches a trailing-100 score of 5,000 at update 692, against 464.
- It is less stable late. A run's best 1,000-update window beats its final window by a mean of 166 (median 118, maximum 571). 12 of 64 runs lose more than 300 points from their best. For horizon 100 the mean is 97 and the maximum 184.
- The cost per update hardly changes: 384 s against 368 s per run.

### Evaluation in a shared game

[Per-model evaluations](results/horizon-500-eval.csv) used each final EMA model alone, on blocks 0–15. Every model saw the same streams: 320,000 continuous pieces after warm-up and 4,096 races from empty. Differences are between group means, with standard errors over models.

| Game | Horizon 500 | Horizon 100 | Difference |
|---|---:|---:|---:|
| 100-piece countdown races, both planning at ≤100 | 5,498 | 6,046 | −548 ± 60 |
| Continuous play, both planning at 100 (points/100) | 6,513 | 6,687 | −173 ± 56 |
| 500-piece countdown races | 28,981 | 28,828 | +153 ± 343 |
| Continuous play, each at its own cap (points/100) | 6,288 | 6,687 | −398 ± 59 |
| Deaths per million, same | 358 | 694 | |

- On horizons up to 100, the horizon-500 models are clearly worse. Only a fifth of their training decisions have 100 or fewer pieces remaining.
- In 500-piece races the groups are indistinguishable. A horizon-100 model there plans 100 ahead until the last 100 pieces, then counts down (`RACE_H=500 PLAY_H=100`). It never needs extrapolation. The horizon-500 model plans over the true remaining horizon. Its scores vary more by seed (SD 1,774 against 1,047). The bimodal split carries over: the high training group averages 29,941, the rest 28,280.
- Planning 500 ahead halves deaths in continuous play but gives up 6% of points.
- Training to horizon 500 does not lift the plateau near 6,450. It splits the seeds into a stronger and a weaker strategy. Picking the best seeds by training score might help, but the experiment does not test that selection on fresh streams.

### Ensembles

On fresh blocks 16–31, ensembles average members' raw predicted points, as in `build/eval`. Single networks were picked on blocks 0–15. Differences are paired over the same 4,096 races.

| Player | 500-piece races | Continuous points/100 | Deaths per million |
|---|---:|---:|---:|
| Horizon 500, all 64 averaged | 28,982 | 6,116 | 178 |
| Horizon 500, best single (run 16) | 31,762 | 6,879 | 234 |
| Horizon 500, best by training score (run 49) | 20,263 | 5,413 | 1,172 |
| Horizon 100, all 16 averaged (plans ≤100) | 31,452 | 7,102 | 525 |
| Horizon 100, best single (run 15) | 31,111 | 6,804 | 475 |

- Averaging all 64 horizon-500 networks plays no better than their average member (28,981), and 2,781 ± 149 worse than run 16. It plays very safely: it has the fewest deaths but also the fewest points. Six of the seven single networks retested beat it.
- Averaging works for horizon 100. The 16-control ensemble beats its best member by 341 ± 192 in races and 298 ± 43 in continuous play, as the width-32 ensembles above did. It ties run 16 (run 16 leads by 311 ± 179) and beats the 64-network ensemble by 2,470 ± 168.
- On blocks 16–19, averaging only the 27 seeds that trained above 6,450 is worse still, 2,470 ± 256 below all 64. Averaging the other 37 is 1,608 ± 261 better than all 64. The networks that are strongest alone combine worst. Mutually incompatible strategies, such as wells in different columns, would explain this, but that remains untested. Dropping run 49 changes nothing (+155 ± 204).
- Training score is a poor guide to long races. Run 49 had the best final training score but scores 20,263 in 500-piece races, while it is normal at horizon 100 (5,805 in 100-piece races).

```sh
make ARCH=native WIDTH=16 CAP=500 BUILD=build-w16-c500 all
make ARCH=native WIDTH=16 CAP=100 BUILD=build-w16-c100 all
COMPUTE_INPUT=build-w16-c500 COMPUTE_OUTPUT=runs/w16-c500 WORKERS=4 python3 tools/pool.py 64 30000
COMPUTE_INPUT=build-w16-c100 COMPUTE_OUTPUT=runs/w16-c100 WORKERS=4 python3 tools/pool.py 16 30000
python3 tools/horizon.py runs/w16-c500 runs/w16-c100 --csv results/horizon-500.csv --plot results/horizon-500-v1.png
make ARCH=native WIDTH=16 CAP=500 BUILD=build-e500-h500 CFLAGS=-DPLAY_H=500 build-e500-h500/eval
make ARCH=native WIDTH=16 CAP=500 BUILD=build-e500-h100 CFLAGS=-DPLAY_H=100 build-e500-h100/eval
make ARCH=native WIDTH=16 CAP=100 BUILD=build-e100-r500 CFLAGS="-DPLAY_H=100 -DRACE_H=500" build-e100-r500/eval
make ARCH=native WIDTH=16 CAP=100 BUILD=build-e100-h100 build-e100-h100/eval
python3 tools/evalpool.py results/horizon-500-eval.csv build-e500-h500:runs/w16-c500 build-e500-h100:runs/w16-c500 \
  build-e100-r500:runs/w16-c100 build-e100-h100:runs/w16-c100
```

## Ensemble size and symmetry

[Manifest](results/zen-lineages.json) fixes four disjoint groups A–D of 16. At each size, partition each group into consecutive blocks once. This tests 124 policies. Each plays 100,000 scored H100 drops across 40 slots after 1,000 warm-up rounds and 512 shared countdown races from empty. Top-outs count in the denominator. A dead slot copies a uniformly chosen survivor and keeps its piece stream.

| Members | Rolling points/100 | Deaths/million | Race points | Mirror gap | Disrupted gap | Move mismatch |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 6,842 | 735 | 6,232 | 70 | 200 | 11.23% |
| 2 | 7,026 | 606 | 6,403 | 52 | 158 | 8.57% |
| 4 | 7,109 | 574 | 6,498 | 38 | 128 | 6.60% |
| 8 | 7,133 | 528 | 6,540 | 32 | 114 | 5.06% |
| 16 | 7,097 | 535 | 6,598 | 17 | 102 | 3.93% |

[All evaluations](results/zen-ensemble-results.csv) · [Group means](results/groups.csv) · [Charts](results/zen-sweep.png) · [Opening moves](results/zen-openings.png)

All four groups improved over their members’ average. The 16-member race advantage over individuals was 365 ± 72 points. The gain over eight was 57 ± 66. These approximate 95% intervals are over matched piece sequences for fixed players.

Mirror gaps are mean absolute forecast differences in points on 2,000 boards, half from H20 and half from H100. Disruption adds up to four random live moves. Reflect the piece too (J/L, S/Z). Five positions lacked a bijection of legal afterstates and are excluded only from move comparisons. Groups of 16 agreed on 95.6% of ordinary moves and six of seven openings. Disrupted signed gaps correlated 0.82 between groups. [Randomly reversing each member’s gap sign](results/random-sign.csv) gave 51 points versus 102 observed. Shared asymmetry remains. Its cause is unresolved.

## Full ensemble against selected players

On fresh matched streams (160,000 rolling drops and 2,048 races per policy), the 64-network mean earned **7,165** rolling and **6,508** in races. Previous leaders 38 and 39 earned 7,075 rolling and 6,357 in races respectively. The paired advantages were 90 ± 140 and 151 ± 94. Against 39 the ensemble had 51.6% ± 2.2 percentage points win share, ties split. Retested 38, 39, 49 and 63, not all 64 singles. See [block data](results/duel) and the analysis command in the README.

The proposed distillation loop remains untested. Keep A–D independent, teach fresh students the within-group average, then let them continue self-play. Track strength and between-group agreement at both stages. This uses prior play and is a separate experiment from scratch training.

## Horizon and survival

[Zen 2 pilots](results/zen2.csv) cover rolling and countdown training with caps of 100 and 500. One seed per cell. The rolling-500 player scored 30,054 in 500-piece races versus 28,173 for countdown-500. The cap-500 evaluations were reconstructed from the final EMA weights.

[Pool age](results/zen-age-bins.csv) matters. With the countdown-100 model playing rolling H100, expected remaining lifetime was 1,660 pieces from empty and about 1,569 after warm-up. Death within 100 moves rose from 2.73% to 6.18%. Sample from a warmed survivor population for comparisons.

[Extrapolation](results/extrapolation.txt) used 12 independent pools per setting, 40 slots, 1,000 warm-up rounds and 10,000 measured rounds. The rolling-500 checkpoint survived about 4,012 further pieces at H500, 4,021 at H550 and just 937 at H700. Countdown-500 gave 2,198 at H500 and 2,077 at H700. Extrapolation kept the trained feature scale and extended the encoding table. The normal evaluator intentionally stays within CAP.

## Earlier fixed-length experiments

- [Greedy players](results/legacy-ensemble.csv) over 512 common games peaked at 23,140 for TD8 width 128 seed 4. Averaging 26 players gave 16,955. This motivated testing ensembles again with a homogeneous Zen pool.
- [Cedar and Wattle v2](results/cedar-wattle-v2-results.csv) at 30k updates reached 53.6% and 53.0% best win shares respectively against a frozen solo reference in both seats. [TD clock](results/wattle-td-clock-analysis.csv) and [scheduler audit](results/wattle-scheduler-audit.csv) show why the move schedule matters. These files use p for repeat probability, so zero is lockstep. Convert to switch probability by subtracting from one.
- [Realised excess](results/excess.csv) was seed-sensitive. Separating a TD mean for play from a realised excess curve gave a four-seed mean of 21,530. [Seed 1](legacy/split) scored 22,179 with TD and 22,212 playing by excess at zero. Its TD forecast from empty was 23,636, so bias remained. See [diagnostics](results/split.csv).
- [Gradual win-head control](results/gradual.csv) beat 18k in 50.65% of games versus 80.45% for initial greedy play. Direct immediate control gave 37.53%. No convincing advantage.
- [Rolling 70th-percentile training](results/p70.csv) should be graded by [held-out 70th percentile](results/percentiles.csv). The four goal players ranged from 21,500 to 25,500 versus 24,520 to 25,560 for the split-head TD controls. These are the 700th ordered scores in 1,000 games per player. One promising seed did not establish a repeatable advantage.
