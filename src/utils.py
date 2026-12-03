import numpy as np
import networkx as nx
import matplotlib.animation as animation
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from src.graph_generation import getPoints, DelaunayGraph, GabrielGraph
from src.graph_status import Status
import gurobipy as gp
from gurobipy import GRB	
import csv, os
from csv2pdf import convert
import math
from dataclasses import dataclass

@dataclass
class Val:
    X: float

MAX_COORD = 10
MIN_COORD = 0


def getF(G, f):
    """
        getF(G: Graph, f: number) -> list
        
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

def get_N(i, G):
    return [j for j in G.neighbors(i)]

def get_N_set(B, G):
    neighbors = set()
    for i in B:
        neighbors.update(G.neighbors(i))
    
    return neighbors

def get_V(G):
    return list(G.nodes())

def burnNodes(G, F):
    
    for i in F:
        G.nodes[i]["status"] = Status.BURNING
    
    return G

def setDefenders(G, D):
    
    for i in D:
        G.nodes[i]["status"] = Status.DEFENDED
        
    return G

def get_T_opt(b, V, T):
    for t in range(T + 1):
        finished = True
        for i in V:
            if (round(b[i, t].X) == 1) != (round(b[i, T].X) == 1):
                finished = False   
        if finished:
            return t
    return T

def get_T_opt_CF1(b_hat, V, T):
    for t in range(T + 1):
        finished = True
        for i in V:
            # if you find a time instant t where a vertex is starting burning -> NOT FINISHED
            if round(b_hat[i, t].X) == 1:
                finished = False   
        if finished:
            return t-1
    return T

def get_T_opt_CF2(x):
    last_t = 0
    for (i, j, t), var in x.items():
        if round(var.X) == 1:
            last_t = max(last_t, t)
    return last_t

def extract_b_from_x_CF2(x, V, T, F):
    b = {(i, t): Val(0.0) for i in V for t in range(T + 1)}
    for i in F:
        for t in range(T+1):
            b[i, t].X = 1.0   
    for (i, j, t), var in x.items():
        if round(var.X) == 1:
            for r in range(t, T + 1):
                b[j, r].X = 1.0
    return b

def get_T_max(n, f, d):
    """
        Function to extract the five optimal Tmax to use in the optimization problems
        Reference 3.3
    """
    Tmax_0 = n
    Tmax_1 = n - f
    Tmax_2 = math.ceil(n/d)
    Tmax_3 = math.ceil((n-f)/d)
    Tmax_4 = math.ceil((n-f)/(d+1))

    return [Tmax_0, Tmax_1, Tmax_2, Tmax_3, Tmax_4]

def graph_animation(file_name, points, G, V, F, T, b, d):

    fig, ax = plt.subplots(figsize=(8,8))

    anim = animation.FuncAnimation(
        fig, 
        update_graph_frame, 
        fargs=(ax, points, G, V, F, b, d),
        frames = 2*(T+1), interval = 1000) 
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

def update_graph_frame(frame, ax, points, G, V, F, b, d):
        
    if frame == 0:
        burnNodes(G, F)
        plot_graph(ax, G, points, "t0")
    elif frame % 2 != 0:
        t = round((frame+1)/2)
        D = []
        for i in V:
            if round(d[i, t].X) == 1:
                D.append(i)
        setDefenders(G, D)
        plot_graph(ax, G, points, f"t={t}: set defenders")
    else:
        t = round(frame/2)
        F_prime = []
        for i in V:
            if round(b[i, t].X) == 1:
                F_prime.append(i)
        burnNodes(G, F_prime)
        plot_graph(ax, G, points, f"t={t}: burning nodes")

def calculate_burned_nodes(b, V, T):
    sum = 0
    for i in V:
        if round(b[i, T].X)==1:
            sum += 1
    
    return sum

def results_single_graph_vocabulary(G, V, T, m, b, type_graph): # type_graph: Gabriel or Delaunay
    if m.SolCount > 0:
        T_opt=get_T_opt(b, V, T)
        return {
            f"{type_graph}_Time": m.Runtime,
            f"{type_graph}_Gap": 100*m.MIPGAP,
            f"{type_graph}_Opt": int(m.Status==GRB.OPTIMAL),
            f"{type_graph}_T_opt": T_opt,
            f"{type_graph}_Burn": calculate_burned_nodes(b, V, T_opt)
        }
    else:
        return {
            f"{type_graph}_Time": m.Runtime,
            f"{type_graph}_Gap": np.nan,
            f"{type_graph}_Opt": 0,
            f"{type_graph}_T_opt": np.nan,
            f"{type_graph}_Burn": np.nan,
        }

def results_single_graph_vocabulary_other_tests(G, m, type_graph): # type_graph: Gabriel or Delaunay
    return {
        f"{type_graph}_Time": m.Runtime,
        f"{type_graph}_Gap": 100*m.MIPGAP,
        f"{type_graph}_Opt": int(m.Status==GRB.OPTIMAL)
    }

def compute_mean_graph_vocabulary(info, N_test, type_graph):
    sums = {key:0.0 for key in info[0]}
    # check not nan
    for i in range(N_test):
        for key in info[0]:
            sums[key] += info[i][key]

    for key in sums:
        if key != f"{type_graph}_Opt" and key != "{type_graph}_Feas":
            sums[key] = sums[key]/N_test

    return sums

def test_information_vocabulary(nodes, n_fires, n_firefighters, info_G, info_D):
    general_info = {
        "Nodes": nodes,
        "Fires": n_fires,
        "Firefighters": n_firefighters
    }

    return general_info | info_G | info_D

def test_2_information_vocabulary(n_T_max, nodes, T_value, info_G, info_D):
    general_info = {
        "T_max_type": n_T_max,
        "T": T_value,
    }

    return general_info | info_G | info_D

def test_3_information_vocabulary(relaxation, info_G, info_D):
    general_info = {
        "Relaxation": relaxation
    }

    return general_info | info_G | info_D

def test_4_information_vocabulary(preproccesing, defense, other_constraints, info_G, info_D):
    general_info = {
        "Preprocessing": preproccesing,
        "Defense": defense,
        "Other": ", ".join(other_constraints)
    }

    return general_info | info_G | info_D

def append_to_csv(info, path):
    info["Gabriel_Time"] = format(info["Gabriel_Time"], ".4f")
    info["Delaunay_Time"] = format(info["Delaunay_Time"], ".4f")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    write_header = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(info.keys()))
        if write_header:
            w.writeheader()
        w.writerow(info)

def from_csv_to_pdf(path_src, path_dst):
    convert(path_src, path_dst)

def preprocessing_b(game, T, b):
    """
        Take the dict of distances between all the nodes in G and the ones in the set F
        For each node assign b[i, t].ub=0 for t<min_{j in F}(dist(i,j), T+1)
        T+1 because time goes from 0 to T
    """
    distances = game.dist_F
    V = game.V
    for i in V:
        for t in range(min(distances[i], T + 1)):
            b[i, t].ub = 0
    return b


########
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

    for i in F:
        for k in N[i]:
            x[k, i, 1].ub = 0

    for i in (set(V)-set(F)):
        for j in N[i]:
            x[i, j, 1].ub = 0
        for k in (set(N[i])-set(F)):
            x[k, i, 1].ub = 0

    for i in F:
        for k in N[i]:
            for t in range(2, T+1):
                x[k, i, t].ub = 0
                x[i, k, t].ub = 0

    distances = game.dist_F
    for i in V:
        for j in N[i]:
            for t in range(2, min(distances[i]+1, T+1)):
                x[i, j, t].ub = 0
            for t in range(2, min(distances[i], T+1)):
                x[j, i, t].ub = 0
    return x

##########

def preprocessing_x(G, V, F, T, x):
    for i in F:
        for k in get_N(i, G):
            x[k, i, 1].ub = 0

    for i in (set(V)-set(F)):
        for j in get_N(i, G):
            x[i, j, 1].ub = 0
        for k in (set(get_N(i, G))-set(F)):
            x[k, i, 1].ub = 0

    for i in F:
        for k in get_N(i, G):
            for t in range(2, T+1):
                x[k, i, t].ub = 0
                x[i, k, t].ub = 0

    distances = dict(nx.multi_source_dijkstra_path_length(G, F))
    for i in V:
        for j in get_N(i, G):
            for t in range(2, min(distances[i]+1, T+1)):
                x[i, j, t].ub = 0
            for t in range(2, min(distances[i], T+1)):
                x[j, i, t].ub = 0
    return x

def get_cost_value(V, F, seed):
    c = {i:0 for i in V}
    v = {i:0 for i in V}
    np.random.seed(seed)

    for i in V:
        if i not in F:
            c[i] = np.random.uniform(5, 25)
            v[i] = np.random.uniform(0.5*c[i], 1.5*c[i])
    
    return c, v

def get_defense_budget(n_firefighters):
    return 25*(n_firefighters+1)/2

def graph_animation_value_function(file_name, points, G, V, F, T, b, d, s, c, v):

    fig, ax = plt.subplots(figsize=(8,8))

    anim = animation.FuncAnimation(
        fig, 
        update_graph_frame_value_function, 
        fargs=(ax, points, G, V, F, b, d, s, c, v),
        frames = 2*(T+1), interval = 1000) 
    anim.save(file_name, writer="pillow", fps=1) 

    plt.close(fig)

def update_graph_frame_value_function(frame, ax, points, G, V, F, b, d, s, c, v):

    if frame == 0:
        burnNodes(G, F)
        s_0 = {i: s[i, 0].X for i in V}
        plot_graph_value_function(ax, G, points, c, v, s_0, "t0")
    elif frame % 2 != 0:
        t = round((frame+1)/2)
        D = []
        for i in V:
            if round(d[i, t].X) == 1 and G.nodes[i]["status"] != Status.BURNING:
                D.append(i)
        setDefenders(G, D)
        s_t = {i: s[i, t].X for i in V}
        plot_graph_value_function(ax, G, points, c, v, s_t, f"t={t}: set defenders")
    else:
        t = round(frame/2)
        F_prime = []
        for i in V:
            if round(b[i, t].X) == 1:
                F_prime.append(i)
        burnNodes(G, F_prime)
        s_t = {i: s[i, t].X for i in V}
        plot_graph_value_function(ax, G, points, c, v, s_t, f"t={t}: burning nodes")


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
            s_frac = s[i]/c[i] if c[i] > 0 else 0
            if s_frac > 0:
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

def solution_existance(m):
    if m.SolCount == 0:
        return False
    
    return True

