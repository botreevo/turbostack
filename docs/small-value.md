# What a 1,456-weight player learned from scratch

A small convolutional network learned to score about **21,500 points greedily** from empty boards and
ordinary game rewards. Several runs spent thousands of updates near 13,000 before improving abruptly.
In two of those jumps the player already took almost every tetris it could. What changed was how often
it built a board where the next I could clear four lines.

These experiments used a [C implementation of the game and value network](https://github.com/botreevo/turbostack-gen/tree/ee84532c6e5fca01c356a8a54c7dafb934861d2b)
with the WAC rules and a 130-line limit. For the history of the shipped models, see
[bootstrapping](bootstrapping.md), [the v10 dual run](results.md) and [fast training](fast-training.md).
The small model has a single output, the predicted points still to come before the next piece is drawn.

## How long to follow the actual game before bootstrapping?

The player always took the legal placement with the highest immediate score plus the estimated value of
the resulting board. It saw only the current piece. Training used the same player throughout each game.
There was no exploration noise, survival bonus, opening curriculum or policy network.

For each position, work backwards along the game, starting with zero continuation at the end.

    G(t) = points(t) + (1 − λ) V(board after move t) + λ G(t + 1)
    λ = 1 − 1/H

This averages the returns from different rollout lengths. The mean length H before truncation is a
training choice. It costs no extra moves at play time. With H = 8, for example, the weight on the
next board's prediction is 1/8 and the weight on the continuation along the game is 7/8.

| H | Seed 1 | Seed 2 | Seed 3 | Seed 4 | Mean | Finished | Mean absolute opening bias |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 21,322 | 0 | 20,600 | 21,728 | 15,913 | 40.9% | 503 |
| 4 | 21,330 | 21,921 | 21,821 | 21,381 | 21,614 | 63.5% | 1,450 |
| 8 | 21,881 | 21,082 | 21,042 | 21,657 | 21,416 | 60.0% | 259 |

[Final scores](runs/small-value/summary.csv) use 1,000 fresh games per player, seeds 101001–102000.
Opening bias is the empty-board prediction minus that player's mean score. Take the absolute value
within each training seed before averaging. The zero is real. H = 2 seed 2 made moves but cleared
no lines on either final evaluation. Its near-zero prediction was accurate.

![Greedy score by training seed and horizon](runs/small-value/td30k.png)

**H = 8 is a useful starting point.** It got past 18,000 sooner than H = 4 in every paired run.
Taking the first of five consecutive [checkpoints](runs/small-value/curves.csv) above that score,
H = 8 took 7,100, 10,100, 6,200 and 1,300 updates. H = 4 took 23,200, 15,100, 16,600 and 1,600.
That threshold is descriptive, chosen after seeing the curves. Four seeds give little confidence in
the 198-point final advantage for H = 4. Neither setting establishes a ceiling.

An earlier 20,000-update pilot with three seeds gave means of 18,487, 13,523 and 11,777 at H = 4,
16 and 64 respectively on seeds 60001–61000. The first three H = 4 runs above continue those same
checkpoints. Seed 4 is the independent addition. The late jump of H = 4 seed 1 would have been missed
by stopping at 20,000.

## What changed at the jump?

Replay [the earlier H = 4 checkpoints](runs/small-value/change.csv) on the same 300 games,
seeds 91001–91300. Compare updates 13,000 and 18,000. A hole is an empty cell below a block in
its column. A board is ready if a legal I placement would clear four lines. Both are measured
before drawing the next piece and averaged over placements.

| Seed | Score | Finish rate | Holes | Ready | Tetrises per game |
|---|---:|---:|---:|---:|---:|
| 1 | 12,628 → 12,867 | 27% → 23% | 9.59 → 18.91 | 20% → 21% | 7.69 → 7.95 |
| 2 | 14,379 → 21,549 | 36% → 63% | 10.66 → 1.53 | 21% → 35% | 8.83 → 15.45 |
| 3 | 13,544 → 19,811 | 26% → 66% | 10.79 → 1.53 | 21% → 29% | 8.33 → 13.34 |

Seeds 2 and 3 took over 99% of available tetrises before the jump. Afterwards they took 95% and
99%, respectively. The extra four-line clears alone add roughly 7,950 and 6,010 points per game
before accounting for other clears. The players also survived longer.

On every fifth board visited by the earlier player, ask both checkpoints to place the same piece.
The later networks changed 43% and 36% of choices for seeds 2 and 3, versus 12% for seed 1.
On those identical boards the new moves did **not** immediately reduce holes on average. The
difference in holes emerged over whole games. The comparison doesn't identify a single cause.

## Three distinct tests of a value network

1. **Can it play well greedily?** This needs the right ordering between nearby alternatives.
2. **Can it predict the score of that player?** Keep moves fixed and compare the raw prediction
   with the average over the seven possible next pieces, taking the greedy move for each.
3. **Does extra search pay for itself?** Let the lookahead change moves and compare score at
   comparable CPU time per move.

### Prediction accuracy

The one-draw average reduced measured root mean squared error on all 22 checkpoint evaluations
in a separate pilot. Each used 500 greedy games sampled every 20 moves. Those checkpoints share
training histories. To reduce noise from the actual draws, we also sampled one board per game in
300 games per player and played 32 independent continuations from each board. Subtracting the
estimated variance of the sample mean from both mean squared errors gave these approximate RMSEs.

| Frozen player | Direct prediction | One-draw average |
|---|---:|---:|
| Fixed 16-step training, seed 2 at 3,000 updates | 587 | 544 |
| Earlier small player trained with search | 3,349 | 3,332 |

The boards differ between players. Compare across each row. Averaging helped on aggregate,
with no guarantee for an individual board. Using that average as the *only* training target
also propagated rewards slowly. At 1,000 updates from scratch, exact one-step training scored
7,752, actual final returns 3,469, fixed 16-step returns 9,308 and TD(λ) with H = 16 scored 9,098.
The exact targets took about six times the CPU of the fixed 16-step run.

The same distinction showed up in [leaf refits on exported games](runs/small-value/leaf-fit.csv).
With v10's shortlist and one-piece lookahead on seeds 1–200, v10 scored 28,590 but underestimated
its final score after the first move by 9,840. A line-dependent correction brought the bias to
+1,489 and reduced play to 26,028. Refitting the leaf output to 24-step rollout labels scored
27,640 with bias −8,108. Better calibration alone did not recover v10's play.

### Search cost with frozen weights

These are earlier experiments with a different small checkpoint, smooth-v1 seed 2 at update
10,000. They do not measure search on the 30,000-update players above. The first value pass
shortlists up to three placements. Extend close decisions further, averaging over all seven
pieces at each draw. A small policy ranks replies at the last draw. CPU times are local
measurements including move generation.

| Search | CPU µs/move | Mean score |
|---|---:|---:|
| Greedy | 12 | 21,838 |
| One draw, top three replies | 90 | 25,937 |
| Selective two draws | 401 | 27,284 |
| Selective three | 1,392 | 27,838 |
| Selective four | 3,983 | 27,979 |
| Selective five | 9,413 | 28,050 |
| Three, wider intermediate choices | 3,696 | 28,096 |

See [depth and margin sweep](runs/small-value/search-scaling.csv) and
[intermediate width](runs/small-value/wider-search.csv). The selective rows above use a
175-point threshold to extend to two draws. Each row uses 1,000 games. On a separate
[fresh comparison](runs/small-value/direct-policy.csv), a 4,896-weight placement policy
reduced one-draw reply evaluation from 231 to 95 µs/move. The score difference was −0.82
with a paired 95% interval of [−178, 176].

[Widening the value network](runs/small-value/capacity-study.csv) from 1,456 to 18,112
weights gained 307 points at fixed two-draw search for 2.2 times the CPU. Adjusting search
to roughly match budgets at 0.43 and 0.94 ms/move left gains of 54 and 60 points, both
inconclusive. Each width trained once for six rounds from equivalent initial predictions.

### Training with search

A [short comparison](runs/small-value/pairwise-study.csv) taught the value network actual
remaining scores plus a weighted loss on the search value gap between the best two placements
at the same depth. Weights 0, 1, 10 and 100 gave two-draw scores of 27,132, 27,543, 27,953
and 27,994 after six rounds. This weight is unrelated to λ in the greedy experiment.

[Longer self-play](runs/small-value/teachers.csv) started both players from the weight-100
checkpoint. Each round generated 128 games and updated the value and policy networks together.

| Checkpoint | Greedy | Greedy finish | Two-draw evaluation |
|---|---:|---:|---:|
| Start | 22,329 | 65.7% | 27,994 |
| Two-draw teacher, round 120 | 19,112 | 36.3% | 27,508 |
| Selective three-draw teacher, round 60 | 18,954 | 38.8% | 27,265 |

These are partial runs. At equal round 60 the two-draw teacher scored 27,534 with two-draw
evaluation. The three-draw teacher spent about 2.7 times as much CPU per training game.
The two-draw teacher's greedy score among finishers actually rose from 24,436 to 24,843,
but far fewer games finished. This is why the later experiment isolated greedy play.

## Repeating the greedy experiment

Use the linked C implementation's `CNN_RBF` network and `fit(Absolute)` with its default
width 16. Use the standard random initialization for each seed, zero output weights and a
frozen exponential moving average (EMA) for both moves and targets within an update.

- Play whole games from empty boards until at least 1,024 pre-draw positions are available.
  Sample 1,024 without replacement. Use only this update's games.
- Compute the return above backwards through each full game before sampling. Use zero
  continuation after termination. Fit remaining points in thousands by squared error.
- Take three passes of eight 128-position Adam batches at learning rate 0.0015. Move the EMA
  10% towards the online weights once per update. Evaluate the EMA player.
- For zero-based update `r`, training seed `s` and game index `g` within the update, seed the
  piece stream with `10000000*s + 1000*r + g + 40000000*floor(r/10000)`. Use a separate
  persistent mulberry32 shuffle stream seeded with `4567+s`.
- Monitor on seeds 50001–50100. The curves file records the sample count, including larger
  endpoint evaluations. In the summary, `original` uses 60001–61000, `fresh` uses
  101001–102000 and `bias` uses the fresh mean. Floating-point differences can change play.
