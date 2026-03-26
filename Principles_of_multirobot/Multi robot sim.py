import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# 1. Setup Parameters
n_robots = 4
dt = 0.1
timesteps = 100
# VARIABlE: Change this weight to see how 'aggressive' the robots are
w = 0.5 

# 2. Define the Directed Graph (Adjacency Matrix A)
# Let's create a directed cycle: 1 -> 2 -> 3 -> 4 -> 1
A = np.zeros((n_robots, n_robots))
A[1, 0] = w  # Robot 2 listens to Robot 1
A[2, 1] = w  # Robot 3 listens to Robot 2
A[3, 2] = w  # Robot 4 listens to Robot 3
A[0, 3] = w  # Robot 1 listens to Robot 4

# 3. Calculate the In-Degree Laplacian (L)
# Diagonal entries = sum of incoming weights
D = np.diag(np.sum(A, axis=1))
L = D - A

# 4. Initial Positions (Random)
# Each row is [x, y] for one robot (top-view plane)
s = np.array(
    [
        [10.0, 2.0],
        [2.0, 10.0],
        [8.0, 7.0],
        [4.0, 1.0],
    ],
    dtype=float,
)
history = [s.copy()]

# 5. Run Simulation (Discrete Integration)
for _ in range(timesteps):
    # Consensus update applied to both x and y coordinates
    ds = -L @ s
    s += ds * dt
    history.append(s.copy())

# 6. Plotting results in a 2D top-view
history = np.array(history)

fig, ax = plt.subplots(figsize=(8, 8))
colors = ["tab:blue", "tab:orange", "tab:green", "tab:red"]

# Draw full trajectories once for context
for i in range(n_robots):
    ax.plot(
        history[:, i, 0],
        history[:, i, 1],
        color=colors[i],
        alpha=0.35,
        linestyle="--",
        label=f"Robot {i+1} path",
    )

points = ax.scatter(
    history[0, :, 0],
    history[0, :, 1],
    c=colors,
    s=120,
    edgecolors="black",
    zorder=3,
)

labels = [
    ax.text(history[0, i, 0] + 0.12, history[0, i, 1] + 0.12, f"R{i+1}")
    for i in range(n_robots)
]

ax.set_title(f"2D Top-View Consensus (Directed Cycle, w={w})")
ax.set_xlabel("X position")
ax.set_ylabel("Y position")
ax.grid(True)
ax.set_aspect("equal", adjustable="box")

# Keep axis limits stable through animation
pad = 1.0
xmin = np.min(history[:, :, 0]) - pad
xmax = np.max(history[:, :, 0]) + pad
ymin = np.min(history[:, :, 1]) - pad
ymax = np.max(history[:, :, 1]) + pad
ax.set_xlim(xmin, xmax)
ax.set_ylim(ymin, ymax)
ax.legend(loc="upper right")


def update(frame):
    points.set_offsets(history[frame])
    for i, txt in enumerate(labels):
        txt.set_position((history[frame, i, 0] + 0.12, history[frame, i, 1] + 0.12))
    ax.set_title(
        f"2D Top-View Consensus (Directed Cycle, w={w}) - step {frame}/{timesteps}"
    )
    return (points, *labels)


ani = FuncAnimation(fig, update, frames=timesteps + 1, interval=70, blit=False)

# Keep animation object alive until show() closes
_ = ani
plt.show()