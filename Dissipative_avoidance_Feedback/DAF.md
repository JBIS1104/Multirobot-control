# Dissipative Avoidance Feedback (DAF) — A Beginner-Friendly Explanation

---

## The Big Picture

Imagine you have a robot (like a drone or a wheeled vehicle) that needs to travel from point A to point B in a room full of obstacles it has never seen before. The robot can only "see" nearby obstacles using sensors like LiDAR or a depth camera.

The classic approach to this problem is called **Artificial Potential Fields (APF)**: you create an invisible "force field" around each obstacle that *pushes* the robot away, like magnets repelling each other. The problem? This push is sudden and aggressive — the robot jerks around, wastes energy, and can get stuck.

This paper proposes a new idea: **Dissipative Avoidance Feedback (DAF)**. Instead of *pushing* the robot away from obstacles, DAF *slows it down* as it approaches one — like the air resistance you feel when you put your hand out of a car window. The closer you get, the more the braking kicks in, but only in the direction of the obstacle. If you're sliding *along* a wall (not into it), the braking doesn't activate. This leads to smoother, more natural motion.

### Key differences from APF at a glance

| Feature | APF (Classical) | DAF (This Paper) |
|---|---|---|
| Avoidance mechanism | Repulsive *force* (pushes away) | Dissipative *braking* (slows down) |
| Depends on | Position only | Position **and** velocity |
| Motion quality | Jerky, aggressive | Smooth, natural |
| Local minima | Prone to getting stuck | Much less likely |
| What it needs from sensors | Distance + direction to obstacle | Distance + direction to obstacle |

---

## The Setup (Section III)

### The Robot

The robot is modelled as a ball with radius R moving through n-dimensional space (2D for ground robots, 3D for drones).

### The Workspace

- **W** — the entire bounded region the robot lives in (the "room").
- **O₁, O₂, …, Oₘ** — the obstacles inside the room.
- **X** (free space) — everything in the room that is *not* inside an obstacle. This is where the robot is allowed to be.

### The Goal

Design a control input *u* (an acceleration command) so the robot:
1. **Never hits an obstacle** (safety).
2. **Reaches the target position pᵈ and stops there** (stability).
3. **Only uses local sensor data** — no pre-built map needed.

---

## Every Equation Explained

### Equation (1) — The unit normal vector

$$\nabla d_{\mathcal{A}^c}(p)$$

**What it is:** A unit-length arrow pointing from the robot's position *p* toward (or away from) the nearest obstacle boundary.

**Intuition:** If you're standing near a wall, this is an arrow that points straight out from the wall toward you. The robot uses this to know *which direction* the closest obstacle is.

- If the robot is outside the obstacle region, the arrow points *away* from the obstacle surface.
- If (hypothetically) inside, it points *toward* the surface.

This is called **η(p)** later in the paper for short.

---

### Equation (2) — Free space

$$\mathcal{X} := \mathcal{W} \setminus \bigcup_{i=1}^{m} \text{int}(\mathcal{O}_i)$$

**What it is:** The free space is the workspace minus all obstacle interiors.

**Intuition:** Take the room, cut out all the obstacles — what's left is where the robot can go.

---

### Equation (3) — Practical free space

$$\mathcal{X}_\epsilon := \{p \in \mathbb{R}^n : d_{\mathcal{X}^c}(p) \geq R + \epsilon\}$$

**What it is:** A *shrunken* version of the free space. Every obstacle is "inflated" by the robot's radius R plus a small safety margin ε.

**Intuition:** Since the robot is a ball of radius R, its *centre* must stay at least R away from any obstacle surface to avoid a collision. The extra ε is a safety buffer. Think of it as drawing a "keep out" zone around every obstacle that's slightly larger than the robot itself.

---

### Equation (4) — Feasibility condition on ε

$$0 < \epsilon < \min(h, \rho) - R$$

**What it is:** A rule for choosing the safety margin ε.

**Intuition:** You can't make the safety buffer too large, or the inflated obstacles would fill the entire room and the robot would have nowhere to go. The constants *h* and *ρ* describe how "well-behaved" the obstacle geometry is (how far from obstacles the math stays valid). This condition says: keep ε small enough that the practical free space still has room to navigate.

---

### Equation (5) — Robot dynamics (Newton's second law)

$$\dot{p} = v, \quad \dot{v} = u$$

**What it is:** The equations of motion for the robot.

**Intuition:** This is just Newton's second law for a unit-mass object.
- The first equation says: the rate of change of position equals velocity (if you're moving at 5 m/s, your position changes by 5 metres every second).
- The second equation says: the rate of change of velocity equals the control input *u* (acceleration). This is the knob we get to turn.

This is called "second-order dynamics" because acceleration (the second derivative of position) is the thing we control. Most prior work controlled velocity directly (first-order), which is simpler mathematically but less realistic.

---

### Equation (6) — Total Rayleigh dissipation function

$$D(p, v) := D_s(v) + D_a(p, v)$$

**What it is:** A function that describes how much energy the system is losing.

**Intuition:** Think of this as a friction model. It has two parts:
- **Dₛ** — standard friction that always slows the robot down (like air drag).
- **Dₐ** — *obstacle-aware* friction that only activates near obstacles and only when moving *toward* them.

---

### Equation (7) — Stabilization dissipation

$$D_s(v) := \frac{k_2}{2} v^\top v$$

**What it is:** Basic velocity damping.

**Intuition:** This is just regular friction/drag proportional to speed squared. The gain k₂ controls how much. It's always active and ensures the robot eventually comes to rest at the goal. The term v⊤v is the square of the robot's speed.

---

### Equation (8) — Avoidance dissipation

$$D_a(p, v) := \frac{k_3}{2} \gamma(d(p))\, v^\top \eta(p)\, \eta(p)^\top v$$

**What it is:** The core novelty of the paper — directional braking near obstacles.

**Intuition:** Let's unpack this piece by piece:
- **η(p)⊤v** — this is the component of velocity pointing *toward the nearest obstacle* (the dot product of velocity with the obstacle direction). If you're moving parallel to a wall, this is zero.
- **γ(d(p))** — a scaling function that gets *very large* when you're close to the obstacle (small d) and is zero when you're far away.
- Together: the braking force is strong when you're close to an obstacle AND moving toward it. If you're far away, or if you're sliding along the obstacle, this term is negligible.

This is like a smart brake that only engages when you're on a collision course.

---

### Equation (9) — Euler-Lagrange equation

$$\frac{d}{dt}\frac{\partial L}{\partial v} - \frac{\partial L}{\partial p} + \frac{\partial D}{\partial v} = 0$$

**What it is:** The fundamental equation from classical mechanics used to derive the controller.

**Intuition:** This is a recipe from physics. If you know the system's kinetic energy (motion), potential energy (goal attraction), and dissipation (friction), you can plug them all in here and it spits out the equations of motion. The Lagrangian L = T - U where T is kinetic energy and U is potential energy. The dissipation D adds friction-like terms.

---

### Equation (10) — Closed-loop dynamics

$$\dot{v} = -k_1(p - p_d) - k_2 v - k_3 \gamma(d(p))\, \eta(p)\, \eta(p)^\top v$$

**What it is:** The acceleration the robot should execute at every instant.

**Intuition:** Three terms, each with a clear job:

1. **−k₁(p − pᵈ)** — *"Go to the goal."* A spring-like force pulling the robot toward the target. The farther away, the stronger the pull.

2. **−k₂v** — *"Slow down."* A damping force proportional to velocity. Prevents overshooting and oscillation.

3. **−k₃ γ(d(p)) η(p) η(p)⊤ v** — *"Brake before you hit the wall."* The smart, directional obstacle braking. This term only has an effect when the robot is (a) near an obstacle AND (b) moving toward it. It applies braking *only in the direction of the obstacle*, leaving sideways motion unaffected.

---

### Equation (11) — The function γ (obstacle proximity scaling)

$$\gamma(z) := \begin{cases} 0, & z \in [\epsilon_2, +\infty) \\ \phi(z), & z \in [\epsilon_1, \epsilon_2) \\ z^{-1}, & z \in (0, \epsilon_1) \end{cases}$$

**What it is:** A smooth function that controls how aggressively the obstacle braking activates based on distance.

**Intuition:** Imagine three zones around every obstacle:
- **Far zone (d ≥ ε₂):** γ = 0. No obstacle braking at all — the robot moves freely.
- **Transition zone (ε₁ ≤ d < ε₂):** γ smoothly ramps up via a blending function φ. This ensures no sudden jumps.
- **Close zone (0 < d < ε₁):** γ = 1/d. The braking grows without bound as the robot approaches the obstacle. This is what guarantees the robot can *never* actually reach the obstacle surface — the closer it gets, the harder it brakes.

---

### Equation (12) — Conditions on ε₁ and ε₂

$$0 < \epsilon_1 < \epsilon_2 < \min(h, \rho) - (R + \epsilon)$$

**What it is:** Rules for choosing the activation zone thresholds.

**Intuition:** ε₁ and ε₂ must be positive, ε₂ must be larger than ε₁ (the transition zone must exist), and both must be small enough that they lie within the region where the distance function is mathematically well-behaved.

---

### Equation (13) — The DAF controller (the main result)

$$u = -k_1(p - p_d) - k_2 v - k_3 \gamma(d(p))\, \eta(p)\, \eta(p)^\top v$$

**What it is:** The control law — the actual acceleration command sent to the robot at each time step.

**Intuition:** This is the same as equation (10) — it's written again to emphasise that this is the *controller* (the thing you implement). To compute it, the robot needs:
1. Its own position p and velocity v (from onboard sensors/estimation).
2. The distance to the nearest obstacle d(p) (from LiDAR or depth camera).
3. The direction to the nearest obstacle η(p) (from the same sensor).

That's it. No map, no global planning, no obstacle parametrization.

---

### Equation (14) — Undesired equilibrium points

$$\mathcal{E} := \{p \in \partial \mathcal{X}_\epsilon : (p - p_d) = \mu\, \eta(p),\; \mu > 0\}$$

**What it is:** The set of "bad" resting points where the robot could theoretically get stuck.

**Intuition:** These are points on the obstacle boundary where the goal is *directly behind* the obstacle — the pull toward the goal and the obstacle braking perfectly cancel out. Geometrically, this means the robot, the obstacle surface normal, and the goal are all collinear, with the obstacle between the robot and the goal. Think of it as the robot sitting on the exact "top" of an obstacle (from the goal's perspective), perfectly balanced.

---

### Equation (15) — Curvature instability condition

$$\lambda_H(p^*) > \frac{1}{\|p^* - p_d\|}$$

**What it is:** A condition on the obstacle's curvature that guarantees the robot *won't stay stuck* at the bad equilibrium points.

**Intuition:** λ_H is an eigenvalue of the Hessian of the distance function — in plain terms, it measures how *curved* the obstacle surface is at that point.
- If the obstacle is sufficiently curved (convex, like a ball), then any balancing point is like balancing on top of a basketball — the slightest perturbation and you slide off. The equilibrium is **unstable**, so the robot escapes.
- If the obstacle is flat or concave (like a bowl), the robot might settle into the basin and get stuck.

The right-hand side 1/‖p* − pᵈ‖ gets smaller when the goal is far away, making the condition easier to satisfy. So the further the goal, the less curvature is needed.

---

### Equations (16)–(17) — APF potential energy (for comparison)

$$U_a(p) := \frac{k_a}{2}\|p - p_d\|^2$$

$$U_r(p) := \begin{cases} \frac{k_r}{2}\left(\frac{1}{d(p)} - \frac{1}{\epsilon_2}\right)^2, & d(p) \leq \epsilon_2 \\ 0, & d(p) > \epsilon_2 \end{cases}$$

**What they are:** The attractive and repulsive potential energies used in the classical APF approach.

**Intuition:**
- **Uₐ** is a "bowl" centred on the goal — the robot rolls downhill toward pᵈ. Identical in spirit to the k₁ term in DAF.
- **Uᵣ** is a "hill" around each obstacle — the closer the robot gets, the steeper the hill, pushing it away. This inverse-distance-squared term creates strong *forces* that cause the jerky behaviour DAF avoids.

---

### Equation (18) — APF controller (for comparison)

$$u_{\text{APF}} = -k_a(p - p_d) - k_v v + k_r F_r(p)$$

**What it is:** The classical APF control law.

**Intuition:** Similar structure to DAF, but the obstacle term Fᵣ is a *repulsive force* based only on position. It pushes the robot away from obstacles regardless of whether the robot is moving toward them or not. This is why APF causes abrupt direction changes — the force is always there, always pushing, even if the robot is already moving away.

---

### Equation (19) — Lyapunov function (for the safety proof)

$$L(p, v) = \frac{k_1}{2}\|p - p_d\|^2 + \frac{1}{2}\|v\|^2$$

**What it is:** A candidate "energy" function used to prove the system is stable and safe.

**Intuition:** This is the total mechanical energy of the system: potential energy (distance to goal) plus kinetic energy (speed). If we can show this energy only *decreases* over time, then the robot must be getting closer to the goal and/or slowing down — it can't run away or speed up forever.

---

### Equation (20) — Time derivative of the Lyapunov function

$$\dot{L}(p, v) = -k_2\|v\|^2 - k_3 \gamma(d(p))\, \dot{d}^2(p, v)$$

**What it is:** How fast the energy is changing over time.

**Intuition:** Both terms are negative (or zero), which means **energy only decreases**. This is the mathematical proof that:
- The robot always slows down (k₂ term drains kinetic energy).
- Near obstacles, energy drains even faster when approaching them (k₃ γ term).
- Since energy decreases and is bounded below by zero, the robot's position and velocity must remain bounded — it can't fly off to infinity.
- Since d(p) > 0 is maintained (the distance to obstacles stays positive), the robot never collides.

---

### Equation (21) — Dynamics of the distance-to-obstacle

$$\ddot{d}(p, v) = -k_3 \Phi(d, \dot{d}) - k_2 \dot{d} - \alpha(p, v)$$

**What it is:** How the robot's distance to the nearest obstacle evolves over time (second derivative).

**Intuition:** This equation governs whether the robot is accelerating toward or away from obstacles. The term Φ provides the key barrier — when d gets small, Φ blows up, creating an overwhelming deceleration that prevents d from reaching zero (collision).

---

### Equations (22)–(23) — Helper definitions

$$\Phi(d, \dot{d}) := \gamma(d(p))\, \dot{d}(p, v)$$

$$\alpha(p, v) := k_1 \eta(p)^\top(p - p_d) - v^\top H(p) v$$

**What they are:**
- **Φ** combines the proximity scaling γ with the rate of change of distance. It represents the "barrier effect."
- **α** captures two things: (1) the component of the goal-seeking force in the obstacle direction, and (2) a curvature term from the Hessian H(p). It stays bounded, which is important for the safety proof.

---

### Equation (24) — Convergence to the undesired equilibria direction

$$(p - p_d) \to \mu\, \eta, \quad \text{with } \mu = \|p - p_d\| > 0$$

**What it is:** If the robot doesn't converge to the goal, then the direction from the goal to the robot aligns with the obstacle normal.

**Intuition:** This characterises the "stuck" scenario: the robot ends up on the far side of an obstacle from the goal, with everything lined up. The paper then shows (via the curvature condition) that this alignment is unstable for curved obstacles.

---

### Equation (25) — Asymptotic (frozen) system

$$\dot{p} = v, \quad \dot{v} = -k_1(p - p_d) - k_2 v - k_3 \alpha_\Phi\, \eta(p)$$

**What it is:** A simplified version of the system obtained by replacing the time-varying Φ with its limiting constant value α_Φ.

**Intuition:** Near an undesired equilibrium, the system behaves approximately like this simpler system. Studying this simpler system makes it possible to determine whether the equilibrium is stable or unstable.

---

### Equation (26) — Jacobian at the undesired equilibrium

$$J = \begin{pmatrix} 0 & I \\ -S & -k_2 I \end{pmatrix}, \quad S := k_1 I + k_3 \alpha_\Phi H(p^*)$$

**What it is:** The linearisation of the system at a "stuck" point.

**Intuition:** To determine if an equilibrium is stable or unstable, you look at the system's behaviour for tiny perturbations around that point. The Jacobian J encodes this. If any eigenvalue of J has a positive real part, the equilibrium is unstable (perturbations grow), meaning the robot will naturally escape.

The matrix S is the key: it combines the goal-attraction stiffness (k₁) with the obstacle curvature effect (k₃ α_Φ H). Whether S has the right properties determines stability.

---

### Equation (27) — Instability condition (restated)

$$\lambda_H^i > \frac{1}{\|p^* - p_d\|}$$

**What it is:** Same as equation (15), derived from the eigenvalue analysis of J.

**Intuition:** If any principal curvature of the obstacle at the stuck point exceeds this threshold, then the Jacobian J has a positive eigenvalue, the equilibrium is unstable, and the robot escapes. This is the formal version of the "balancing on a basketball" intuition.

---

## Summary: Why DAF is Better

1. **Smoother motion** — DAF brakes instead of pushing, avoiding the sudden jolts of APF.
2. **Less aggressive** — Lower peak acceleration for the same task (see Figure 6 in the paper).
3. **Fewer local minima** — APF's repulsive forces can trap the robot between obstacles; DAF's braking doesn't create artificial energy barriers.
4. **Simple to implement** — Only needs distance and direction to the nearest obstacle, plus the robot's own state.
5. **Formally safe** — Mathematical proof that the robot never collides, for any initial condition in the safe set.
6. **Works in any dimension** — The theory holds for 2D, 3D, or higher.

---
---

# DAF Paper — Simulation Ideas for Understanding

Ordered from simple to advanced.

---

## 1. Basic PD Controller (No Obstacles)
- Use only: `u = −k₁(p − pᵈ) − k₂v`
- Launch from various starting positions, observe convergence
- Tune k₁ and k₂ to understand overshoot, oscillation, settling time

## 2. Single Circular Obstacle in 2D
- Add one circle obstacle, implement full DAF controller (Eq. 13)
- Place goal on opposite side so robot must go around
- Tests: γ(d), normal vector η, directional braking term ηη⊤v

## 3. Visualise the γ Function
- Plot γ(z) from Eq. 11 including the cubic blending polynomial φ
- Verify smoothness (C¹) and blow-up as z → 0
- Confirm three-zone logic with ε₁ and ε₂

## 4. DAF vs APF Side-by-Side (Single Obstacle)
- Implement APF controller (Eq. 18) with same gains
- Overlay trajectories from identical initial conditions
- Plot ‖u‖, ‖v‖, d(t) over time (reproduce Figure 6)
- DAF should show lower peak acceleration, smoother paths

## 5. Directional Braking Demonstration
- Case 1: Robot moves parallel to a wall → η⊤v ≈ 0, avoidance term inactive
- Case 2: Robot heads straight at the wall → strong braking
- Proves understanding of why ηη⊤v structure matters

## 6. Energy and Lyapunov Function Plots
- Compute L(p,v) from Eq. 19 and L̇ from Eq. 20
- Verify L is always non-increasing
- This is the safety proof in action

## 7. Multiple Obstacles in 2D (Reproduce Figure 4)
- Several irregularly shaped obstacles (splines or circles/ellipses)
- Multiple initial positions, plot all trajectories
- Tests multi-obstacle distance computation and nearest-obstacle selection

## 8. Undesired Equilibrium (Getting Stuck)
- Place robot, circular obstacle, and goal in a perfect line: (p − pᵈ) = μη(p)
- Initialise with zero velocity at this exact point
- Add tiny perturbation → robot should escape for convex obstacles
- Direct test of Theorem 1, Item 3

## 9. Curvature Condition Exploration
- Obstacle A: small circle (high curvature, satisfies Eq. 15)
- Obstacle B: huge circle / gently curved wall (low curvature)
- Place goal behind each, observe escape behaviour
- Numerically compute eigenvalues of H(p*) and verify Eq. 15

## 10. 3D Environment (Reproduce Figure 5)
- Mix of convex and non-convex obstacles
- Tests n-dimensional distance/normal computations
- Saddle-shaped obstacles should be handled if one principal curvature satisfies Eq. 15

## 11. Parameter Sensitivity Study
- Sweep k₁, k₂, k₃, ε, ε₁, ε₂
- Record: goal reached (yes/no), min distance to obstacles, peak acceleration
- Builds intuition about feasibility conditions (Eqs. 4 and 12)

## 12. Algorithm 1 — Adaptive Parameter Tuning
- Create narrow corridor (two close obstacles, equidistant)
- Projection becomes non-unique → algorithm reduces ε, ε₁, ε₂
- Falls back to pure PD control when dissipative term can't be computed

## 13. LiDAR Simulation
- Replace analytical distance function with simulated range sensor
- Cast rays, find minimum range, estimate η from nearest hit
- Tests robustness to noise and discretisation

---

## Minimum Priority Set

| Priority | Simulation | What it proves |
|----------|-----------|----------------|
| 1 | Single circle, DAF only (#2) | Core controller implementation |
| 2 | DAF vs APF comparison (#4) | Why DAF is better |
| 3 | Directional braking test (#5) | The ηη⊤v mechanism |
| 4 | Energy/Lyapunov plots (#6) | The safety guarantee |
| 5 | Deliberate stuck point + escape (#8) | Theorem 1 and curvature condition |
