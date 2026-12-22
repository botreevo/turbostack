# Would a small GPU help?

**Recommendation: spend nothing yet, and try the old GTX 1660 first.** The best use for a GPU is Andrew's idea: freeze a big set of boards labelled by the best network and search, and fit many networks to it. That suits a GPU far better than our self-play trainer does. By this model even the 1660 would do the fitting work of 7 to 33 of our cores, and an RTX 3090 that of 46 to 230. Self-play on CPUs then takes the best one or two networks further. Rent a card, for $20–50, only when a fit on the 1660 is worth doing ten times larger. Don't buy one.

The CPU numbers here are measured. The GPU numbers are a model built on assumed efficiencies. Nobody has run this on a GPU yet. Scores are percentages of the maximum possible, 40,800 at 340 pieces, and differences are in points of that. Written 22 December 2026.

## Leading option: a frozen set, and many networks fitted to it

**Why it suits a GPU.** Self-play spends 75% of its time valuing landings that differ by one piece, where caching makes a CPU five times faster. Fitting is all learning on unrelated boards, where the CPU has no such trick. It needs no moves generated, no turn-by-turn play and no port of the trainer, and batches can be as large as learning allows.

**Speed.** One core learns 42,000 boards a second for today's network, 7,800 at 5 times the arithmetic and 2,900 at 19 times. Those are measured with other jobs running. The first is our C trainer and the other two are PyTorch, which beats our C by about 2 times on the bigger networks. (An earlier version of this page used the C for all three, which made the cards look about twice as good there.) The cards are modelled at a batch of 16,384 boards, with the same assumptions as below:

| network | GTX 1660, boards a second | in our cores | RTX 3090, boards a second | in our cores |
|---|---:|---:|---:|---:|
| today's | 0.3–0.9 million | 7–20 | 1.9–5.4 million | 46–130 |
| 5 times | 0.10–0.26 million | 13–33 | 0.7–1.8 million | 91–230 |
| 19 times | 0.04–0.09 million | 14–31 | 0.3–0.6 million | 100–220 |

- **Small batches are slower.** At 1,472 boards, a step of the size used in our CPU fits, a 3090 manages 1.0–2.6 million a second on today's network. Networks of one shape can be stacked and trained as one, for different seeds, rates or losses, which wins most of that back. Different shapes still launch their own operations, but they share the set in the card's memory.
- **The shape screen,** 18 shapes and two seeds, took 6 core-hours at about 20 million boards a fit. With ten times the boards, at today's cost a board, it is about 20–60 minutes on a 3090 or 2.5–7 hours on the 1660. Shapes with a second convolution cost several times more.

**The set.** One decision has about 23 landings. Each landing needs its board (25 bytes), pieces left, points scored and a label: about 31 bytes, or 0.7 KB a decision.

| | decisions | landings | size | core-hours to label |
|---|---:|---:|---:|---:|
| average of the student and the 27K network | 10 million | 230 million | 7 GB | about 0.3 |
| one-piece search on every landing | 10 million | 230 million | 7 GB | about 3 |
| two-piece search on the best 4 landings | 10 million | 40 million | 1.2 GB | about 11 |

The hours are estimates from move times (2–4 µs a value, about 45 µs a pruned one-piece search, about 1 ms a two-piece one), not timed runs, and leave out playing the games. Labels are cheap, so the set can be large. A set that doesn't fit the 1660's 6 GB can be sent over in parts.

**Whose boards.** Half from the teacher's play and half from the teacher with 5% random moves. Earlier fits also drew boards from the network as it learned, but the pilot below found that adds nothing clear, so the set is made once.

### The known obstacles

- **Fitted copies land about 1.5–2.2 points of max below their teacher.** They were still improving when they stopped: raw points lost per decision fell from 10.1 to 7.5 over the second half of 20,000 steps in one fit, and four to five times the training took one shape from 62.8% to 65.1% of max. More training is exactly what a GPU gives. Self-play then took one copy from 64.4% to about 67.4%, so it is needed either way.
- **Networks of our size take in about 5% of what search finds.** Widening the dense layer or the whole network didn't clearly help, but the network widened throughout got only a fifth of the passes. So a much larger network, trained fully, is untested, not ruled out. This is the main reason to try a GPU and also the main risk.
- **The cheapest test of that** is a network of 5 times the arithmetic on ten times the search labels used before (5 million decisions). One pass is about 4 hours on one core with every landing used, or 7–20 minutes on the 1660. If it takes in no more than 15% of the search's gain on held-out games, stop there.
- **A frozen set may cost about 0.7 points of max at the start,** if the pilot's result below carries over to longer fits. An easier start seems to win back about half.

### Pilot on our CPUs

Turbo7 fitted today's network to the average of the student and the 27K network, 20,000 steps of 64 decisions, two seeds, 2,048 races for each fit. [Full table](RESULTS.md#fitting-to-frozen-sets-of-decisions-pilot).

- **A set can be used about eight times:** 160,000 decisions eight times scored 0.31 ± 0.21 points of max more than 1.28 million once. Using 40,000 thirty-two times lost 0.41 ± 0.21. So 5–10 million decisions are plenty for 20,000 steps of 256, which take 5 million.
- **The network's own boards aren't needed:** +0.10 ± 0.20 points of max on fresh boards, and +0.02 ± 0.21 as a second round.
- **One pass over a frozen set trails the same fit on fresh boards by 0.66 ± 0.21 points of max.** The likely cause is the start. Fresh boards begin nearly empty and fill up, while a shuffled set gives full boards from the first step, and at step 2,000 it was losing 51 raw points a decision against 12.
- **Starting with the emptiest boards helps a little:** +0.32 ± 0.21 points of max with the first 2,000 of the 20,000 steps sorted that way, about half the gap. That isn't proven, but it's free, so `fit.py` does it for the first tenth of a run (`--easy`, 0 for off). Raising the learning rate over 3,000 steps, not 500, lost 0.64 ± 0.22. Both were tested at 64 decisions a step only, so the first GPU run should include a pair with and without it at 256.

### The code to run on the 1660

[GPU-SETUP.md](GPU-SETUP.md) goes from a bare machine to a running fit.

- [`fitted/card.py`](fitted/card.py) measures a card in about five minutes, to replace the modelled numbers here.
- [`fitted/fit.py`](fitted/fit.py) fits one or several row-and-column networks of any size to the same stored set, scores them on held-out decisions, resumes after an interruption, and saves files that our race player reads. From the same start and decisions as the C fit, 20 steps end with the same weights to rounding: an rms difference of 1e-9, where the steps moved them by 5e-4. A run killed partway and resumed ends with exactly the weights of one left alone.
- The set stays compact, about 95 bytes a decision, and [`frozen_read.c`](fitted/frozen_read.c) rebuilds the landings as they are needed: 10.7 million a second from one thread, more than a card should need for one network.

All of it is tested on a CPU only.

**Is it better than the original plan?** Yes, as a use for a GPU. Porting self-play would give 6 to 15 cores' worth on today's network, and this gives 46 to 130. The limit is that a fit copies its labels. Only search labels can take a network past its teacher, and that hasn't worked at our size.

## Where an update goes

One update of the row-and-column trainer plays 1,000 decisions, values every landing of all seven next pieces for each, and takes 30 optimiser steps of 100 boards. On one 2.1 GHz AVX-512 core with the other three busy ([profile.c](tests/profile.c), `EXPECT=1 DELTA=2 FAST=1`, 40 updates from the student's saved state):

| part | ms | share |
|---|---:|---:|
| target network, 186,000 evaluations | 330 | 75% |
| learner, forward and backward | 70 | 16% |
| move generation | 16 | 4% |
| optimiser and rebuilding tables | 6 | 1.5% |
| everything else | 16 | 4% |
| **whole update** | **446** | |

- That is about 418,000 evaluations a second for each core.
- An evaluation is 193,000 multiply-adds if nothing is cached. Caching parts of the sums between similar boards makes the whole update five times faster: it takes 2,208 ms without. This model assumes a GPU gets none of that saving.
- **The target network is fixed during an update,** so the 160,000 or so evaluations behind the targets can be one batch. Only the moves actually played have to go in turn: 16 rounds of about 1,500 evaluations.

The same boards with wider networks, which keep the caching but not the hand-written AVX-512 (`FAST=0`):

| weights | multiply-adds an evaluation | ms an update |
|---:|---:|---:|
| 51,898 (today's) | 193,000 | 446 |
| 287,170 | 961,000 | 2,456 |
| 1,141,378 | 3,665,000 | 9,352 |

## What a 3090 might do

[`fitted/gpu.py`](fitted/gpu.py) holds the model. Its assumptions, good case to bad:

- 7–20% of the card's 35.6 TFLOPS on the large batch with today's network, rising to 18–40% with the largest, and a third to a half of that on small batches. NVIDIA's [own profiling guide](https://docs.nvidia.com/deeplearning/transformer-engine/examples/gemm_profiling/gemm_profiling.html) shows throughput falling sharply when a matrix dimension is small, but on a newer card. I found no published figure for a network this size on a 3090.
- 4–10 µs to launch each operation. Forum measurements put an empty one at [about 3–7 µs](https://forums.developer.nvidia.com/t/kernel-launch-latency/62455), seen in search results, not read in full.
- Four CPU cores generate the moves. That's 4–6 ms an update, so move generation has no need to run on the GPU.

| network | targets | choosing moves | optimiser steps | moves on 4 cores | ms an update | worth, in our cores |
|---|---:|---:|---:|---:|---:|---:|
| today's | 10–27 | 4–16 | 12–34 | 4 | 30–80 | 6–15 |
| 5 times the arithmetic | 30–75 | 10–28 | 16–43 | 5 | 61–152 | 16–40 |
| 19 times | 85–188 | 20–63 | 24–70 | 6 | 136–327 | 29–69 |

For today's network the 30 small optimiser steps are the largest part: a GPU spends most of each one starting work, not doing it. Sixteen times the boards and minibatch would raise its worth to 8–22 cores if learning held up. [It didn't](#more-boards-at-once-learn-less).

## What $20–50 would buy

Prices are from tracking and aggregator sites in late 2026, not checked with sellers: a 3090 at [$0.13](https://gpuledger.dev/gpus/rtx-3090/)–0.50 an hour, a 4090 at [$0.35–0.90](https://inferencehub.org/gpus/rtx-4090), and a 192-core c7a.48xlarge at about $3.20 an hour on the spot market. On that machine [each virtual core is a whole physical core](https://docs.aws.amazon.com/ec2/latest/instancetypes/co.html), AMD's Zen 4 at up to 3.7 GHz with AVX-512. Zen 4 does about half the multiply-adds a cycle of a big Intel core, so I guess each is worth 0.9 to 1.5 of ours. That's a guess, not a timing.

Network evaluations for each dollar, in billions, from the worst speed and price to the best:

| network | RTX 3090 | RTX 4090 | c7a.48xlarge |
|---|---:|---:|---:|
| today's | 17–171 | 14–87 | 81–135 |
| 5 times the arithmetic | 9–85 | 9–53 | 15–25 |
| 19 times | 4–38 | 5–28 | 4–6 |

- **For today's network, rented CPU cores are as good a buy as a GPU,** with nothing to write.
- **At 5 times it's unclear.** The ranges overlap, and hand-written AVX-512 for the wider network might speed the CPU up by about 1.6 times, as it does for today's.
- **At 19 times the GPU probably wins,** by 1 to 6 times in the middle of the ranges.

Updates of one network in a day. Today's network needed about 16,000 to reach about 66% of max from random weights. A bigger one may need more.

| network | one of our cores | four of our cores, if threads give 3.3 times | RTX 3090 | RTX 4090 |
|---|---:|---:|---:|---:|
| today's | 194,000 | 640,000 | 1.1–2.9 million | 1.6–3.9 million |
| 5 times | 35,000 | 116,000 | 570,000–1.4 million | 1.0–2.4 million |
| 19 times | 9,200 | 30,000 | 260,000–640,000 | 540,000–1.3 million |

So we don't need a GPU to find out whether bigger networks play better. The network 5 times bigger gets its 16,000 updates in 11 hours on one core we already have, and the one 19 times bigger in about 13 hours on four. A GPU would buy long runs and many tries at the largest size. That matters only after size is known to help.

**The trainer can now use four cores on one network** (`CFLAGS="-DTHREADS=4 -fopenmp"`). Early updates of the network with 5 times the arithmetic take 316 ms, against 726 on one core: 2.3 times faster, not the 3.3 assumed above. Later updates spend more of their time on targets, so they may gain more. The hand-written AVX-512 also works at any size now, so the times above for the bigger networks are too long.

## Buying, and the old GTX 1660

- **Buying:** a used 3090 is [about $1,600](https://www.pcprice.watch/search/RTX3090) and a 16-core Ryzen 9 9950X [about $490](https://pangoly.com/en/price-history/amd-ryzen-9-9950x), each needing a computer around it. The card does the work of 6–15 of our cores on today's network, so the processor wins easily.
- **The GTX 1660,** for self-play training, has [5.0 TFLOPS, or about 5.4 as the Ti](https://technical.city/en/video/GeForce-GTX-1660-Ti-vs-GeForce-GTX-1660), a seventh of a 3090. The Super has the same arithmetic as the plain card and faster memory. The model makes it worth 1–4 of our cores on today's network, 3–7 at 5 times and 4–11 at 19 times. That's for self-play training, where it adds about one more of our machines, for big networks only.
- **It is more useful for fitting a frozen set,** as above, and for writing and testing GPU code for free. It measures the launch overhead, which depends more on the computer and software than on the card, and shows whether results match the C trainer. Current PyTorch [still supports its generation](https://dev-discuss.pytorch.org/t/notice-cuda-12-6-wheels-will-no-longer-be-published-from-pytorch-2-15-drops-maxwell-pascal-volta/3432).

## More boards at once learn less

Today's network from random weights, 4.8 million decisions each, with boards, decisions an update and minibatch all scaled together. The learning rate drops to zero over the last sixth. Scores are greedy, on the same 2,048 races (blocks 0–7).

| boards | updates | learning rate | % of max | against 64 boards |
|---:|---:|---:|---:|---:|
| 64 | 4,800 | 0.0005 | 64.05 ± 0.25 | |
| 256 | 1,200 | 0.001 | 58.73 ± 0.26 | −5.32 ± 0.33 |
| 1,024 | 300 | 0.001 | 50.10 ± 0.30 | −13.94 ± 0.36 |
| 1,024 | 300 | 0.002 | 45.72 ± 0.33 | −18.33 ± 0.39 |

- **Going by points while training, before the rate drops,** 256 boards need about 2.5 times the decisions to reach the same level, and 1,024 boards about 3.5 times.
- **For today's network that cancels the gain on a GPU.** The model gives 1,024 boards at most about 1.5 times the speed of 64, so self-play should stay at 64 boards.
- **What this doesn't settle:** it's one seed and a short run from random weights, the hardest stage for big batches. I tried one learning rate at 256 boards and two at 1,024. Late training may lose less. I also didn't try more boards with the small minibatch kept, which would help a GPU with the targets but not with the optimiser steps.
- It says nothing against fitting a frozen set, where the positions don't depend on the network being trained.

The races and training logs are in [`results/boards/`](results/boards/).

## Rental plan for self-play training

This is for porting the trainer, now the second choice. For fitting, the gate is simpler: a fit on the 1660 has beaten the CPU fits and needs a run ten times larger.

**Before asking Andrew to spend anything, all four must be true:**

1. A network at least 5 times bigger plays clearly better than today's after equal updates: at least 0.5 points of max, on two seeds. **Met:** the network 5 times bigger is [1.41 points of max ahead](RESULTS.md#five-times-the-arithmetic-from-random-weights) after 16,000 updates, on two seeds, and 0.85 ahead of today's network after 27,800 updates for about 3.4 times the core-hours. After 26,800 updates, with averaged weights and the well on the same side, both seeds are 1.0 ahead of today's best. Whether today's network would catch up with as many core-hours is untested.
2. Learning per decision holds with at least 4 times as many boards at once. **Failed in a short test**, [below](#more-boards-at-once-learn-less).
3. The GPU code gives the C trainer's results on a CPU: the same values to rounding, and the same learning curve within seed noise over 1,000 updates.
4. It has run on the GTX 1660 without errors, saving its state and resuming.

**Then, in paid hours, on a machine with at least 8 CPU cores beside the card:**

| hour | what runs | what decides the next step | cost so far |
|---|---|---|---:|
| 1 | updates a second at 1, 5 and 19 times, with 1, 4 and 16 times the boards; time split between targets, play and optimiser steps | stop if the chosen network runs slower than 30 of our cores would | under $1 |
| 2–5 | the chosen network from random weights, one seed, scored on our own CPUs as it goes | stop if it is behind the CPU run's curve at equal decisions | under $5 |
| 6–40 | the same network, two seeds, for ten times the updates we could do here | it is worth more only if it beats today's best from-scratch network | $10–40 |

Copy checkpoints off every 10 minutes, since cheap hosts can disappear.

**The least new code:** a batched forward pass and its gradient, the 30 optimiser steps, and a Python loop around the C move generator, which already fills batches for [`fitted/`](fitted/). I'd write it in PyTorch, which runs the same on a CPU, a 1660 and a rented card. Everything except speed can be tested before paying.
