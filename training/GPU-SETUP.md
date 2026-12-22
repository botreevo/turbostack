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

Download the sets from our storage: Andrew has the command. There are two to learn from, `search` (5 million decisions valued by search) and `average` (10 million valued by the average of two networks), and held-out games to score each, `held-search` and `held-average`. Then check them against the [checksums in this repo](results/frozen/sets/SHA256SUMS), which come with them too. [What is in each set](results/frozen/sets/README.md). Every line must say OK, and a file that doesn't should be fetched again:

```sh
cd sets && sha256sum -c SHA256SUMS; cd ..
```

The fit takes a folder and uses every `.tsf` file in it. To make a set again instead, see [`fitted/freeze.c`](fitted/freeze.c). **A set made on another machine won't match these checksums,** because processors round differently and one changed move changes the rest of a race.

## 5. Fit

```sh
python fitted/fit.py sets/search runs/search 16/24/16/64:1 40/56/32/160:1 --held sets/held-search --steps 20000 --decisions 256
```

- This is one pass over the search set. For the other, use `sets/average`, `sets/held-average` and `runs/average`. A set is about 1 GB, and is held in main memory, not on the card.
- Each network is filters/row/column/hidden, then a seed, then optionally a learning rate. They all learn from the same batches.
- It saves every 5 minutes. **After an interruption, run the same command again.**
- `log.jsonl` has points lost per decision, on training batches and on held-out ones with an error across games. Lower is better. Trust the held-out column. For `held-search` it stays above the training one even for a perfect fit, because those decisions were searched deeper.
- The first tenth of the steps takes the emptiest boards first, which seemed to help in our CPU fits. To check it at this batch size, run the same command with `--easy 0` and another output folder.
- `runs/search/40-56-32-160_1.bin` is the finished network. To race it, on any machine:

```sh
make ARCH=native SPATIAL=1 WIDTH=40 CAP=340 DELTA=2 CFLAGS="-DROWF=56 -DCOLF=32 -DHID=160" BUILD=build-40 build-40/race
build-40/race 0 3 runs/search/40-56-32-160_1.bin > races.csv
```

**If it runs out of memory,** halve `--decisions` or fit fewer networks at once. **On a rented machine,** copy `runs/` off regularly, and stop the machine when you finish: it charges while idle.
