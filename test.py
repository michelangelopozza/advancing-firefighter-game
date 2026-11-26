import argparse
from src.models import optimization_problems, relax_availables
from src.configurations import *
from src.runner import run_test, perform_simple_graphic_test

"""
    Implementation of the paper   
    "Advancing firefighter games: novel integer programming formulations and the cost-value model"

    In the following script are present different formulation of the same Firefighter Game 
    problem:
        - Classical Firefigher Game formulation (CFG)
        - Classical Firefighter Game + improvements (CFG_improved)
        - Variation 1 of Classical Firefighter Game (CFG1)
        - Variation 1 of Classical Firefighter Game + improvements (CFG1_improved)
        - Variation 2 of Classical Firefighter Game (CFG2)
        - Variation 2 of Classical Firefighter Game + improvements (CFG2_improved)
        - Cost Value Firefighter Game (CVFG)
        - Cost Value Firefighter Game + improvements (CVFG_improved)
        - Variation 1 of Cost Value Firefighter Game (CVF1)
        - Variation 2 of Cost Value Firefighter Game (CVF2)
        
"""

PLOT_PATH = "figures"
RESULTS_PATH = "results"
SEED = 47

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--test", type=str, default="simple")
    parser.add_argument("--opt", type=str, default="CFG")
    parser.add_argument("-n", type=int, default=10)
    parser.add_argument("-f", type=int, default=1)
    parser.add_argument("-d", type=int, default=1)
    parser.add_argument("-alpha", type=float, default=0.1)
    parser.add_argument("-beta", type=float, default=0.5)
    parser.add_argument("-relax", type=str, default="none")

    args = parser.parse_args()
    
    test = args.test
    type_opt = args.opt
    n_points = args.n
    n_fires = args.f
    n_firefighters = args.d
    alpha = args.alpha
    beta = args.beta
    relax = args.relax

    if type_opt not in optimization_problems:
        opt_available = ", ".join(optimization_problems.keys())
        parser.error(f"Test '{type_opt}' does not exist. Use one of: {opt_available}")

    if alpha < 0.0 or alpha > 1.0:
        parser.error(f"Alpha '{alpha}' is out of bounds. Use alpha in [0.0, 1.0]")

    if beta < 0.0 or beta > 1.0:
        parser.error(f"Beta '{beta}' is out of bounds. Use alpha in [0.0, 1.0]")

    if relax not in relax_availables:
        parser.error(f"Relax '{relax}' is not defined. Use one of the following relaxations: {relax_availables}")

    if test == "simple":
        perform_simple_graphic_test(n_points, SEED, type_opt, PLOT_PATH, n_fires, n_firefighters, alpha, relax, beta)
    else:
        print("Other args besides test will not be considered due to the default configurations.")
    
    if test == "test_1":
        run_test(f"test_1", full_configurations[0], "other_res")
    
    if test == "test_2":
        run_test(f"test_2", full_configurations[1], "other_res")
    
    if test == "test_3":
        run_test(f"test_3", full_configurations[2], "other_res")
    
    if test == "test_4":
        run_test(f"test_4", full_configurations[3], "other_res")
    
    if test == "test_5":
        run_test(f"test_5", full_configurations[4], "other_res")
    
    if test == "test_6":
        run_test(f"test_6", full_configurations[5], "other_res")

    if test == "full_test":
        for i in range(6):
            print(f"------------ Performing test {i+1} -------------")
            run_test(f"test_{i+1}", full_configurations[i], "other_res")
                