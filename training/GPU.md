# Would a small GPU help?

**Recommendation: don't buy a GPU for the networks we train now.** By this model an RTX 3090 does the work of 6 to 15 of our CPU cores on today's network, and costs about as much to rent as 4 to 10 of them. It starts to pay from about five times the arithmetic, so the question becomes whether bigger networks score more, which can be settled on CPUs first.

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

## The same money in CPU cores

Prices are from tracking sites in November and December 2026, not checked with sellers.

| | price | what it does on today's network |
|---|---|---|
| Used RTX 3090 | [about $1,600](https://www.pcprice.watch/search/RTX3090) | 6–15 of our cores, modelled |
| 16-core Ryzen 9 9950X | [about $490](https://pangoly.com/en/price-history/amd-ryzen-9-9950x) | 16 cores with a higher clock than ours, not timed |
| Renting a 3090 | [$0.13–0.22 an hour](https://gpuledger.dev/gpus/rtx-3090/) | 6–15 cores, modelled |
| Renting CPU | [about $0.02–0.05 an hour for each virtual core](https://gpucloudadvisors.com/cpu-rental-price-index/) | 4–10 virtual cores for the price of the 3090 |

Either purchase still needs a computer around it. CPU cores also run separate experiments side by side with today's code, which is most of what we do.
