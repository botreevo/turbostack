"""What an RTX 3090 might do to a trainer update, from the profile of one CPU core (tests/profile.c) and assumed
GPU efficiencies. Every (good, bad) pair is an assumption, to be replaced by the one-hour test; see GPU.md."""
# card: (peak operations a second, dollars an hour low and high). The 4090's peak is from memory; no source page gave it.
CARDS={"RTX 3090":(35.6e12,.13,.50),"RTX 4090":(82.6e12,.35,.90),"GTX 1660":(5.0e12,0,0)}
CPU=(192,3.2,(1.5,.9))       # c7a.48xlarge: cores, dollars an hour, and each core's speed against ours (a guess)
LAUNCH=(4e-6,10e-6)          # seconds a kernel: hand-written CUDA or a replayed graph, against eager PyTorch
FORWARD,STEP=15,80           # kernels in a forward pass, and in forward, backward, clipping and optimiser
COPY=(10e-6,30e-6)           # one small transfer, on top of its bytes
PCIE=(20e9,10e9)             # bytes a second
ROUNDS=16                    # times 64 boards each choose a move, one after another, in an update of 1,000
EVALS,PLAYED=186_000,23_000  # evaluations an update, and those of them needed to choose moves
BOARD=64                     # bytes to send a landing
# name, CPU ms an update, CPU ms generating moves, multiply-adds an evaluation, share of peak (big batch), (small batch)
NETS=[("today's",446,17,193e3,(.20,.07),(.08,.02)),("5 times",2456,21,961e3,(.30,.12),(.15,.05)),("19 times",9352,26,3.665e6,(.40,.18),(.25,.08))]
def update(net,i,peak=35.6e12,cores=4,steps=30,rounds=ROUNDS,batch=100):
    _,_,moves,madds,big,small=net; fl=2*madds
    target=(EVALS-PLAYED)*fl/(peak*big[i])+EVALS*BOARD/PCIE[i]+FORWARD*LAUNCH[i]
    play=PLAYED*fl/(peak*small[i])+rounds*(FORWARD*LAUNCH[i]+2*COPY[i])
    learn=steps*(STEP*LAUNCH[i]+3*batch*fl/(peak*small[i]*.5))
    return [1e3*x for x in (target,play,learn)]+[moves/cores]
if __name__=="__main__":
    print("card, net, case: targets + play + optimiser steps + moves on 4 cores = ms an update; worth how many of our cores")
    for card,(peak,low,high) in CARDS.items():
        for net in NETS:
            for i,case in enumerate(("good","bad")):
                p=update(net,i,peak); t=sum(p); print(f"{card} {net[0]:9}{case:5}"+" + ".join(f"{x:.1f}" for x in p)+f" = {t:.0f} ms; {net[1]/t:.0f} cores; {86.4e6/t:,.0f} updates a day")
            if low: print(f"  billion evaluations a dollar: {EVALS/sum(update(net,1,peak))*3.6e-3/high:.0f} to {EVALS/sum(update(net,0,peak))*3.6e-3/low:.0f}")
            p=[sum(update(net,i,peak,steps=30/16,rounds=1,batch=1600)) for i in (0,1)]; print(f"  16 times the boards and minibatch: {p[0]:.0f}-{p[1]:.0f} ms a thousand decisions; {net[1]/p[1]:.0f}-{net[1]/p[0]:.0f} cores")
    n,price,speed=CPU
    for net in NETS: print(f"c7a.48xlarge {net[0]}: billion evaluations a dollar {' to '.join(f'{n*x*EVALS/net[1]*3.6e-3/price:.0f}' for x in speed[::-1])}; one of our cores {86.4e6/net[1]:,.0f} updates a day")
