---
name: notebook_style
description: Billy's Jupyter notebook formatting conventions — use this as the template for all future notebooks
type: reference
---

# Jupyter Notebook Style Guide

Derived from Billy's existing notebooks (e.g. Chapter3_Agreement_Protocol_Clean.ipynb).

## Structure & Flow

1. **Title cell** (markdown): `# Title` with `### Source reference` and a one-line description
2. **Imports cell** (code): all imports grouped at top, end with `plt.rcParams['figure.dpi'] = 110` and `print('Libraries loaded')`
3. **Section pattern** (repeat for each topic):
   - `---` horizontal rule to separate sections
   - Markdown cell: section heading (`##` or `###`), definition/theorem/equation in LaTeX, then a `>` blockquote with intuition
   - Code cell: numerical demo + visualisation
4. **Summary table** (markdown): final cell with a markdown table summarising all results

## Markdown Cells

- **Headings**: `#` for notebook title, `##` for major sections, `###` for subsections (definitions, theorems, propositions)
- **Dividers**: `---` before every new section
- **Blockquotes**: use `>` for key insights — lead with a label like `> Intuition:`, `> Key fact:`, or `> Bottom line:`
- **Inline math**: `$...$` for variables and short expressions
- **Display math**: `$$...$$` for full equations and theorems
- **Tables**: standard markdown pipe tables for summaries
- **References**: cite definitions/theorems/equations by number (e.g. "Equation 13", "Theorem 1")

## Code Cells

- **Imports**: numpy as np, matplotlib.pyplot as plt, scipy.integrate.odeint or solve_ivp, plus any domain-specific libraries
- **Comments**: inline narrative comments explaining what each block does, reference equations (e.g. `# Eq. 13: DAF controller`)
- **Print statements**: show key numerical results at the end of cells for verification
- **Animations**: use `FuncAnimation` + `HTML(ani.to_jshtml())` when showing time evolution

## Plotting Style

- **Colours** (in order): `tab:blue`, `tab:orange`, `tab:green`, `tab:red`, `tab:purple`, `tab:brown`
- **Figure size**: `figsize=(12, 4)` for side-by-side, `figsize=(13, 6)` for 2-panel, `figsize=(14, 8)` for multi-panel, `figsize=(7, 7)` for single square
- **Grid**: `ax.grid(True, alpha=0.3)` or `ax.grid(alpha=0.3)`
- **Suptitle**: `plt.suptitle('Title', fontsize=13, fontweight='bold')`
- **Subplot titles**: `ax.set_title('...', fontsize=11)` or `fontsize=12`
- **Legends**: `ax.legend(fontsize=8)` for crowded plots
- **Markers**: circles for initial positions (`s=80, edgecolors='black'`), `X` markers for final positions (`s=160, marker='X'`), stars for special points (`marker='*', s=350-400, color='gold', edgecolors='black'`)
- **Trajectories**: dashed with low alpha for paths (`linestyle='--', alpha=0.35`)
- **Reference lines**: `axhline` with `ls='--'` and black colour for means/targets
- **Log scale**: `ax.semilogy(...)` for convergence/decay plots
- **Aspect ratio**: `ax.set_aspect('equal')` for 2D spatial plots
- **Layout**: always end with `plt.tight_layout()` then `plt.show()`
