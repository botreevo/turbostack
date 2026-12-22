# Setting up a machine with a graphics card

For fitting networks to a frozen set, the plan in [GPU.md](GPU.md). About 15 minutes, mostly downloads. Any NVIDIA card from the GTX 16 series on should do. None of this has been run on a card yet: only the CPU paths are tested.

## 1. The system

**Linux** (Ubuntu 24.04 or similar): install NVIDIA's current driver, for example with `sudo ubuntu-drivers install`, and restart. A rented machine normally has it already.

**Windows:** update the NVIDIA driver in Windows, then run this in PowerShell as administrator and restart:

```
wsl --install -d Ubuntu-24.04
```

Open Ubuntu from the Start menu and do everything below in there. Don't install a driver inside Ubuntu: it uses the one from Windows. Keep the files in the Ubuntu home folder, not under `/mnt/c`, which is slow.

**Both:** `nvidia-smi` should now show the card.

## 2. The code

```sh
sudo apt update && sudo apt install -y git gcc make python3-venv
git clone -b training https://github.com/botreevo/turbostack.git && cd turbostack/training
python3 -m venv ~/fit && source ~/fit/bin/activate
pip install torch numpy
python -c "import torch; print(torch.cuda.get_device_name(), torch.ones(1).cuda())"
```

The last line should name the card. After a restart, run `source ~/fit/bin/activate` again.

## 3. Measure the card, about five minutes

```sh
python fitted/card.py card.json
```

Send `card.json` back before starting anything long. It shows which batch size to use, whether `--compile` helps, and which network sizes fit in memory. If the 1660 is worth fewer than about 5 of our cores at every size, the plan isn't worth its trouble there.

## 4. Get the sets

Keep each set in its own folder. The fit takes a folder and uses every `.tsf` file in it.

**Search-valued decisions and the held-out ones: copy them.** They take hours to make, so they are kept in a private copy, compressed and in pieces under 100 MB. Andrew has the command to fetch it. Then, in its folder:

```sh
sha256sum -c SHA256SUMS && for f in *.tsf.xz; do xz -dk "$f"; done
```

Every line must say OK. If one doesn't, fetch that piece again.

**The averaged decisions: make them here,** about 50 core-minutes. This needs the generator's code and weights, which come with the private copy (`GEN` and `WEIGHTS` below). Four seeds, one for each core:

```sh
GEN=...; WEIGHTS=...; mkdir -p sets/average
make ARCH=native SPATIAL=1 WIDTH=16 CAP=340 DELTA=2 WITHGEN=$GEN BUILD=build-freeze freeze
for s in 1 2 3 4; do GENERATOR_NET=$WEIGHTS build-freeze/freeze-average $s 2500000 models/student-selfplay-14596.bin > sets/average/$s.tsf & done; wait
```

Seeds and any other settings may change: use the ones listed with the finished sets. **A set made here won't match a checksum made elsewhere,** because processors round differently and one changed move changes the rest of a race. Check that it loads and is as good instead:

```sh
python fitted/fit.py sets/average runs/check 16/24/16/64:1 --steps 200 --held sets/held
```

It should count 10,000,000 decisions and finish without an error.

## 5. Fit

```sh
python fitted/fit.py SET runs/first 16/24/16/64:1 40/56/32/160:1 --held HELD --steps 20000 --decisions 256
```

- `SET` and `HELD` are folders from step 4. A set is about 1 GB, and is held in main memory, not on the card.
- Each network is filters/row/column/hidden, then a seed, then optionally a learning rate. They all learn from the same batches.
- It saves every 5 minutes. **After an interruption, run the same command again.**
- `log.jsonl` has points lost per decision, on training batches and on held-out ones with an error across games. Lower is better. Trust the held-out column.
- `runs/first/40-56-32-160_1.bin` is the finished network. To race it, on any machine:

```sh
make ARCH=native SPATIAL=1 WIDTH=40 CAP=340 DELTA=2 CFLAGS="-DROWF=56 -DCOLF=32 -DHID=160" BUILD=build-40 build-40/race
build-40/race 0 3 runs/first/40-56-32-160_1.bin > races.csv
```

**If it runs out of memory,** halve `--decisions` or fit fewer networks at once. **On a rented machine,** copy `runs/` off regularly, and stop the machine when you finish: it charges while idle.
