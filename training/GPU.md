# Would a small GPU help?

**Recommendation: spend nothing yet.** Our own CPUs can already train a network 5 times bigger in a day and one 19 times bigger in about half a day, once the trainer can use four cores on one network. If a bigger network turns out to play clearly better, then spend $20–50 on a rented RTX 3090 or 4090, starting with $5 to measure its real speed. Don't buy a card.

The CPU numbers here are measured. The GPU numbers are a model built on assumed efficiencies. Nobody has run this on a GPU yet. Written 22 December 2026.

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

For today's network the 30 small optimiser steps are the largest part: a GPU spends most of each one starting work, not doing it. Sixteen times the boards and minibatch would raise its worth to 8–22 cores, if learning holds up.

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

Updates of one network in a day. Today's network needed about 16,000 to reach 26,800–27,000 from random weights. A bigger one may need more.

| network | one of our cores | four of our cores, if threads give 3.3 times | RTX 3090 | RTX 4090 |
|---|---:|---:|---:|---:|
| today's | 194,000 | 640,000 | 1.1–2.9 million | 1.6–3.9 million |
| 5 times | 35,000 | 116,000 | 570,000–1.4 million | 1.0–2.4 million |
| 19 times | 9,200 | 30,000 | 260,000–640,000 | 540,000–1.3 million |

So we don't need a GPU to find out whether bigger networks play better. The network 5 times bigger gets its 16,000 updates in 11 hours on one core we already have, and the one 19 times bigger in about 13 hours on four. A GPU would buy long runs and many tries at the largest size. That matters only after size is known to help.

**To use four cores on one network,** the C trainer has to split the target evaluations (70–75% of the time) and each minibatch between threads, with a cache for each. It's a small change that can be checked against the single-threaded trainer.

## Buying, and the old GTX 1660

- **Buying:** a used 3090 is [about $1,600](https://www.pcprice.watch/search/RTX3090) and a 16-core Ryzen 9 9950X [about $490](https://pangoly.com/en/price-history/amd-ryzen-9-9950x), each needing a computer around it. The card does the work of 6–15 of our cores on today's network, so the processor wins easily.
- **The GTX 1660** has [5.0 TFLOPS, or about 5.4 as the Ti](https://technical.city/en/video/GeForce-GTX-1660-Ti-vs-GeForce-GTX-1660), a seventh of a 3090. The Super has the same arithmetic as the plain card and faster memory. The model makes it worth 1–4 of our cores on today's network, 3–7 at 5 times and 4–11 at 19 times. That's about one more of our machines, for training big networks only.
- **It is useful for writing and testing GPU code for free.** It measures the launch overhead, which depends more on the computer and software than on the card, and shows whether results match the C trainer. Current PyTorch [still supports its generation](https://dev-discuss.pytorch.org/t/notice-cuda-12-6-wheels-will-no-longer-be-published-from-pytorch-2-15-drops-maxwell-pascal-volta/3432).

## Rental plan

**Before asking Andrew to spend anything, all four must be true:**

1. A network at least 5 times bigger plays clearly better than today's after equal updates: at least 200 points a race, on two seeds.
2. Learning per decision holds with at least 4 times as many boards at once.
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
