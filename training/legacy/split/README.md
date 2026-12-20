# Separate TD mean and realised excess, four fresh seeds

Run bash check.sh for the WAC reachability fixture, independent BFS and curve tests.
Run bash build.sh and COMPUTE_INPUT=$PWD COMPUTE_OUTPUT=$PWD/../../runs-split python3 -u run_batch.py 30000 on four CPUs.
No external weights, games or fitted statistics. Width 16, greedy ordinary play.
The placement masks follow WAC Board.recordedPlacements with all extra landings enabled.

The shared width-16 network has 42 outputs in thousands of points. Net.out
learns mean remaining score by TD(lambda), lambda 7/8. Its EMA alone guides
greedy play. The other 41 outputs train on max(0, R/1000 - k) for k=0..40
and realised future points R, with no bootstrapping. Both losses use squared
error. Weight the average excess loss by 0.15. Both update shared features.
EMA update weight is 0.1. For distribution inference, predict() projects
adjacent differences onto decreasing probabilities in [0,1], preserving
the distribution's own E0 clipped to [0,40]. No TD value enters projection.
The final curve.csv column 8 (one-based) is TD mean in points. The first
forecast.csv row gives the distribution mean in thousands. Compare both
against mean final score across the 1,000 games.

The .excess sidecar contains float32 [17,41] arrays EMA, online, Adam first
and second moments. Row 16 is bias. Keep both checkpoint files together.
curve.csv has mode, seed, update, n, mean score, mean lines, finish fraction,
EMA empty-board forecast, training CPU seconds. Final games.csv contains
mode, seed, update, piece seed, score, lines. Common evaluation sequences
across seeds. Periodic 8000001..8000100, final 8100001..8101000.
forecast.csv contains threshold and predicted excess in thousands at the
empty board for the final checkpoint. Compare adjacent differences against
mean clip(score/1000 - threshold,0,1) over games.csv.
