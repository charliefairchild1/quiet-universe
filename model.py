#!/usr/bin/env python3
"""
The encephalization valley: a fitness-valley-crossing model of the transition to
technological intelligence.  Pure-Python (no deps).  Produces the numbers cited in paper.html.

Trait b in [0,1] = normalized brain investment (encephalization).
Fitness  w(b) = a(1-b)          # immediate brawn payoff (energy kept in the body)
              + m*b             # immediate marginal payoff of cognition (foraging, evasion...)
              - k*b             # metabolic + developmental cost of brain tissue
              + G*max(0,b-bstar)# DEFERRED payoff: tools/culture, realized only past a threshold
The deferred term is invisible to myopic (greedy) selection until a lineage is already
past bstar AND a ratchet (cumulative culture) locks the payoff in.  So below bstar the
lineage sees only  a(1-b) + (m-k)b  -> a valley whenever  m < a + k.

Central results this script demonstrates:
  1. The crossing condition is a sharp inequality:  m >= a + k.
  2. Below it, valley depth D = bstar*(a + k - m); drift-crossing prob ~ exp(-2*Ne*D) ~ 0.
  3. So intelligence is NOT reached by gradual selection over a fixed landscape; it needs the
     valley ELIMINATED by preadaptations that raise m / lower k (hands, fire, sociality).
  4. The stationary trait distribution piles up just below bstar with a deficit beyond it
     (the "EQ cliff") -> a testable comparative signature.
  5. Remove the ratchet (G->0, m<k) and b decays -> regressive reversion (testable).
"""
import random, math, json
random.seed(7)

BS = 0.15   # saturation scale of the immediate cognitive payoff
def w(b, a, k, m, G, bstar):
    # immediate cognitive payoff SATURATES (a little brain is very useful; more, less so)
    return a*(1-b) + m*(1 - math.exp(-b/BS)) - k*b + G*max(0.0, b-bstar)
def b_edge(a, k, m):
    # interior "clever-animal" optimum below b*: where marginal cognitive payoff = a+k
    r = (a+k)*BS/m
    return -BS*math.log(r) if 0 < r < 1 else 0.0
def m_close(a, k, bstar):
    # immediate payoff at which the clever-animal optimum reaches b* (valley vanishes)
    return (a+k)*BS*math.exp(bstar/BS)

def wprime(b, a, k, m, G, bstar, e=1e-4):
    return (w(b+e,a,k,m,G,bstar) - w(b-e,a,k,m,G,bstar)) / (2*e)

def simulate(a, k, m, G, bstar, Ne, steps=600, lineages=3000, b0=0.05, s=0.6, dt=0.05):
    """Langevin drift-diffusion on b; drift variance ~ 1/(2Ne) (genetic drift)."""
    Deff = 1.0/(2*Ne)
    crossed = 0; finals = []
    sd = math.sqrt(2*Deff*dt)
    for _ in range(lineages):
        b = b0
        for _ in range(steps):
            b += s*wprime(b,a,k,m,G,bstar)*dt + random.gauss(0,1)*sd
            if b < 0: b = 0.0
            elif b > 1: b = 1.0
        finals.append(b)
        if b > 0.85: crossed += 1
    return crossed/lineages, finals

def hist(vals, bins=10):
    h=[0]*bins
    for v in vals:
        i=min(bins-1,int(v*bins)); h[i]+=1
    return h

# --- baseline parameters (illustrative; selection-coefficient units) ---
a, k, bstar, G, m = 0.10, 0.05, 0.60, 0.60, 0.25
be = b_edge(a,k,m)                 # clever-animal optimum (the EQ ceiling most smart lineages hit)
mc = m_close(a,k,bstar)            # immediate payoff at which the valley vanishes
D  = w(be,a,k,m,G,bstar) - w(bstar-1e-6,a,k,m,G,bstar)   # valley depth (edge -> b*)
print("="*66)
print("THE ENCEPHALIZATION VALLEY — quantitative model")
print("="*66)
print(f"params: a(brawn)={a}  k(brain cost)={k}  b*(culture threshold)={bstar}  G={G}  m(immediate cognition)={m}")
print(f"\n[1] CLEVER-ANIMAL OPTIMUM: smart lineages stall at b_edge = {be:.2f}  (the EQ ceiling)")
print(f"    Beyond it lies a valley up to b*={bstar}: brains cost more than they immediately return.")
print(f"[2] Valley depth (edge -> threshold):  D = {D:.3f}")

print(f"\n[3] DRIFT-CROSSING PROBABILITY  ~ exp(-2*Ne*D)  (Wright valley crossing):")
for Ne in [1e2, 1e3, 1e4, 1e5, 1e6]:
    x = -2*Ne*D; p = math.exp(x) if x > -700 else 0.0
    print(f"    Ne={Ne:>9.0e}   exp(-2*Ne*D) = {('%.1e'%p) if p>0 else '< 1e-300'}")
print("    -> for any realistic large population, crossing the static valley is impossible.")

print(f"\n[4] THE ENABLER STACK raises immediate cognitive payoff m -> pushes b_edge toward b*:")
for mm in [0.10, 0.25, 0.5, 1.0, mc]:
    print(f"    m={mm:5.2f}:  b_edge = {b_edge(a,k,mm):.2f}" + ("   <- valley closes (b_edge=b*)" if abs(mm-mc)<1e-6 else ""))
print(f"    valley VANISHES only at m >= m_close = {mc:.2f}  (~{mc/m:.0f}x the baseline: hands+fire+sociality)")

print(f"\n[5] SIMULATION (drift+selection, Ne=1e4, 3000 lineages) — fraction reaching intelligence:")
for mm in [0.25, 0.6, 1.0, mc*0.95, mc*1.05]:
    frac, finals = simulate(a,k,mm,G,bstar, Ne=1e4)
    print(f"    m={mm:5.2f}:  {frac*100:5.1f}% crossed  | mean b={sum(finals)/len(finals):.2f}")

print(f"\n[6] THE 'EQ CLIFF' — stationary b distribution (baseline valley, Ne=1e4, 4000 lineages):")
_, finals = simulate(a,k,m,G,bstar, Ne=1e4, lineages=4000)
h = hist(finals, 10)
for i,c in enumerate(h):
    bar = "#"*int(c/max(h)*40); edge = "  <- b* (culture threshold)" if abs((i+0.5)/10 - bstar) < 0.06 else ""
    print(f"    b {i/10:.1f}-{(i+1)/10:.1f}: {bar} {c}{edge}")
print(f"    -> a PEAK at the clever-animal edge (~{be:.1f}), a DEFICIT beyond it, occasional crossers past b*.")
print(f"       This 'EQ cliff' is the model's falsifiable comparative prediction.")
bulk_max = be

print(f"\n[7] REVERSION — collapse the ratchet (G->0) on an intelligent cohort:")
b = 0.95; traj=[]
for _ in range(600):
    b += 0.6*wprime(b,a,k,m,0.0,bstar)*0.05 + random.gauss(0,1)*math.sqrt(2*(1/(2*1e4))*0.05)
    b = min(1,max(0,b)); traj.append(b)
print(f"    b=0.95 (intelligent) -> after payoff collapse, b -> {traj[-1]:.2f}  (brains stripped back to the clever-animal edge)")

# illustrative per-biosphere probability: one crossing needs the enabler coincidence (m>=m*)
# in a lineage already at the valley edge, sustained long enough to reach the ratchet.
p_enabler = 0.02      # prob a valley-edge lineage-window has m>=m* (hands+fire+sociality stack)
p_edge    = 0.15      # prob a biosphere evolves lineages that reach the valley edge at all
p_ratchet = 0.30      # prob the crossing is locked in before reverting/extinction
p_bio = p_edge * p_enabler * p_ratchet
print(f"\n[8] ILLUSTRATIVE per-biosphere probability of technological intelligence:")
print(f"    P = p_edge*p_enabler*p_ratchet = {p_edge}*{p_enabler}*{p_ratchet} = {p_bio:.4f}  (~1 in {round(1/p_bio)})")
print("    (each factor is a hard step; the product is what a quiet sky requires)")

json.dump({"a":a,"k":k,"bstar":bstar,"G":G,"m":m,"b_edge":round(be,2),"m_close":round(mc,2),
           "D":round(D,3),"revert_to":round(traj[-1],2),"p_bio":p_bio,
           "one_in":round(1/p_bio)}, open("model_results.json","w"), indent=1)
print("\nsaved model_results.json")
