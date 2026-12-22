"""Measure a graphics card for fitting and self-play: about five minutes. Run it before anything else on a new card.
usage: card.py [OUT.json] [--device cuda] [--seconds 4]
Boards are random, which doesn't change the work. Prints a table to compare with the modelled numbers in GPU.md."""
import argparse, json, platform, time
import torch
from fit import Net, Adam, loss
CORES = {'16/24/16/64': (42000, 418000), '40/56/32/160': (7800, None), '80/112/64/320': (2900, None)}  # boards a second for one of our cores: learning, and valuing landings

def boards(count, device):
    """Random boards of random height, as rows and pieces left."""
    y = torch.arange(20, device=device); tall = torch.randint(2, 15, (count, 1), device=device)
    return torch.randint(0, 1023, (count, 20), device=device) * (y >= 20 - tall), torch.randint(1, 340, (count,), device=device)

def timed(f, device, seconds):
    """Seconds a call, after warming up."""
    wait = torch.cuda.synchronize if device != 'cpu' else lambda: None
    for _ in range(3): f()
    wait(); n, t = 0, time.perf_counter()
    while time.perf_counter() - t < seconds or n < 3:
        for _ in range(3): f()
        wait(); n += 3
    return (time.perf_counter() - t) / n

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('out', nargs='?', default='card.json'); p.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); p.add_argument('--seconds', type=float, default=4)
    p.add_argument('--decisions', default='64,256,1024'); p.add_argument('--skip-compile', action='store_true'); a = p.parse_args(); d = a.device; rows = []
    card = torch.cuda.get_device_name() if d != 'cpu' else platform.processor() or 'cpu'; print(f'{card}, PyTorch {torch.__version__}, {platform.system()}')
    x = torch.zeros(1, device=d)
    def launch():
        for _ in range(1000): x.add_(1)
    each = timed(launch, d, a.seconds) * 1e3; print(f'{each:.1f} us to launch one tiny operation (the model assumed 4 to 10)')
    print('\n| network | what | boards at once | PyTorch | boards a second | in our cores | memory, GB |\n|---|---|---:|---|---:|---:|---:|')
    def attempt(shape, what, count, how, make):
        try:
            if d != 'cpu': torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
            t = timed(make(), d, a.seconds); used = torch.cuda.max_memory_allocated() / 1e9 if d != 'cpu' else 0; core = CORES[shape][what == 'value']
            r = dict(network=shape, what=what, boards=count, how=how, boards_a_second=round(count / t), cores=round(count / t / core, 1) if core else None, gigabytes=round(used, 2))
        except torch.OutOfMemoryError: r = dict(network=shape, what=what, boards=count, how=how, boards_a_second=None, cores=None, gigabytes='too much')
        rows.append(r); print('| ' + ' | '.join(f'{v:,}' if isinstance(v, int) else '' if v is None else str(v) for v in r.values()) + ' |', flush=True)
    for shape in CORES:
        for how in ['plain'] + ['compiled'] * (not a.skip_compile):
            net = Net(*map(int, shape.split('/'))); net.start(1); net.to(d); f = torch.compile(net) if how == 'compiled' else net; opt = Adam(net)
            for n in map(int, a.decisions.split(',')):
                def learn():
                    b, left = boards(23 * n, d); which = torch.arange(n, device=d).repeat_interleave(23); y = torch.rand(23 * n, device=d); batch = (b, left, y * 0, y, y > .05, which)
                    def go(): l, _ = loss(f, batch, n); net.zero_grad(); l.backward(); opt.step(1e-5)
                    return go
                attempt(shape, 'learn', 23 * n, how, learn)
            for n in (1500, 40000):  # a round of self-play on 64 boards, sent and fetched; and a share of the targets
                def value():
                    b, left = (z.cpu() for z in boards(n, d))
                    def go():
                        with torch.no_grad(): f(b.to(d), left.to(d)).cpu()
                    return go
                attempt(shape, 'value', n, how, value)
    json.dump(dict(card=card, torch=torch.__version__, system=platform.system(), launch_us=each, rows=rows), open(a.out, 'w'), indent=1)
