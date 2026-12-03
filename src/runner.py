import numpy as np
import os
from tqdm import tqdm
import pandas as pd

import matplotlib.pyplot as plt
from src.graph_generation import getPoints, DelaunayGraph, GabrielGraph
import src.utils as utils
from src.models import optimization_problems
from src.FirefighterGame import FirefighterGame
import gurobipy as gp
from gurobipy import GRB

from src.configurations import *

def make_game(params, seed, graph):
    if "budget_level" in params:
        budget = utils.get_defense_budget(params["budget_level"])
        return FirefighterGame(params["n_points"], seed, params["n_fires"],
                               budget=budget, graph_type=graph)
    return FirefighterGame(params["n_points"], seed, params["n_fires"],
                           params["n_firefighters"], graph_type=graph)


def compute_T(game, params, T_type):
    if "budget_level" in params:
        bounds = utils.get_T_max_CVFG(game.V, game.F, None, game.c, game.B)
    else:
        bounds = utils.get_T_max(params["n_points"], params["n_fires"], params["n_firefighters"])
    return max(1, bounds[T_type])

def variant_columns(variant):
    columns = {}
    for key, value in variant.items():
        # find all the configurations in variants that are a list or a tuple and concatenate the elements using '+'
        if isinstance(value, (list, tuple)):
            if value:
                value = "+".join(value) 
            else:
                value = "none"
        columns[key] = value
    return columns

# solve the game and return in output the values
def run_single(game, model_name, T, variant, time_limit):
    m = game.solve(model_name, T, time_limit=time_limit, **variant)
    return {
        "graph": game.graph_type,
        "time": m.Runtime,
        "status": m.Status,
        "optimal": int(m.Status == GRB.OPTIMAL),
        "feasible": int(m.SolCount > 0),
        "gap": 100 * m.MIPGap if m.SolCount > 0 else float("nan"),
        "obj": m.ObjVal if m.SolCount > 0 else float("nan"),
        "T_opt": game.get_T_opt(),
        "n_burned": len(game.burn) if m.SolCount > 0 else float("nan"),
    }


def run_experiment(name, exp, out_dir="results", time_limit=300):
    """
        run_experiment(name_of_test, experiment_parameters, output_directory, time_limit)
        -> dataframe containing one row per experiment
    """
    
    models = exp["model"] 
    graphs = exp["graphs"]
    
    rows = []
    combinations = list(product(models, exp["T_max"], exp["variants"], exp["params"], exp["seeds"], graphs))

    for model, T_type, variant, params, seed, graph in tqdm(combinations):
        game = make_game(params, seed, graph)
        degree = params["degree"]
        
        # denser graphs
        if degree is not None:
            game.densify(degree)

        T = compute_T(game, params, T_type)

        row = run_single(game, model, T, variant, time_limit)
        
        row.update(params)
        row.update(model=model, seed=seed, T_max=T_type, T=T)
        
        if degree is not None:
            row["degree"] = degree
        else:
            row["degree"] = 5.3
        # row for denser graphs
        row["p_burn"] = 100*row["n_burned"]/params["n_points"]

        # modify the variant column name
        row.update(variant_columns(variant))
        row["variant"] = str(variant)
        
        rows.append(row)

        pd.DataFrame(rows).to_csv(f"{out_dir}/{name}_runs.csv", index=False)

    return pd.DataFrame(rows)


def perform_simple_graphic_test(n_points, seed, type_opt, plot_path, n_fires, n_firefighters, alpha, relax, beta):
    save_path = f"{plot_path}/simple_test_{type_opt}"
    os.makedirs(save_path, exist_ok=True)

    opt = optimization_problems[type_opt]
    
    points = utils.getPoints(n_points, seed)

    T_max = n_points
    T = T_max 

    # given the points generate its Gabriel and Delaunay Graph
    G = GabrielGraph(points)
    D = DelaunayGraph(points)

    # get the F set
    F_G = utils.getF(G, n_fires)
    F_D = utils.getF(D, n_fires)

    V_G = utils.get_V(G)
    V_D = utils.get_V(D)

    c_G, v_G = utils.get_cost_value(V_G, F_G, seed)
    c_D, v_D = utils.get_cost_value(V_D, F_D, seed)

    budget = utils.get_defense_budget(n_firefighters)

    if type_opt == "CFG_improved" or type_opt == "CF1_improved":
        m_G, b_G, d_G = opt(G, T, n_firefighters, F_G, relax, alpha)
        m_D, b_D, d_D = opt(D, T, n_firefighters, F_D, relax, alpha)
    elif type_opt == "CFG" or type_opt == "CF1":
        m_G, b_G, d_G = opt(G, T, n_firefighters, F_G)
        m_D, b_D, d_D = opt(D, T, n_firefighters, F_D) 
    elif type_opt == "CF2":
        m_G, x_G, d_G = opt(G, T, n_firefighters, F_G)
        m_D, x_D, d_D = opt(D, T, n_firefighters, F_D) 
    elif type_opt == "CF2_improved":
        m_G, x_G, d_G = opt(G, T, n_firefighters, F_G, relax, alpha, beta)
        m_D, x_D, d_D = opt(D, T, n_firefighters, F_D, relax, alpha, beta) 
    elif type_opt == "CVFG" or type_opt == "CVF1":
        m_G, b_G, d_G, s_G = opt(G, T, F_G, c_G, v_G, budget)
        m_D, b_D, d_D, s_D = opt(D, T, F_D, c_D, v_D, budget)
    elif type_opt == "CVFG_improved":
        m_G, b_G, d_G, s_G = opt(G, T, F_G, c_G, v_G, budget, alpha, relax)
        m_D, b_D, d_D, s_D = opt(D, T, F_D, c_D, v_D, budget, alpha, relax)
    elif type_opt == "CVF2":
        m_G, x_G, d_G, s_G = opt(G, T, F_G, c_G, v_G, budget)
        m_D, x_D, d_D, s_D = opt(D, T, F_D, c_D, v_D, budget)

    if type_opt == "CFG" or type_opt == "CFG_improved" or type_opt == "CVFG" or type_opt == "CVFG_improved":
        T_opt_G = utils.get_T_opt(b_G, V_G, T)
        T_opt_D = utils.get_T_opt(b_D, V_D, T)
    elif type_opt == "CF1" or type_opt == "CF1_improved" or type_opt == "CVF1":
        T_opt_G = utils.get_T_opt_CF1(b_G, V_G, T)
        T_opt_D = utils.get_T_opt_CF1(b_D, V_D, T)
    elif type_opt == "CF2" or type_opt == "CF2_improved" or type_opt == "CVF2":
        T_opt_G = utils.get_T_opt_CF2(x_G)
        T_opt_D = utils.get_T_opt_CF2(x_D)

    if type_opt == "CF2" or type_opt == "CF2_improved" or type_opt == "CVF2":
        b_G = utils.extract_b_from_x_CF2(x_G, V_G, T, F_G)
        b_D = utils.extract_b_from_x_CF2(x_D, V_D, T, F_D)
    
    if type_opt == "CVFG" or type_opt == "CVFG_improved" or type_opt == "CVF1" or type_opt == "CVF2":
        utils.graph_animation_value_function(f"{save_path}/Gabriel_animation.gif", points, G, V_G, F_G, T_opt_G, b_G, d_G, s_G, c_G, v_G)
        utils.graph_animation_value_function(f"{save_path}/Delaunay_animation.gif", points, D, V_D, F_D, T_opt_D, b_D, d_D, s_D, c_D, v_D)    
    else:
        utils.graph_animation(f"{save_path}/Gabriel_animation.gif", points, G, V_G, F_G, T_opt_G, b_G, d_G)
        utils.graph_animation(f"{save_path}/Delaunay_animation.gif", points, D, V_D, F_D, T_opt_D, b_D, d_D)
    
    fig, ax = plt.subplots(figsize=(8,8))
    if type_opt == "CVFG" or type_opt == "CVFG_improved" or type_opt == "CVF1" or type_opt == "CVF2":
        utils.plot_graph_value_function(ax, G, points, c_G, v_G, {i: s_G[i, T].X for i in V_G}, "Gabriel Graph")
    else:
        utils.plot_graph(ax, G, points, "Gabriel Graph")
    plt.savefig(f"{save_path}/Gabriel.png")

    fig, ax = plt.subplots(figsize=(8,8))
    if type_opt == "CVFG" or type_opt == "CVFG_improved" or type_opt == "CVF1" or type_opt == "CVF2":
        utils.plot_graph_value_function(ax, D, points, c_D, v_D, {i: s_D[i, T].X for i in V_D}, "Delaunay Graph")
    else:
        utils.plot_graph(ax, D, points, "Delaunay Graph")
    plt.savefig(f"{save_path}/Delaunay.png")

    return True