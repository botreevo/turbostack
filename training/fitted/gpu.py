"""What an RTX 3090 might do to a trainer update, from the profile of one CPU core (tests/profile.c) and assumed
GPU efficiencies. Every (good, bad) pair is an assumption, to be replaced by the one-hour test; see GPU.md."""
PEAK=35.6e12
LAUNCH=(4e-6,10e-6)          # seconds a kernel: hand-written CUDA or a replayed graph, against eager PyTorch
FORWARD,STEP=15,80           # kernels in a forward pass, and in forward, backward, clipping and optimiser
COPY=(10e-6,30e-6)           # one small transfer, on top of its bytes
PCIE=(20e9,10e9)             # bytes a second
ROUNDS=16                    # times 64 boards each choose a move, one after another, in an update of 1,000
EVALS,PLAYED=186_000,23_000  # evaluations an update, and those of them needed to choose moves
BOARD=64                     # bytes to send a landing
# name, CPU ms an update, CPU ms generating moves, multiply-adds an evaluation, share of peak (big batch), (small batch)
NETS=[("today's",446,17,193e3,(.20,.07),(.08,.02)),("5 times",2456,21,961e3,(.30,.12),(.15,.05)),("19 times",9352,26,3.665e6,(.40,.18),(.25,.08))]
def update(net,i,cores=4,steps=30,rounds=ROUNDS,batch=100):
    _,_,moves,madds,big,small=net; fl=2*madds
    target=(EVALS-PLAYED)*fl/(PEAK*big[i])+EVALS*BOARD/PCIE[i]+FORWARD*LAUNCH[i]
    play=PLAYED*fl/(PEAK*small[i])+rounds*(FORWARD*LAUNCH[i]+2*COPY[i])
    learn=steps*(STEP*LAUNCH[i]+3*batch*fl/(PEAK*small[i]*.5))
    return [1e3*x for x in (target,play,learn)]+[moves/cores]
if __name__=="__main__":
    print("net, case: targets + play + optimiser steps + moves on 4 cores = ms an update; worth how many CPU cores")
    for net in NETS:
        for i,case in enumerate(("good","bad")):
            p=update(net,i); print(f"{net[0]:9}{case:5}"+" + ".join(f"{x:.1f}" for x in p)+f" = {sum(p):.0f} ms; {net[1]/sum(p):.0f} cores")
        for i,case in enumerate(("good","bad")):
            p=update(net,i,steps=30/16,rounds=1,batch=1600); print(f"  16x boards and minibatch, {case}: {sum(p):.0f} ms a thousand decisions; {net[1]/sum(p):.0f} cores")
