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
    # build the game depending on its type: CF vs CVF
    if "budget_level" in params:
        budget = utils.get_defense_budget(params["budget_level"])
        return FirefighterGame(params["n_points"], seed, params["n_fires"], budget=budget, graph_type=graph)
    
    return FirefighterGame(params["n_points"], seed, params["n_fires"], params["n_firefighters"], graph_type=graph)


def compute_T(game, params, T_type):
    # as make_game, compute T based on the type of game
    if "budget_level" in params:
        T = utils.get_T_max_CVFG(game.V, game.F, None, game.c, game.B)
    else:
        T = utils.get_T_max(params["n_points"], params["n_fires"], params["n_firefighters"])
    
    assert T[T_type] > 0, f"selected T: {T[T_type]} is not feasible"

    return T[T_type]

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
def run_single(game, model_name, T, variant, time_limit=300):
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
        "vars": m.NumVars,
        "constraints":  m.NumConstrs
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

# graphic test to understand the correct behavior of the models directly oin small graphs
def run_graphic_test(name, exp, out_dir="figures"):
    models = exp["model"] 
    graphs = exp["graphs"]
    
    combinations = list(product(models, exp["T_max"], exp["variants"], exp["params"], exp["seeds"], graphs))

    for model, T_type, variant, params, seed, graph in tqdm(combinations):
        game = make_game(params, seed, graph)
        degree = params["degree"]
        
        # denser graphs
        if degree is not None:
            game.densify(degree)

        T = compute_T(game, params, T_type)      
        run_single(game, model, T, variant)

        plot_dir = f"{out_dir}/{model}"
        os.makedirs(plot_dir, exist_ok=True)
        file_name = f"{plot_dir}/{graph}.gif"

        utils.graph_animation(game, file_name)

# simple images of delaunay vs gabriel
def generate_sample_graph(graph_type, plot_dir):
    game = FirefighterGame(graph_type=graph_type)
    os.makedirs(plot_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8,8))
    ax = utils.plot_graph(ax, game.G, game.points, f"{graph_type} graph")
    file_name = f"{plot_dir}/{graph_type}.png"
    fig.savefig(file_name)

LABELS = {
    "model_1": "CF base (Develin & Hartke)",
    "model_2": "Ramos et al. (2020)",
    "model_3": "CFG best (2026)",
    "model_4": "CF1 best (2026)",
    "model_5": "CF2 best (2026)",
    "model_1_V": "CVFG base",
    "model_2_V": "CVFG best",
    "model_3_V": "CVF1 best",
    "model_4_V": "CVF2 best",
}

# plot function for the scalability analysis
def plot_metric(results, column, ylabel, path, log=False):
    fig, ax = plt.subplots(figsize=(8, 5))

    for name, df in results.items():
        data = df.groupby("n_points")[column].mean()
        ax.plot(data.index, data.values, marker="o", label=LABELS.get(name, name))
    if log:
        ax.set_yscale("log")

    ax.set_xticks(sorted(next(iter(results.values()))["n_points"].unique()))
    ax.set_xlabel("number of nodes")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)