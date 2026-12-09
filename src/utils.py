import numpy as np
import networkx as nx
import csv, os
import math
from dataclasses import dataclass

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import matplotlib.cm as cm

from src.graph_generation import getPoints, DelaunayGraph, GabrielGraph
from src.graph_status import Status

@dataclass
class Val:
    X: float

MAX_COORD = 10
MIN_COORD = 0


def getF(G, f):
    """
        Given a graph and the number of initially burning nodes, compute the average degree of the nodes
        and create an ordered list depending on the distance of the degree with respect to the average.
        Then, the first f nodes are picked and returned
    """
    degrees = dict(G.degree())
    avg_degree = sum(degrees.values())/len(degrees)

    sorted_nodes = sorted(
        G.nodes(),
        key=lambda v: (abs(degrees[v]-avg_degree), v)
    )
    
    return sorted_nodes[:f]

def get_N_set(B, G):
    # compute the set of neighbors of a set of nodes
    neighbors = set()
    for i in B:
        neighbors.update(G.neighbors(i))
    
    return neighbors

def get_V(G):
    return list(G.nodes())

# function for updating the status of burning nodes
def burnNodes(G, F):
    for i in F:
        G.nodes[i]["status"] = Status.BURNING
    
    return G

# function for updating the status of defended nodes
def setDefenders(G, D):
    for i in D:
        G.nodes[i]["status"] = Status.DEFENDED
        
    return G

# Function to extract the five optimal Tmax to use in the optimization problems Reference 3.3
def get_T_max(n, f, d):
    Tmax_0 = n
    Tmax_1 = n - f
    Tmax_2 = math.ceil(n/d)
    Tmax_3 = math.ceil((n-f)/d)
    Tmax_4 = math.ceil((n-f)/(d+1))

    return [Tmax_0, Tmax_1, Tmax_2, Tmax_3, Tmax_4]

def graph_animation(game, file_name):

    G = game.G.copy()
    T_end = game.get_T_opt()

    fig, ax = plt.subplots(figsize=(8,8))

    # choose update depending of CF vs CV
    update = update_graph_frame if game.B is None else update_graph_frame_value_function

    anim = animation.FuncAnimation(
        fig, 
        update, 
        fargs=(ax, game, G),
        frames = (2*T_end)+1, interval = 1000) 
    anim.save(file_name, writer="pillow", fps=1) 

    plt.close(fig)


def plot_graph(ax, G, points, title):

    ax.clear()

    ax.set_xlim(MIN_COORD, MAX_COORD)
    ax.set_ylim(MIN_COORD, MAX_COORD)

    ax.set_xticks(np.arange(MIN_COORD, MAX_COORD+1, 1))
    ax.set_yticks(np.arange(MIN_COORD, MAX_COORD+1, 1))

    ax.grid(True, linestyle="--", linewidth=0.5)

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_title(title)

    ax.set_aspect("equal")

    n_points = len(points)

    keys = np.zeros(n_points).astype(int)
    for i in range(n_points):
        keys[i] = i
    
    pos = dict(zip(keys, points))

    nx.draw_networkx_edges(
        G,
        pos=pos,
        ax=ax,
        edge_color='g',
        width=1.5
    )

    for i in range(n_points):
        
        color = 'black'
        
        if G.nodes[i]['status'].value == 'defended':
            color = 'darkblue'
        elif G.nodes[i]['status'].value == 'burning':
            color = 'red'  
        
        ax.scatter(
            points[i, 0],
            points[i, 1],
            c=color
        )


    for i, (x, y) in enumerate(points):
        ax.text(
            x+0.1,
            y-0.2,
            str(i),
            fontsize=10,
            color='black'
        )

# support function fort the animation
def update_graph_frame(frame, ax, game, G):
    
    if frame == 0:
        burnNodes(G, game.F)
        title = "t0"
    elif frame % 2 != 0:
        t = round((frame+1)/2)
        D = [i for i,t_star in game.defense.items() if t==t_star and G.nodes[i]["status"] != Status.BURNING]
        setDefenders(G, D)
        title = f"t={t}: set defenders"
    else:
        t = round(frame/2)
        F_prime = [i for i,t_star in game.burn.items() if t==t_star]
        burnNodes(G, F_prime)
        title = f"t={t}: burning nodes"

    plot_graph(ax, G, game.points, title)

def preprocessing_CFG(game, T, b):
    """
        Take the dict of distances between all the nodes in G and the ones in the set F
        For each node assign b[i, t].ub=0 for t<min_{j in F}(dist(i,j), T+1)
        T+1 because time goes from 0 to T
    """
    distances = game.dist_F
    for i in game.V:
        for t in range(min(distances[i], T + 1)):
            b[i, t].ub = 0
    return b


def preprocessing_CF2(game, T, x):
    V = game.V
    F = game.F
    N = game.N

    # 1) t=1 => x(k, i, 1) = 0 for i in F, k in N(i)
    for i in F:
        for k in N[i]:
            x[k, i, 1].ub = 0

    # 2) t=1 => x(i, j, 1) = 0 for j in N(i) and x(k, i, 1) = 0 for k in N(i)\F
    for i in (set(V)-set(F)):
        for j in N[i]:
            x[i, j, 1].ub = 0
        for k in (set(N[i])-set(F)):
            x[k, i, 1].ub = 0

    # 3) t>=2 => fire cannot spread out or into vertices in F:
    #            x(k, i, t) = x(i, k, t) = 0 for i in F, k in N(i), 2 <= t <= T
    for i in F:
        for k in N[i]:
            for t in range(2, T+1):
                x[k, i, t].ub = 0
                x[i, k, t].ub = 0

    # 4) t>=2 => a fire cannot spread from a vertex i at time t if its dist(i, F) to the closest fire is >= t
    #            x(i, j, t) = 0 for i in V, j in N(i), 2<=t<=dist(i, F)
    # 5) t>=2 => a fire cannot spread into a vertex at time t if its distance to the closest fire is strictly greater than t:
    #            x(j, i, t) = 0 for i in V, j in N(i), 2<=t<dist(i, F)
    distances = game.dist_F
    for i in V:
        for j in N[i]:
            # add check on dist and T
            for t in range(2, min(distances[i]+1, T+1)):
                x[i, j, t].ub = 0
            for t in range(2, min(distances[i], T+1)):
                x[j, i, t].ub = 0
    return x

def get_cost_value(V, F, seed):
    # costs draw randomly in [5,25], ref 4.5
    # values draw randomly in [0.5c_i, 1.5c_i]
    c = {i:0 for i in V}
    v = {i:0 for i in V}
    np.random.seed(seed)

    for i in V:
        if i not in F:
            c[i] = np.random.uniform(5, 25)
            v[i] = np.random.uniform(0.5*c[i], 1.5*c[i])
    
    return c, v

def get_defense_budget(n_firefighters):
    # ref 4.5 B=25*(d+1)/2
    return 25*(n_firefighters+1)/2

def update_graph_frame_value_function(frame, ax, game, G):
    if frame == 0:
        t = 0
        burnNodes(G, game.F)
        title = "t=0"
    elif frame % 2 != 0:
        t = round((frame+1)/2)
        D = [i for i, t_star in game.defense.items() if t_star == t and G.nodes[i]["status"] != Status.BURNING]
        setDefenders(G, D)
        title = f"t={t}: set defenders"
    else:
        t = round(frame/2)
        F_prime = [i for i, t_star in game.burn.items() if t_star == t]
        burnNodes(G, F_prime)
        title = f"t={t}: burning nodes"

    s_t = {i: game.spent.get((i, t), 0.0) for i in game.V}
    plot_graph_value_function(ax, G, game.points, game.c, game.v, s_t, title)

def plot_graph_value_function(ax, G, points, c, v, s, title):

    ax.clear()

    ax.set_xlim(MIN_COORD, MAX_COORD)
    ax.set_ylim(MIN_COORD, MAX_COORD)

    ax.set_xticks(np.arange(MIN_COORD, MAX_COORD+1, 1))
    ax.set_yticks(np.arange(MIN_COORD, MAX_COORD+1, 1))

    ax.grid(True, linestyle="--", linewidth=0.5)

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_title(title)

    ax.set_aspect("equal")

    n_points = len(points)

    keys = np.zeros(n_points).astype(int)
    for i in range(n_points):
        keys[i] = i
    
    pos = dict(zip(keys, points))

    nx.draw_networkx_edges(
        G,
        pos=pos,
        ax=ax,
        edge_color='g',
        width=1.5
    )

    for i in range(n_points):
        
        color = 'black'
        
        if G.nodes[i]['status'].value == 'defended':
            color = 'darkblue'
        elif G.nodes[i]['status'].value == 'burning':
            color = 'red' 
        else:
            # s[i]: cost spend on the defense of a node
            # c[i]: total cost of a node
            if c[i] > 0:
                s_frac = s[i]/c[i]  
            else:
                s_frac = 0
            if s_frac > 0:
                # 0.8 as the max is very similar to darkblue used in the total defended nodes
                color = cm.Blues(0.2+0.6*min(s_frac, 1)) 
        
        ax.scatter(
            points[i, 0],
            points[i, 1],
            color=color
        )


    for i, (x, y) in enumerate(points):
        ax.text(
            x+0.1,
            y-0.2,
            str(i),
            fontsize=10,
            color='black'
        )
        ax.text(
            x, 
            y+0.2, 
            f"c={c[i]:.0f} v={v[i]:.0f}", 
            fontsize=10
        )

def get_largest_k(c, B, n_points, f, T):
    # ref 4.2
    c_sorted = dict(sorted(c.items(), key=lambda item: item[1]))
    c_sorted_values = list(c_sorted.values())
    c_gamma = {i: c_sorted_values[i-1] for i in range(1, len(c_sorted)+1)}

    k = np.zeros(T+1, dtype=int)

    for t in range(T+1):
        # < so the cycle ends with k[t]=n-f
        while k[t] < n_points - f:
            if sum(c_gamma[r+f] for r in range(1, k[t]+2)) > t*B:
                break
            k[t] += 1
            
    return k            

def get_largest_r(c, B, n_points):
    # useful for T_4, ref 4.2
    c_sorted = dict(sorted(c.items(), key=lambda item: item[1], reverse=True))
    c_sorted_values = list(c_sorted.values())
    c_sigma = {i: c_sorted_values[i-1] for i in range(1, len(c_sorted)+1)}

    r = 1

    # < so the cycle ends with s(um(c_gamma)_k=1^r)=B
    while sum(c_sigma[k] for k in range(1, r+1)) <= B:
        if r == n_points:
            return r
        r += 1

    return r-1

def get_largest_t(c, B, n_points, f):
    # useful for T_5, ref 4.2
    c_sorted = dict(sorted(c.items(), key=lambda item: item[1]))
    c_sorted_values = list(c_sorted.values())
    c_gamma = {i: c_sorted_values[i-1] for i in range(1, len(c_sorted)+1)}

    t_best = n_points

    for t in range(1, n_points-f+1):
        if sum(c_gamma[r] for r in range(t+f+1, n_points+1)) <= t*B:
            if t < t_best:
                t_best = t
            
    return t_best

def get_T_max_CVFG(V, F, d, c, B):
    """
        Function to extract the five optimal Tmax to use in the optimization problems
        Reference 4.3
    """
    n = len(V)
    f = len(F)
    r = get_largest_r(c, B, len(V))

    Tmax_c0 = n
    Tmax_c1 = n - f
    Tmax_c2 = math.ceil(sum(c[i]/B for i in V))
    Tmax_c3 = math.ceil(sum(c[i]/(B+min(c[j] for j in set(V)-set(F))) for i in V))
    Tmax_c4 = math.ceil((n-f)/(r+1))
    Tmax_c5 = math.ceil(get_largest_t(c, B, len(V), f))

    return [Tmax_c0, Tmax_c1, Tmax_c2, Tmax_c3, Tmax_c4, Tmax_c5]

def add_density_graph(G, points, target_degree, seed):
    rng = np.random.default_rng(seed)

    n = G.number_of_nodes()
    target_edges = round(target_degree*n/2)        # grado medio = 2|E|/n
    n_to_add = target_edges - G.number_of_edges()

    # find the missing edges between nodes
    missing_edges = []
    probabilities = []
    sum_prob = 0
    for i in range(n):
        for j in range(i+1, n):
            if not G.has_edge(i, j):
                missing_edges.append((i, j))
                length = np.linalg.norm(points[i] - points[j])
                probabilities.append(1/length)
                sum_prob += 1/length

    # normalization of probability
    probabilities = np.array(probabilities)
    probabilities /= sum_prob
    chosen = rng.choice(len(missing_edges), size=n_to_add, replace=False, p=probabilities)

    G_dense = G.copy()
    G_dense.add_edges_from(missing_edges[k] for k in chosen)
    return G_dense
