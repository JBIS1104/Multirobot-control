import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from scipy.integrate import odeint

# 1. The Dynamics Equation (applied per axis)
def agreement_protocol(x, t, L):
    return -np.dot(L, x)

# 2. Setup
n_robots = 5
colors = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple"]

# 2D initial positions: each robot starts at a unique (x, y)
pos0 = np.array([
    [10.0,  2.0],
    [ 2.0, 10.0],
    [ 8.0,  7.0],
    [ 4.0,  1.0],
    [ 6.0,  9.0],
])

t = np.linspace(0, 10, 500)

# ==========================================
# SCENARIO A: Balanced Directed Cycle
# 1->2, 2->3, 3->4, 4->5, 5->1
# ==========================================
A_balanced = np.zeros((n_robots, n_robots))
A_balanced[1, 0] = 1
A_balanced[2, 1] = 1
A_balanced[3, 2] = 1
A_balanced[4, 3] = 1
A_balanced[0, 4] = 1
L_balanced = np.diag(np.sum(A_balanced, axis=1)) - A_balanced

# Simulate x and y independently
x_bal = odeint(agreement_protocol, pos0[:, 0], t, args=(L_balanced,))
y_bal = odeint(agreement_protocol, pos0[:, 1], t, args=(L_balanced,))

# ==========================================
# SCENARIO B: Moving Leader-Follower
# Robot 1 follows a circular path. Followers chase it via consensus.
# ==========================================
A_leader = np.zeros((n_robots, n_robots))
A_leader[1, 0] = 1  # R2 listens to R1
A_leader[2, 0] = 1  # R3 listens to R1
A_leader[3, 2] = 1  # R4 listens to R3
A_leader[4, 3] = 1  # R5 listens to R4
L_leader = np.diag(np.sum(A_leader, axis=1)) - A_leader

# Leader circular trajectory
def leader_traj(tk):
    cx, cy, radius, omega = 6.0, 5.5, 3.0, 0.8
    return np.array([cx + radius * np.cos(omega * tk),
                     cy + radius * np.sin(omega * tk)])

# Discrete Euler integration — leader position is forced each step
dt_sim = t[1] - t[0]
pos = pos0.copy()
hist_lead = np.zeros((len(t), n_robots, 2))

for k, tk in enumerate(t):
    pos[0] = leader_traj(tk)          # override leader with trajectory
    hist_lead[k] = pos.copy()
    ds = -(L_leader @ pos)            # consensus: follower rows only matter
    pos[1:] += ds[1:] * dt_sim        # only update followers

x_lead = hist_lead[:, :, 0]
y_lead = hist_lead[:, :, 1]

# ==========================================
# 3. Animated 2D Top-View Side-by-Side
# ==========================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))

def setup_ax(ax, x_hist, y_hist, title):
    """Draw ghost trajectories and return live scatter + label artists."""
    for i in range(n_robots):
        ax.plot(x_hist[:, i], y_hist[:, i], color=colors[i],
                alpha=0.25, linestyle='--')
    sc = ax.scatter(x_hist[0, :], y_hist[0, :],
                    c=colors, s=130, edgecolors='black', zorder=3)
    lbls = [ax.text(x_hist[0, i] + 0.1, y_hist[0, i] + 0.1, f'R{i+1}',
                    fontsize=9, fontweight='bold') for i in range(n_robots)]
    pad = 1.0
    ax.set_xlim(x_hist.min() - pad, x_hist.max() + pad)
    ax.set_ylim(y_hist.min() - pad, y_hist.max() + pad)
    ax.set_aspect('equal', adjustable='box')
    ax.set_xlabel('X position')
    ax.set_ylabel('Y position')
    ax.set_title(title, fontsize=13)
    ax.grid(True, linestyle='--', alpha=0.5)
    return sc, lbls

sc_a, lbls_a = setup_ax(ax1, x_bal, y_bal, 'Scenario A: Balanced Directed Cycle')
sc_b, lbls_b = setup_ax(ax2, x_lead, y_lead, 'Scenario B: Leader-Follower (Unbalanced)')

def update(frame):
    # Update Scenario A
    sc_a.set_offsets(np.c_[x_bal[frame], y_bal[frame]])
    for i, txt in enumerate(lbls_a):
        txt.set_position((x_bal[frame, i] + 0.1, y_bal[frame, i] + 0.1))
    # Update Scenario B
    sc_b.set_offsets(np.c_[x_lead[frame], y_lead[frame]])
    for i, txt in enumerate(lbls_b):
        txt.set_position((x_lead[frame, i] + 0.1, y_lead[frame, i] + 0.1))
    fig.suptitle(f'2D Top-View Consensus  —  t = {t[frame]:.2f}s', fontsize=14, fontweight='bold')
    return (sc_a, sc_b, *lbls_a, *lbls_b)

ani = FuncAnimation(fig, update, frames=len(t), interval=30, blit=False)
plt.tight_layout()
plt.show()