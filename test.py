import argparse
import os

from src.configurations import EXPERIMENTS_TEST, GRAPHIC_EXPERIMENTS
from src.run import run_experiment, run_graphic_test, generate_sample_graph
from src.tables import summarize, save_table
from src.tables_configuration import TABLES

"""
    Implementation of the paper   
    "Advancing firefighter games: novel integer programming formulations and the cost-value model" 

    Test: given the configurations in configurations.py, it provides:
        - tables in results/test/test_x
        - figures in figures/test/ for the base graph and simple animations with each model

    NOTE: the args passed by command line were useful for single tests
"""

PLOT_PATH = "figures/test"
RESULTS_PATH = "results/test"

def run(name, time_limit, save_path):
    exp = EXPERIMENTS_TEST[name]
    settings = TABLES[name]
    group_rule = exp["group_by"]

    print(f"Executing {name}...")
    df = run_experiment(name, exp, out_dir=save_path, time_limit=time_limit)

    table = summarize(
        df, 
        group_rule, 
        metrics=settings["metrics"],
        blocks=settings["blocks"]
    )
    
    table.to_csv(f"{save_path}/{name}_table.csv", index=False)
    
    # using unpack operator ** to pass the different arguments of the settings to the function
    save_table(
        table, 
        f"{save_path}/{name}_table", 
        group_rule, 
        **settings
    )


if __name__ == "__main__":

    os.makedirs(RESULTS_PATH, exist_ok=True)
    os.makedirs(PLOT_PATH, exist_ok=True)

    generate_sample_graph("gabriel", PLOT_PATH)
    generate_sample_graph("delaunay", PLOT_PATH)

    parser = argparse.ArgumentParser()
    parser.add_argument("--test", type=str, default="all")
    parser.add_argument("--limit", type=int, default=200)
    args = parser.parse_args()

    if args.test == "all":
        names = list(TABLES) 
    else:
        names = [args.test]
    for name in names:
        if name not in TABLES:
            parser.error(f"Test '{name}' is not available. Use one of these: {', '.join(TABLES)}")

    os.makedirs(RESULTS_PATH, exist_ok=True)
    for name in names:
        results_path_exp = f"{RESULTS_PATH}/{name}"
        os.makedirs(results_path_exp, exist_ok=True)
        run(name, args.limit, results_path_exp)

    for name, exp in GRAPHIC_EXPERIMENTS.items():
            print(f"Animations for {name}...")
            run_graphic_test(name, exp, out_dir=PLOT_PATH)