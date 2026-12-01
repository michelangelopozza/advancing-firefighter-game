import numpy as np
import os
from tqdm import tqdm
import pandas as pd

import matplotlib.pyplot as plt
from src.graph_generation import getPoints, DelaunayGraph, GabrielGraph
import src.utils as utils
from src.models import optimization_problems, relax_availables, CFG, CFG_improved
from src.FirefighterGame import FirefighterGame
import gurobipy as gp
from gurobipy import GRB

from src.configurations import *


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
        game = FirefighterGame(params["n_points"], seed, params["n_fires"], params["n_firefighters"], graph_type=graph)
        degree = params["degree"]
        
        # denser graphs
        if degree is not None:
            game.densify(degree)

        T = utils.get_T_max(params["n_points"], params["n_fires"], params["n_firefighters"])[T_type]

        row = run_single(game, model, T, variant, time_limit)
        
        row.update(params)
        row.update(model=model, seed=seed, T_max=T_type, T=T)
        
        row["degree"] = game.degree
        # row for denser graphs
        row["p_burn"] = 100*row["n_burned"]/params["n_points"]

        # modify the variant column name
        row.update(variant_columns(variant))
        row["variant"] = str(variant)
        
        rows.append(row)

        pd.DataFrame(rows).to_csv(f"{out_dir}/{name}_runs.csv", index=False)

    return pd.DataFrame(rows)




















































def run_test(test_name, config, path):
    opt_name = config["opt_name"]
    opt = optimization_problems[opt_name]

    file_name = f"{path}/{test_name}"

    csv_path = f"{file_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    
    problem_variants = config["problem_variants"]
    parameters_simulation = config["problem_parameters"]
    for info in tqdm(problem_variants):
        
        relaxation = info["relaxation"] # various relaxations

        preprocessing = info["preprocessing"]
        alpha = info["alpha"]
        defense = info["defense"]
        other_constraints = info["other_constraints"]
        n_T_max = info["T_max"]

        if test_name != "test_1":
            info_G = []
            info_D = []
        
        T_values = []

        for params in parameters_simulation:
            n_points = params["n_points"]
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            print(params)

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            
            # using T_max_4
            T_max = T_max_all[n_T_max]

            T_values.append(T_max)

            if test_name == "test_1":
                info_G = []
                info_D = []
            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())

                if opt_name == "CFG_improved":
                    m_G, b_G, d_G = opt(G, T, n_firefighters, F_G, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)
                    m_D, b_D, d_D = opt(D, T, n_firefighters, F_D, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)

                    solution_existance_G = utils.solution_existance(m_G)
                    solution_existance_D = utils.solution_existance(m_D)

                elif opt_name == "CF1_improved":
                    m_G, b_hat_G, d_hat_G = opt(G, T, n_firefighters, F_G, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)
                    m_D, b_hat_D, d_hat_D = opt(D, T, n_firefighters, F_D, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)

                elif opt_name == "CF2_improved":
                    m_G, x_G, d_G = opt(G, T, n_firefighters, F_G, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)
                    m_D, x_D, d_D = opt(D, T, n_firefighters, F_D, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)

                if test_name == "test_1":
                    info_G.append(utils.results_single_graph_vocabulary(G, V_G, T, m_G, b_G, "Gabriel"))
                    info_D.append(utils.results_single_graph_vocabulary(D, V_D, T, m_D, b_D, "Delaunay"))
                else:
                    info_G.append(utils.results_single_graph_vocabulary_other_tests(G, m_G, "Gabriel"))
                    info_D.append(utils.results_single_graph_vocabulary_other_tests(D, m_D, "Delaunay"))

            if test_name == "test_1":
                total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(SEEDS), "Gabriel")
                total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(SEEDS), "Delaunay")
                info_total = utils.test_information_vocabulary(n_points, n_fires, n_firefighters, total_info_G, total_info_D)
                utils.append_to_csv(info_total, f"{file_name}.csv")


        if test_name != "test_1":
            total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(parameters_simulation)*len(SEEDS), "Gabriel")
            total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(parameters_simulation)*len(SEEDS), "Delaunay")
            if test_name == "test_2":
                info_total = utils.test_2_information_vocabulary(n_T_max, n_points, np.mean(T_values), total_info_G, total_info_D)    
            elif test_name == "test_3":
                info_total = utils.test_3_information_vocabulary(relaxation, total_info_G, total_info_D)
            else:
                info_total = utils.test_4_information_vocabulary(preprocessing, defense, other_constraints, total_info_G, total_info_D)

            utils.append_to_csv(info_total, f"{file_name}.csv")

    utils.from_csv_to_pdf(f"{file_name}.csv", f"{file_name}.pdf")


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






""" Classical Firefighter formulation """
test_name = "test_1"
def test_1():
    for idx, config in enumerate(CONFIGURATIONS):
        
        # Number of generated points on the graph
        n_points = config["n_points"]
        # Max T in the classical formulation corresponds to the number of points
        T_max = n_points

        n_firefighters = config["n_firefighters"]
        n_fires = config["n_fires"]

        info_G = []
        info_D = []

        for i, seed in enumerate(SEEDS):
            # generate n_points random points in the plane [0,10]^2 as described in the data generation part
            points = getPoints(n_points, seed)

            T = T_max 

            # given the points generate its Gabriel and Delaunay Graph
            G = GabrielGraph(points)
            D = DelaunayGraph(points)

            # get the F set
            F_G = utils.getF(G, n_fires)
            F_D = utils.getF(D, n_fires)

            V_G = list(G.nodes())
            V_D = list(D.nodes())

            m_G, b_G, d_G = CFG(G, T, n_firefighters, F_G)
            m_D, b_D, d_D = CFG(D, T, n_firefighters, F_D)

            T_opt_G = utils.get_T_opt(b_G, V_G, T)

            #graph_animation(f"{PLOT_PATH}/Gabriel_IP1.gif", points, G, V_G, F_G, T_opt_G, b_G, d_G)

            T_opt_D = utils.get_T_opt(b_D, V_D, T)

            #graph_animation(f"{PLOT_PATH}/Delaunay_IP1.gif", points, D, V_D, F_D, T_opt_D, b_D, d_D)

            info_G.append(utils.results_single_graph_vocabulary(G, V_G, T, m_G, b_G, d_G, "Gabriel"))
            info_D.append(utils.results_single_graph_vocabulary(D, V_D, T, m_D, b_D, d_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, N_SIM, "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, N_SIM, "Delaunay")

        info = utils.test_information_vocabulary(n_points, n_fires, n_firefighters, total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")

def test_2():
    test_name = "test_2"

    csv_path = f"{RESULTS_PATH}/{test_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    for config in tqdm(config_test_2):
        
        # Number of generated points on the graph
        n_points = config["n_points"]
        n_T_max = config["T_max"]

        info_G = []
        info_D = []
        T_values = []

        for params in params_test_2:
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            T_max = T_max_all[n_T_max]

            T_values.append(T_max)


            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())


                m_G, b_G, d_G = CFG(G, T, n_firefighters, F_G)
                m_D, b_D, d_D = CFG(D, T, n_firefighters, F_D)

                T_opt_G = utils.get_T_opt(b_G, V_G, T)
                T_opt_D = utils.get_T_opt(b_D, V_D, T)


                info_G.append(utils.results_single_graph_vocabulary_other_tests(G, V_G, T, m_G, b_G, d_G, "Gabriel"))
                info_D.append(utils.results_single_graph_vocabulary_other_tests(D, V_D, T, m_D, b_D, d_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(params_test_2)*len(SEEDS), "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(params_test_2)*len(SEEDS), "Delaunay")

        info = utils.test_2_information_vocabulary(n_T_max, n_points, np.mean(T_values), total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")

def test_3():
    test_name = "test_3"

    csv_path = f"{RESULTS_PATH}/{test_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    for config in tqdm(config_test_3):
        
        relaxation = config

        info_G = []
        info_D = []

        for params in params_test_3:
            n_points = params["n_points"]
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            
            # using T_max_4
            T_max = T_max_all[-1]


            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())

                m_G, b_G, d_G = CFG_improved(G, T, n_firefighters, F_G, relaxation)
                m_D, b_D, d_D = CFG_improved(D, T, n_firefighters, F_D, relaxation)

                T_opt_G = utils.get_T_opt(b_G, V_G, T)
                T_opt_D = utils.get_T_opt(b_D, V_D, T)

                info_G.append(utils.results_single_graph_vocabulary_other_tests(G, V_G, T, m_G, b_G, d_G, "Gabriel"))
                info_D.append(utils.results_single_graph_vocabulary_other_tests(D, V_D, T, m_D, b_D, d_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(params_test_3)*len(SEEDS), "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(params_test_3)*len(SEEDS), "Delaunay")

        info = utils.test_3_information_vocabulary(relaxation, total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")

def test_4():
    test_name = "test_4"

    csv_path = f"{RESULTS_PATH}/{test_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    for config in tqdm(config_test_4):
        
        relaxation = "defense"

        preprocessing = config["preprocessing"]
        alpha = config["alpha"]
        defense = config["defense"]
        other_constraints = config["other_constraints"]

        info_G = []
        info_D = []

        for params in params_test_4:
            n_points = params["n_points"]
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            
            # using T_max_4
            T_max = T_max_all[-1]


            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())

                m_G, b_G, d_G = CFG_improved(G, T, n_firefighters, F_G, relaxation, alpha, preprocessing, defense, other_constraints)
                m_D, b_D, d_D = CFG_improved(D, T, n_firefighters, F_D, relaxation, alpha, preprocessing, defense, other_constraints)

                T_opt_G = utils.get_T_opt(b_G, V_G, T)
                T_opt_D = utils.get_T_opt(b_D, V_D, T)

                info_G.append(utils.results_single_graph_vocabulary_other_tests(G, V_G, T, m_G, b_G, d_G, "Gabriel"))
                info_D.append(utils.results_single_graph_vocabulary_other_tests(D, V_D, T, m_D, b_D, d_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(params_test_4)*len(SEEDS), "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(params_test_4)*len(SEEDS), "Delaunay")

        info = utils.test_4_information_vocabulary(preprocessing, defense, other_constraints, total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")

def test_5():
    test_name = "test_5"
    opt = optimization_problems["CF1_improved"]

    csv_path = f"{RESULTS_PATH}/{test_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    for config in tqdm(config_test_5):
        
        relaxation = "defense"

        preprocessing = config["preprocessing"]
        alpha = config["alpha"]
        defense = config["defense"]
        other_constraints = config["other_constraints"]

        info_G = []
        info_D = []

        for params in params_test_5:
            n_points = params["n_points"]
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            
            # using T_max_4
            T_max = T_max_all[-1]


            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())

                m_G, b_hat_G, d_hat_G = opt(G, T, n_firefighters, F_G, relaxation, alpha, preprocessing, defense, other_constraints)
                m_D, b_hat_D, d_hat_D = opt(D, T, n_firefighters, F_D, relaxation, alpha, preprocessing, defense, other_constraints)

                T_opt_G = utils.get_T_opt_CF1(b_hat_G, V_G, T)
                T_opt_D = utils.get_T_opt_CF1(b_hat_D, V_D, T)

                info_G.append(utils.results_single_graph_vocabulary_other_tests(G, V_G, T, m_G, b_hat_G, d_hat_G, "Gabriel"))
                info_D.append(utils.results_single_graph_vocabulary_other_tests(D, V_D, T, m_D, b_hat_D, d_hat_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(params_test_5)*len(SEEDS), "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(params_test_5)*len(SEEDS), "Delaunay")

        info = utils.test_4_information_vocabulary(preprocessing, defense, other_constraints, total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")

def test_6():
    test_name = "test_6"
    opt = optimization_problems["CF2_improved"]

    csv_path = f"{RESULTS_PATH}/{test_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    for config in tqdm(config_test_6):
        
        relaxation = "defense"

        preprocessing = config["preprocessing"]
        alpha = config["alpha"]
        defense = config["defense"]
        other_constraints = config["other_constraints"]

        info_G = []
        info_D = []

        for params in params_test_6:
            n_points = params["n_points"]
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            
            # using T_max_4
            T_max = T_max_all[-1]


            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())

                m_G, x_G, d_G = opt(G, T, n_firefighters, F_G, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)
                m_D, x_D, d_D = opt(D, T, n_firefighters, F_D, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)

                T_opt_G = utils.get_T_opt_CF2(x_G)
                T_opt_D = utils.get_T_opt_CF2(x_D)

                # should be modified
                info_G.append(utils.results_single_graph_vocabulary_other_tests(G, m_G, "Gabriel"))
                info_D.append(utils.results_single_graph_vocabulary_other_tests(D, m_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(params_test_6)*len(SEEDS), "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(params_test_6)*len(SEEDS), "Delaunay")

        info = utils.test_4_information_vocabulary(preprocessing, defense, other_constraints, total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")

def test_7():
    test_name = "test_7"
    pt = optimization_problems["CF2_improved"]

    csv_path = f"{RESULTS_PATH}/{test_name}.csv"

    if os.path.exists(csv_path):
        os.remove(csv_path)
    for config in tqdm(config_test_6):
        
        relaxation = "defense"

        preprocessing = config["preprocessing"]
        alpha = config["alpha"]
        defense = config["defense"]
        other_constraints = config["other_constraints"]

        info_G = []
        info_D = []

        for params in params_test_6:
            n_points = params["n_points"]
            n_fires = params["n_fires"]
            n_firefighters = params['n_firefighters']

            # Max T in the classical formulation corresponds to the number of points
            T_max_all = utils.get_T_max(n_points, n_fires, n_firefighters)
            
            # using T_max_4
            T_max = T_max_all[-1]


            for i, seed in enumerate(SEEDS):
                # generate n_points random points in the plane [0,10]^2 as described in the data generation part
                points = getPoints(n_points, seed)

                T = T_max 

                # given the points generate its Gabriel and Delaunay Graph
                G = GabrielGraph(points)
                D = DelaunayGraph(points)

                # get the F set
                F_G = utils.getF(G, n_fires)
                F_D = utils.getF(D, n_fires)

                V_G = list(G.nodes())
                V_D = list(D.nodes())

                m_G, x_G, d_G = opt(G, T, n_firefighters, F_G, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)
                m_D, x_D, d_D = opt(D, T, n_firefighters, F_D, relax=relaxation, alpha=alpha, preprocessing=preprocessing, defense=defense, other_constraints=other_constraints)

                T_opt_G = utils.get_T_opt_CF2(x_G)
                T_opt_D = utils.get_T_opt_CF2(x_D)

                # should be modified
                info_G.append(utils.results_single_graph_vocabulary_other_tests(G, m_G, "Gabriel"))
                info_D.append(utils.results_single_graph_vocabulary_other_tests(D, m_D, "Delaunay"))

        total_info_G = utils.compute_mean_graph_vocabulary(info_G, len(params_test_6)*len(SEEDS), "Gabriel")
        total_info_D = utils.compute_mean_graph_vocabulary(info_D, len(params_test_6)*len(SEEDS), "Delaunay")

        info = utils.test_4_information_vocabulary(preprocessing, defense, other_constraints, total_info_G, total_info_D)

        utils.append_to_csv(info, f"{RESULTS_PATH}/{test_name}.csv")

    utils.from_csv_to_pdf(f"{RESULTS_PATH}/{test_name}.csv", f"{RESULTS_PATH}/{test_name}.pdf")