from itertools import product

SEEDS = [57, 982, 4, 322, 81]
SEEDS_SMALL = [57, 4, 81]

grid_test_1 = {
    "preprocessing": [False],
    "T_max": [0],
    "alpha": [0],
    "defense": ["3.1f"],
    "other_constraints": [["3.1e"]],
    "relaxation": ["none"]
}

config_test_1 = [
    dict(zip(grid_test_1.keys(), values))
    for values in product(*grid_test_1.values())
]

grid_params_1 = {
    "n_points":       [30, 50, 100],
    "n_fires":        [1, 2],
    "n_firefighters": [1, 2],
}

params_test_1 = [
    dict(zip(grid_params_1.keys(), values))
    for values in product(*grid_params_1.values())
]

config_1 = {
    "opt_name": "CFG_improved",
    "problem_variants": config_test_1,
    "problem_parameters": params_test_1
}

grid_2 = {
    "preprocessing": [False],
    "T_max": [0, 1, 2, 3, 4],
    "alpha": [0],
    "defense": ["3.1f"],
    "other_constraints": [["3.1e"]],
    "relaxation": ["none"]
}

config_test_2 = [
    dict(zip(grid_2.keys(), values))
    for values in product(*grid_2.values())
]

grid_params_2 = {
    "n_fires":        [1, 2],
    "n_firefighters": [1, 2],
    "n_points": [10, 20, 30],
}

params_test_2 = [
    dict(zip(grid_params_2.keys(), values))
    for values in product(*grid_params_2.values())
]

config_2 = {
    "opt_name": "CFG_improved",
    "problem_variants": config_test_2,
    "problem_parameters": params_test_2
}


grid_test_3 = {
    "preprocessing": [False],
    "T_max": [3],
    "alpha": [0],
    "defense": ["3.1f"],
    "other_constraints": [["3.1e"]],
    "relaxation": ["none", "fires", "defense"]
}

config_test_3 = [
    dict(zip(grid_test_3.keys(), values))
    for values in product(*grid_test_3.values())
]

grid_params_3 = {
    "n_points": [10, 20, 50],
    "n_fires": [1, 2, 3],
    "n_firefighters": [1]
}

params_test_3 = [
    dict(zip(grid_params_3.keys(), values))
    for values in product(*grid_params_3.values())
]

config_3 = {
    "opt_name": "CFG_improved",
    "problem_variants": config_test_3,
    "problem_parameters": params_test_3
}

grid_test_4 = {
    "preprocessing": [False, True],
    "T_max": [3],
    "alpha": [0.1],
    "defense": ["3.1f", "3.2"],
    "other_constraints": [[], ["3.1e"], ["3.4"], ["3.1e_alpha"]],
    "relaxation": ["defense"]
}

config_test_4 = [
    dict(zip(grid_test_4.keys(), values))
    for values in product(*grid_test_4.values())
]

grid_params_4 = {
    "n_points": [10, 20, 30],
    "n_fires": [1, 2, 3],
    "n_firefighters": [1]
}

params_test_4 = [
    dict(zip(grid_params_4.keys(), values))
    for values in product(*grid_params_4.values())
]

config_4 = {
    "opt_name": "CFG_improved",
    "problem_variants": config_test_4,
    "problem_parameters": params_test_4
}

grid_test_5 = {
    "preprocessing": [True],
    "alpha": [0.1],
    "relaxation": ["defense"],
    "T_max": [3],
    "defense": ["3.5b", "3.6"],
    "other_constraints": [[], ["3.7"], ["3.7_alpha"], ["3.8"], ["3.8_alpha"], ["3.9"], ["3.10"]]
}

config_test_5_a = [{"preprocessing": False, "alpha": 0.1, "relaxation": "defense", "T_max": 3, "defense": "3.5b", "other_constraints": []}]

config_test_5_b = [
    dict(zip(grid_test_5.keys(), values))
    for values in product(*grid_test_5.values())
]

config_test_5 = config_test_5_a + config_test_5_b

grid_params_5 = {
    "n_points": [10, 20, 30],
    "n_fires": [1, 2, 3],
    "n_firefighters": [1]
}

params_test_5 = [
    dict(zip(grid_params_5.keys(), values))
    for values in product(*grid_params_5.values())
]

config_5 = {
    "opt_name": "CF1_improved",
    "problem_variants": config_test_5,
    "problem_parameters": params_test_5
}

grid_test_6 = {
    "preprocessing": [False, True],
    "alpha": [0.1],
    "relaxation": ["defense"],
    "T_max": [3],
    "defense": ["3.1f", "3.2"],
    "other_constraints": [[], ["3.13"], ["3.15"], ["3.13", "3.15"], ["3.12_alpha"]]
}

config_test_6 = [
    dict(zip(grid_test_6.keys(), values))
    for values in product(*grid_test_6.values())
]

grid_params_6 = {
    "n_points": [10, 20, 30],
    "n_fires": [1, 2, 3],
    "n_firefighters": [1]
}

params_test_6 = [
    dict(zip(grid_params_6.keys(), values))
    for values in product(*grid_params_6.values())
]


config_6 = {
    "opt_name": "CF2_improved",
    "problem_variants": config_test_6,
    "problem_parameters": params_test_6
}

full_configurations = [config_1, config_2, config_3, config_4, config_5, config_6]



# ---------------------- NEW CONFIGS --------------------------

def grid(**axes):
    """grid(a=[1,2], b=[3]) -> [{'a':1,'b':3}, {'a':2,'b':3}]"""
    return [dict(zip(axes.keys(), values)) for values in product(*axes.values())]

SMALL_D1 = grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], n_firefighters=[1], degree=[None])

TABLE1_PARAMS = (grid(n_points=[10, 20], n_fires=[1, 2, 3], n_firefighters=[1, 2, 3], degree=[None]) +
                grid(n_points=[30], n_fires=[1, 3, 5], n_firefighters=[1, 3, 5], degree=[None])                
)

VARIANT_5 = (
            # first row the only one without preprocessing (to show that the difference is insane with it)
            [{
                "relax": "defense", 
                "alpha": 0.1, 
                "preprocessing": False, 
                "defense": "3.5b", 
                "other_constraints": []
            }] +
            # next rows
            grid(
                relax=["defense"], 
                alpha=[0.1],
                preprocessing=[True],
                defense=["3.5b", "3.6"],
                other_constraints=[[], ["3.7"], ["3.7_alpha"], ["3.8"],
                                    ["3.8_alpha"], ["3.9"], ["3.10"]])
)

TABLE7_PARAMS = (grid(n_points=[10], n_fires=[1, 2], n_firefighters=[1],
                      degree=[None, 5])
                 + grid(n_points=[20], n_fires=[1, 2], n_firefighters=[1],
                        degree=[None, 6]))

# group_by defines the values on the left

EXPERIMENTS = {
    "test_1": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0],
        "seeds": SEEDS,
        "variants": [{}],
        "params": TABLE1_PARAMS,
        "group_by": ["n_points", "n_fires", "n_firefighters"],
    },
    
    "test_2": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0, 1, 2, 3, 4],
        "seeds": SEEDS,
        "variants": [{}],
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2], n_firefighters=[1, 2]),
        "group_by": ["T_max", "n_points"],
    },
    
    "test_3": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": SMALL_D1,
        "group_by": ["variant"],
    },
    
    "test_4": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], alpha=[0.1],
                         preprocessing=[False, True],
                         defense=["3.1f", "3.2"],
                         other_constraints=[[], ["3.1e"], ["3.4"], ["3.1e_alpha"]]),
        "params": SMALL_D1,
        "group_by": ["variant"],
    },
    
    "test_5": {
        "model": ["CF1"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": VARIANT_5,
        "params": SMALL_D1,
        "group_by": ["preprocessing", "defense", "other_constraints"],
    },
    
    "test_6": {
        "model": ["CF2"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], alpha=[0.1],
                 preprocessing=[False, True],
                 defense=["3.1f", "3.2"],
                 other_constraints=[[], ["3.13"], ["3.15"], ["3.13", "3.15"], ["3.12_alpha"]]),
        "params": SMALL_D1,
        "group_by": ["preprocessing", "defense", "other_constraints"],
    },
    
    "test_7": {
        "model": ["CFG", "CF1", "CF2"],
        "graphs": ["delaunay"],
        "T_max": [4],
        "seeds": SEEDS_SMALL,
        "variants": grid(relax=["defense"], defense=["aggregated"], other_constraints=[[]], preprocessing=[False, True]),
        "params": TABLE7_PARAMS,
        "group_by": ["degree", "preprocessing", "n_points"],
    },
}