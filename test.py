import argparse
import os
from src.configurations import *
from src.runner import run_test, perform_simple_graphic_test, run_experiment
from src.tables import summarize, save_table, format_config_changes, format_tmax

"""
    Implementation of the paper   
    "Advancing firefighter games: novel integer programming formulations and the cost-value model" 
"""

PLOT_PATH = "figures"
RESULTS_PATH = "results"

TABLES = {
    "test_1": dict(
        metrics=("time", "gap", "opt", "T_opt", "burn"), 
        highlight=False,
        blocks="graph", 
        block_values=("gabriel", "delaunay")
    ),
        
    "test_2": dict(
        metrics=("T", "time", "gap", "opt"), 
        highlight=False,
        formatters={"T_max": format_tmax},
        blocks="graph", 
        block_values=("gabriel", "delaunay")
    ),
    
    "test_3": dict(
        metrics=("time", "gap", "opt"),
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay")
    ),
    
    "test_4": dict(
        metrics=("time", "gap", "opt"),
        highlight=True,
        formatters={"other_constraints": format_config_changes},
        blocks="graph", 
        block_values=("gabriel", "delaunay")
    ),
    
    "test_5": dict(
        metrics=("time", "gap", "opt"),
        highlight=True,
        headers={"other_constraints": "Valid"},
        blocks="graph", 
        block_values=("gabriel", "delaunay")    
    ),
    
    "test_6": dict(
        metrics=("time", "gap", "opt"),
        highlight=True,
        headers={"other_constraints": "Valid"},
        blocks="graph", 
        block_values=("gabriel", "delaunay")    
    ),
    
    "test_7": dict(
        metrics=("time", "gap", "opt", "T_opt", "burn"),
        highlight=False,
        headers={"preprocessing": "Pre", "n_points": "Nodes"},
        blocks="model", 
        block_values=("CFG", "CF1", "CF2")
    ),
}


def run(name, time_limit, save_path):
    exp = EXPERIMENTS[name]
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", default="all")
    parser.add_argument("--limit", default=1800)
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