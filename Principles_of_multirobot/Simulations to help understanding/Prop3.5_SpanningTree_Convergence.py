"""
CHAPTER 3 — Experiment 2
========================
Proposition 3.5 : A necessary and sufficient condition for agreement protocol
                  x_dot = -L(G)x to converge to the agreement subspace from
                  any initial condition is that the underlying undirected graph
                  contains a SPANNING TREE (i.e. is connected).

What to observe
---------------
* TOP ROW    – Graph topology (drawn with networkx).
* BOTTOM ROW – State trajectories over time.

Scenario A  CONNECTED graph (spanning tree exists)
            → all states converge to the same value  ✓

Scenario B  DISCONNECTED graph (no spanning tree)
            → each connected component converges to its own local average  ✗
            → global consensus is NOT reached
"""

import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
from scipy.linalg import expm

# ── simulation helper ────────────────────────────────────────────────────────
def simulate(L, x0, t):
    return np.array([expm(-L * ti) @ x0 for ti in t])

# ── time ─────────────────────────────────────────────────────────────────────
t  = np.linspace(0, 10, 500)
x0 = np.array([10.0, 1.0, 8.0, 3.0, 6.0])
n  = len(x0)
colors = ["tab:blue","tab:orange","tab:green","tab:red","tab:purple"]

# ── Scenario A : connected (path graph — minimal spanning tree) ──────────────
A_conn = np.array([
    [0,1,0,0,0],
    [1,0,1,0,0],
    [0,1,0,1,0],
    [0,0,1,0,1],
    [0,0,0,1,0],
], dtype=float)
D_conn  = np.diag(A_conn.sum(axis=1))
L_conn  = D_conn - A_conn
hist_conn = simulate(L_conn, x0, t)

lam2_conn = np.sort(np.linalg.eigvalsh(L_conn))[1]

# ── Scenario B : disconnected — nodes {0,1,2} and {3,4} ─────────────────────
A_disc = np.array([
    [0,1,1,0,0],
    [1,0,1,0,0],
    [1,1,0,0,0],
    [0,0,0,0,1],
    [0,0,0,1,0],
], dtype=float)
D_disc  = np.diag(A_disc.sum(axis=1))
L_disc  = D_disc - A_disc
hist_disc = simulate(L_disc, x0, t)

eigs_disc = np.sort(np.linalg.eigvalsh(L_disc))
zero_eigs  = int(np.sum(np.isclose(eigs_disc, 0)))

# ── plot ─────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Proposition 3.5 — Spanning Tree is Necessary & Sufficient for Agreement",
    fontsize=14, fontweight="bold"
)

def draw_graph(ax, A, title, node_colors):
    G = nx.from_numpy_array(A)
    pos = nx.circular_layout(G)
    nx.draw(G, pos, ax=ax, with_labels=True,
            node_color=node_colors, node_size=700,
            font_weight="bold", font_color="white",
            edge_color="gray", width=2)
    ax.set_title(title, fontsize=12)

# Top-left : connected graph
node_col_conn = [colors[i] for i in range(n)]
draw_graph(axes[0, 0], A_conn,
           f"Scenario A — Connected (Path P₅)\nλ₂ = {lam2_conn:.3f}  →  1 zero eigenvalue",
           node_col_conn)

# Top-right : disconnected graph — colour by component
comp_cols = ["tab:blue","tab:blue","tab:blue","tab:red","tab:red"]
draw_graph(axes[0, 1], A_disc,
           f"Scenario B — Disconnected (2 components)\n{zero_eigs} zero eigenvalues  →  NO global consensus",
           comp_cols)

# Bottom-left : trajectories (connected)
ax = axes[1, 0]
for i in range(n):
    ax.plot(t, hist_conn[:, i], color=colors[i], linewidth=2, label=f"R{i+1} (x₀={x0[i]:.0f})")
ax.axhline(np.mean(x0), color="black", linestyle="--", linewidth=1.5,
           label=f"Global mean = {np.mean(x0):.1f}")
ax.set_title("State Trajectories — Connected\n✓ All converge to global average", fontsize=11)
ax.set_xlabel("Time"); ax.set_ylabel("State xᵢ(t)")
ax.legend(fontsize=8); ax.grid(True, linestyle="--", alpha=0.4)

# Bottom-right : trajectories (disconnected)
ax = axes[1, 1]
for i in range(n):
    ax.plot(t, hist_disc[:, i], color=colors[i], linewidth=2, label=f"R{i+1} (x₀={x0[i]:.0f})")
# Local averages per component
avg_comp1 = np.mean(x0[:3])
avg_comp2 = np.mean(x0[3:])
ax.axhline(avg_comp1, color="tab:blue", linestyle="--", linewidth=1.5,
           label=f"Component {{0,1,2}} avg = {avg_comp1:.1f}")
ax.axhline(avg_comp2, color="tab:red",  linestyle="--", linewidth=1.5,
           label=f"Component {{3,4}} avg = {avg_comp2:.1f}")
ax.axhline(np.mean(x0), color="black", linestyle=":", linewidth=1.2, alpha=0.5,
           label=f"(Global mean = {np.mean(x0):.1f} not reached)")
ax.set_title("State Trajectories — Disconnected\n✗ Each component agrees internally only", fontsize=11)
ax.set_xlabel("Time"); ax.set_ylabel("State xᵢ(t)")
ax.legend(fontsize=8); ax.grid(True, linestyle="--", alpha=0.4)

plt.tight_layout()
plt.show()
