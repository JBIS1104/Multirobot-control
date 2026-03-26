"""
CHAPTER 3 — Experiment 1
========================
Definition 3.3 : The Agreement Set  A = span{1} = {x | x_i = x_j for all i,j}
Theorem  3.4  : The agreement protocol x_dot = -L(G)x converges to A with a
                rate dictated by lambda_2(G), the Fiedler (2nd-smallest) eigenvalue.

What to observe
---------------
* LEFT  – Three graphs: Path P5, Cycle C5, Complete K5.
          Their Fiedler eigenvalues lambda_2 grow from small → large.
* MIDDLE – Agreement trajectories for all three graphs from the same x0.
           Faster convergence ↔ larger lambda_2.
* RIGHT  – The theoretical decay envelope  e^{-lambda_2 * t} drawn for each
           graph confirms the analytical prediction of Theorem 3.4.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import expm

# ── helpers ─────────────────────────────────────────────────────────────────
def make_path_laplacian(n):
    L = np.zeros((n, n))
    for i in range(n - 1):
        L[i, i] += 1; L[i+1, i+1] += 1
        L[i, i+1] -= 1; L[i+1, i] -= 1
    return L

def make_cycle_laplacian(n):
    L = make_path_laplacian(n)
    L[0, n-1] -= 1; L[n-1, 0] -= 1
    L[0, 0] += 1;   L[n-1, n-1] += 1
    return L

def make_complete_laplacian(n):
    return n * np.eye(n) - np.ones((n, n))

def simulate(L, x0, t):
    """Exact solution:  x(t) = e^{-Lt} x0"""
    return np.array([expm(-L * ti) @ x0 for ti in t])

def fiedler(L):
    eigs = np.sort(np.linalg.eigvalsh(L))
    return eigs[1]   # second-smallest eigenvalue

# ── setup ────────────────────────────────────────────────────────────────────
n  = 5
x0 = np.array([10.0, 2.0, 8.0, 4.0, 1.0])
t  = np.linspace(0, 8, 400)

graphs = {
    "Path  P5\n(slow)":     make_path_laplacian(n),
    "Cycle  C5\n(medium)":  make_cycle_laplacian(n),
    "Complete K5\n(fast)":  make_complete_laplacian(n),
}
colors_g = ["tab:blue", "tab:green", "tab:red"]

# ── simulate ─────────────────────────────────────────────────────────────────
results = {}
lambdas = {}
for name, L in graphs.items():
    results[name] = simulate(L, x0, t)
    lambdas[name] = fiedler(L)

avg = np.mean(x0)   # consensus value (all graphs converge here since undirected + connected)

# ── plot ─────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(17, 6))
fig.suptitle(
    "Definition 3.3 & Theorem 3.4 — Agreement Set and Fiedler Eigenvalue",
    fontsize=14, fontweight="bold"
)

# Panel 1: graph Laplacians / lambda_2 bar chart
ax = axes[0]
names  = list(graphs.keys())
lam2s  = [lambdas[n_] for n_ in names]
bars = ax.bar(names, lam2s, color=colors_g, edgecolor="black", width=0.5)
for bar, val in zip(bars, lam2s):
    ax.text(bar.get_x() + bar.get_width()/2, val + 0.05,
            f"λ₂ = {val:.3f}", ha="center", va="bottom", fontsize=10, fontweight="bold")
ax.set_title("Fiedler Eigenvalue λ₂ per Graph\n(controls convergence speed)", fontsize=12)
ax.set_ylabel("λ₂(G)")
ax.set_ylim(0, max(lam2s) * 1.3)
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.axhline(0, color="black", linewidth=0.8)

# Panel 2: state trajectories
ax = axes[1]
for (name, hist), col in zip(results.items(), colors_g):
    lbl_done = False
    for i in range(n):
        ax.plot(t, hist[:, i], color=col, alpha=0.7,
                label=name.replace("\n", " ") if not lbl_done else "")
        lbl_done = True
ax.axhline(avg, color="black", linestyle="--", linewidth=1.5,
           label=f"Agreement value (mean = {avg:.1f})")
ax.set_title("Agreement Trajectories  ẋ = −L(G)x\n(same x₀, different graphs)", fontsize=12)
ax.set_xlabel("Time")
ax.set_ylabel("State xᵢ(t)")
ax.legend(fontsize=8)
ax.grid(True, linestyle="--", alpha=0.4)

# Panel 3: disagreement decay vs theoretical envelope e^{-lambda2 * t}
ax = axes[2]
for (name, hist), col, lam2 in zip(results.items(), colors_g, lam2s):
    # disagreement = max deviation from the mean
    disagreement = np.max(np.abs(hist - avg), axis=1)
    ax.semilogy(t, disagreement + 1e-12, color=col, linewidth=2,
                label=f"{name.replace(chr(10), ' ')}  (λ₂={lam2:.2f})")
    # theoretical bound
    D0 = np.max(np.abs(x0 - avg))
    ax.semilogy(t, D0 * np.exp(-lam2 * t), color=col,
                linestyle=":", linewidth=1.5, alpha=0.6)
ax.set_title("Disagreement Decay  (log scale)\nsolid = actual, dotted = e^{-λ₂t}", fontsize=12)
ax.set_xlabel("Time")
ax.set_ylabel("max |xᵢ − mean|")
ax.legend(fontsize=8)
ax.grid(True, which="both", linestyle="--", alpha=0.4)

plt.tight_layout()
plt.show()
