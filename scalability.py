import argparse
import os

from src.configurations import EXPERIMENTS_SCALABILITY, SCALABILITY_GRAPHS, SCALABILITY_GRAPHS_V
from src.run import run_experiment, plot_metric
from src.tables import summarize, save_table
from src.tables_configuration import TABLES

"""
    Implementation of the paper
    "Advancing firefighter games: novel integer programming formulations and the cost-value model"

    Scalability analysis: given the configurations in configurations.py, it provides:
        - tables in results/scalability/test_x
        - figures in figures/scalability/ for the analysis of base vs best model of both games (CF and CV)

    NOTE: the args passed by command line were useful for single tests, the full run takes approx 50 hours
"""

PLOT_PATH = "figures/scalability"
RESULTS_PATH = "results/scalability"

def run(name, time_limit, save_path):
    exp = EXPERIMENTS_SCALABILITY[name]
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
    
    save_table(
        table, 
        f"{save_path}/{name}_table", 
        group_rule, 
        **settings
    )

def perform_scalability(experiments):
    results = {}
    for name, exp in experiments.items():
        out_dir = f"{PLOT_PATH}/{name}"
        os.makedirs(out_dir, exist_ok=True)
        results[name] = run_experiment(name, exp, out_dir=out_dir, time_limit=3600)

    return results

def make_plots(results, type_exp):
    plot_metric(results, "time", "mean solution time [s]", f"{PLOT_PATH}/time_{type_exp}.png", log=True)
    plot_metric(results, "vars", "number of variables", f"{PLOT_PATH}/vars_{type_exp}.png")
    plot_metric(results, "constraints", "number of constraints", f"{PLOT_PATH}/constrs_{type_exp}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", type=str, default="all")
    parser.add_argument("--limit", type=int, default=300)
    parser.add_argument("--graphic", action="store_true")
    args = parser.parse_args()

    if not args.graphic:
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

        results_CF = perform_scalability(SCALABILITY_GRAPHS)
        make_plots(results_CF, "CF")

        results_CV = perform_scalability(SCALABILITY_GRAPHS_V)
        make_plots(results_CV, "CV")

    else:
        results_CF = perform_scalability(SCALABILITY_GRAPHS)
        make_plots(results_CF, "CF")

        # results_CV = perform_scalability(SCALABILITY_GRAPHS_V)
        # make_plots(results_CV, "CV")