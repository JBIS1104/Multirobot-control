import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

def analyze_digraph(A, title_prefix):
    """
    Analyzes a directed adjacency matrix, calculates the In-degree Laplacian,
    and plots both the network topology and its eigenvalues.
    """
    n = A.shape[0]
    
    # 1. Calculate the In-degree Laplacian (L)
    # A[i, j] represents the edge weight FROM node j TO node i.
    # In-degree of node i is the sum of the i-th row.
    in_degrees = np.sum(A, axis=1)
    D = np.diag(in_degrees)
    L = D - A
    
    # 2. Calculate Eigenvalues
    eigenvalues, _ = np.linalg.eig(L)
    
    # Count zero eigenvalues (accounting for minor floating-point inaccuracies)
    zero_eigs = np.sum(np.isclose(np.abs(eigenvalues), 0))
    
    print(f"\n{'='*40}")
    print(f"{title_prefix}")
    print(f"{'='*40}")
    print("Laplacian Matrix L:\n", L)
    print("\nEigenvalues:\n", np.round(eigenvalues, 3))
    print(f"\n=> Number of Zero Eigenvalues: {zero_eigs}")
    
    # 3. Plotting Setup
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # --- Plot A: Graph Topology ---
    # networkx expects A[i,j] to be the edge FROM i TO j, so we pass A.T (Transpose)
    G = nx.from_numpy_array(A.T, create_using=nx.DiGraph) 
    pos = nx.spring_layout(G, seed=42)
    
    nx.draw(G, pos, ax=ax1, with_labels=True, node_color='#4CA1AF', 
            node_size=800, font_weight='bold', font_color='white', 
            arrows=True, arrowsize=25, arrowstyle='-|>')
    ax1.set_title(f"Topology", fontsize=14)
    
    # --- Plot B: Eigenvalues and Geršgorin Disks ---
    ax2.axhline(0, color='black', linewidth=1)
    ax2.axvline(0, color='black', linewidth=1)
    
    # Draw the Geršgorin Disks (Theorem 3.9)
    # For the Laplacian, the disk is centered at L_ii with radius L_ii
    for i in range(n):
        center = L[i, i]
        radius = np.sum(np.abs(L[i, :])) - abs(L[i, i])
        disk = plt.Circle((center, 0), radius, color='blue', alpha=0.15, label='Geršgorin Disk' if i==0 else "")
        ax2.add_patch(disk)
        
    # Plot the Eigenvalues
    ax2.scatter(eigenvalues.real, eigenvalues.imag, color='red', s=100, zorder=5, label='Eigenvalues', edgecolors='black')
    
    ax2.set_title(f"Eigenvalues & Geršgorin Disks", fontsize=14)
    ax2.set_xlabel("Real Part")
    ax2.set_ylabel("Imaginary Part")
    
    # Ensure axes are scaled equally so circles don't look like ovals
    ax2.axis('equal') 
    ax2.grid(True, linestyle='--', alpha=0.6)
    ax2.legend()
    
    plt.suptitle(title_prefix, fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.show()

# ==========================================
# RUN THE SIMULATIONS
# ==========================================

# Scenario 1: Graph WITH a Directed Spanning Tree (Root = Node 0)
# Node 1 listens to Node 0. Node 2 listens to both Node 0 and Node 1.
A_spanning_tree = np.array([
    [0, 0, 0],
    [1, 0, 0], 
    [1, 1, 0]  
], dtype=float)

analyze_digraph(A_spanning_tree, "Scenario 1: Directed Spanning Tree")


# Scenario 2: Graph WITHOUT a Directed Spanning Tree (Disconnected)
# Node 1 listens to Node 0. Node 2 is isolated and listens to NO ONE.
A_disconnected = np.array([
    [0, 0, 0],
    [1, 0, 0], 
    [0, 0, 0]  
], dtype=float)

analyze_digraph(A_disconnected, "Scenario 2: Broken Network (No Spanning Tree)")