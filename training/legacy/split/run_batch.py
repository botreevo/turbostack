import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

source = Path(os.environ.get('COMPUTE_INPUT','/input')).resolve()
root = Path(os.environ.get('COMPUTE_OUTPUT','/output')).resolve()
limit = int(sys.argv[1])
def run(seed):
    result = root / f'seed-{seed}'
    work = root / '.staging' / str(seed)
    for path in (work,result):
        path.mkdir(parents=True, exist_ok=True)
    binary = work / 'excess'
    shutil.copyfile(source/'bin/excess',binary)
    binary.chmod(0o700)
    with (result/'curve.csv').open('w') as curve, (result/'games.csv').open('w') as games:
        with subprocess.Popen([str(binary),'-1',str(seed),str(limit)],cwd=work,
              env=dict(os.environ,OMP_NUM_THREADS='1'),stdout=subprocess.PIPE,stderr=games,text=True) as proc:
            for line in proc.stdout:
                curve.write(line)
                curve.flush()
                print(f'seed-{seed} {line.strip()}',flush=True)
                for f in work.glob('*.ckpt'):
                    for artifact in (Path(str(f)+'.excess'), f):
                        artifact.replace(result/artifact.name)
            if proc.wait():
                raise RuntimeError((seed,proc.returncode))
    for f in work.glob('*.ckpt'):
        for artifact in (Path(str(f)+'.excess'),f):
            artifact.replace(result/artifact.name)
    (work/"forecast.csv").replace(result/"forecast.csv")
    binary.unlink()
with ThreadPoolExecutor(4) as pool:
    list(pool.map(run,range(1,5)))
