from itertools import product

SEEDS = [57, 4, 322]

# all the values of the dictionary of each experiment must be insert into [] because of the product used in the run function
def grid(**axes):
    #grid(a=[1,2], b=[3]) ==> [{'a':1,'b':3}, {'a':2,'b':3}]
    return [dict(zip(axes.keys(), values)) for values in product(*axes.values())]


SIMPLE_GRID = grid(n_points=[10, 20, 30], n_fires=[1, 3], n_firefighters=[1, 3], degree=[None])
SIMPLE_GRID_V = grid(n_points=[10, 20, 30], n_fires=[1, 3], budget_level=[1, 3], degree=[None])
SIMPLE_CONST_GRID = grid(n_points=[10, 20, 30], n_fires=[1, 3], n_firefighters=[1], degree=[None]) # n_points 100
SIMPLE_CONST_GRID_V = grid(n_points=[10, 20, 30], n_fires=[1, 3], budget_level=[1], degree=[None])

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

TABLE7_PARAMS = (
        grid(n_points=[10, 20, 30], 
        n_fires=[1, 3], 
        n_firefighters=[1], 
        degree=[None, 6, 7])
)

TABLE15_PARAMS = (
    grid(n_points=[10, 20, 30], 
        n_fires=[1, 3], 
        budget_level=[1],
        degree=[None, 6, 7])
)

# group_by defines the values on the left

"""
    How to build an experiment:
    
    experiment_n: {
        "model": [model to test],
        "graphs": [graphs to test],
        "T_max": [T_type to use],
        "seeds": [seeds for each row of the experiment],
        "variant": [preprocessing, relax, other_constraint, ...],
        "params": [computational parameters: n_nodes, n_firefighter, ...]
        "group_by": [how to group values in the final tables]
    }
"""
EXPERIMENTS_TEST = {
    "test_1": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0],
        "seeds": SEEDS,
        "variants": [{}],
        "params": SIMPLE_GRID,
        "group_by": ["n_points", "n_fires", "n_firefighters"],
    },
    
    "test_2": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0, 1, 2, 3, 4],
        "seeds": SEEDS,
        "variants": [{}],
        "params": SIMPLE_GRID,
        "group_by": ["T_max", "n_points"],
    },
    
    "test_3": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": SIMPLE_CONST_GRID,
        "group_by": ["relax"],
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
        "params": SIMPLE_CONST_GRID,
        "group_by": ["preprocessing", "defense", "other_constraints"],
    },
    
    "test_5": {
        "model": ["CF1"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": VARIANT_5,
        "params": SIMPLE_CONST_GRID,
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
        "params": SIMPLE_CONST_GRID,
        "group_by": ["preprocessing", "defense", "other_constraints"],
    },
    
    "test_7": {
        "model": ["CFG", "CF1", "CF2"],
        "graphs": ["delaunay"],
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], defense=["aggregated"], other_constraints=[[]], preprocessing=[False, True]),
        "params": TABLE7_PARAMS,
        "group_by": ["degree", "preprocessing", "n_points"],
    },

    "test_8": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0],
        "seeds": SEEDS,
        "variants": [{}],
        "params": SIMPLE_GRID_V,
        "group_by": ["n_points", "n_fires", "budget_level"],
    },

    "test_9": {
        "model": ["CVFG"],
        "graphs": ["gabriel"],
        "T_max": [1, 2, 3, 4, 5],
        "seeds": SEEDS,
        "variants": [{}],
        "params": SIMPLE_GRID_V,
        "group_by": ["T_max", "n_points"],
    },

    "test_10": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [2, 5],
        "seeds": SEEDS,
        "variants": [{}],
        "params": SIMPLE_GRID_V, # 50,80
        "group_by": ["T_max", "n_points", "n_fires"],
    },

    "test_11": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": SIMPLE_CONST_GRID_V,
        "group_by": ["relax"],
    },

    "test_12a": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[True])+
                    grid(defense=["4.2"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.3"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.4"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.3_alpha"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c", "4.5"]],  preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.5"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.6"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.7"]], preprocessing=[False]),
        "params": SIMPLE_CONST_GRID_V,
        "group_by": ["monotone", "preprocessing", "defense", "other_constraints"],
    },

    "test_12b": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(
                        defense=["4.2"], 
                        monotone=[["4.1c"]],
                        other_constraints=[["4.3"], ["4.3_alpha"], ["4.3_alpha", "4.6"], ["4.4"]], 
                        preprocessing=[False, True]),
        "params": SIMPLE_CONST_GRID_V,
        "group_by": ["preprocessing", "other_constraints"],
    },

    "test_13": {
        "model": ["CVF1"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(
                        defense=["4.2"], 
                        other_constraints=[[], ["4.3"], ["4.4"], ["4.3", "4.6"], ["3.7"], ["3.7_alpha", "4.7"], ["4.4", "4.6", "4.7"]], 
                        preprocessing=[False, True]),
        "params": SIMPLE_CONST_GRID_V,
        "group_by": ["preprocessing", "other_constraints"],
    },

    "test_14a": {
        "model": ["CVF2"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[True])+
                    grid(defense=["4.2"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c", "4.5"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.5"]],  preprocessing=[False]),
        "params": SIMPLE_CONST_GRID_V,
        "group_by": ["preprocessing", "defense", "monotone"],
    },

    "test_14b": {
        "model": ["CVF2"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(
                    defense=["4.2"], 
                    monotone=[["4.5"]], 
                    other_constraints=[["4.4"], ["4.4", "4.6"], ["4.4", "4.7"], ["4.4", "4.6", "4.7"]], 
                    preprocessing=[False, True]),
        "params": SIMPLE_CONST_GRID_V,
        "group_by": ["preprocessing", "defense", "monotone", "other_constraints"],
    },
    
    "test_15": {
        "model": ["CVFG", "CVF1", "CVF2"],
        "graphs": ["delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none"], defense=["4.2"], other_constraints=[["4.4"]], preprocessing=[False, True]),
        "params": TABLE15_PARAMS,
        "group_by": ["degree", "preprocessing", "n_points"],
    },

}

GRAPHIC_EXPERIMENTS = {
    "test_1": {
        "model": ["CFG", "CF1", "CF2"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [4],
        "seeds": [27],
        "variants": [{}],
        "params": grid(n_points=[10], n_fires=[1], n_firefighters=[1], degree=[None])
    },

    "test_2": {
        "model": ["CVFG", "CVF1", "CVF2"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": [27],
        "variants": [{"monotone": ["4.5"]}],
        "params": grid(n_points=[10], n_fires=[1], budget_level=[1], degree=[None])
    },
}

GRID = grid(n_points=[50, 100], n_fires=[1, 3], n_firefighters=[1, 3], degree=[None])
GRID_V = grid(n_points=[50, 100], n_fires=[1, 3], budget_level=[1, 3], degree=[None])
MULTI_CONST_GRID = grid(n_points=[50, 100], n_fires=[1, 3], n_firefighters=[1], degree=[None]) # n_points 100
MULTI_CONST_GRID_V = grid(n_points=[50, 100], n_fires=[1, 3], budget_level=[1], degree=[None])
TABLE7_PARAMS_SCA = (
        grid(n_points=[100], 
        n_fires=[1, 3], 
        n_firefighters=[1], 
        degree=[None, 10, 15, 20]) + 
        grid(n_points=[150], 
        n_fires=[1, 3], 
        n_firefighters=[1], 
        degree=[20])
)

TABLE15_PARAMS_SCA = (
    grid(n_points=[100], 
        n_fires=[1, 3], 
        budget_level=[1],
        degree=[None, 10, 15, 20]) + 
        grid(n_points=[150], 
        n_fires=[1, 3], 
        budget_level=[1], 
        degree=[20])
)

EXPERIMENTS_SCALABILITY = {
    
    "test_1": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0],
        "seeds": SEEDS,
        "variants": [{}],
        "params": GRID,
        "group_by": ["n_points", "n_fires", "n_firefighters"],
    },
    
    "test_2": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0, 1, 2, 3, 4],
        "seeds": SEEDS,
        "variants": [{}],
        "params": GRID,
        "group_by": ["T_max", "n_points"],
    },
    
    "test_3": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": MULTI_CONST_GRID,
        "group_by": ["relax"],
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
        "params": MULTI_CONST_GRID,
        "group_by": ["preprocessing", "defense", "other_constraints"],
    },
    
    "test_5": {
        "model": ["CF1"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": VARIANT_5,
        "params": MULTI_CONST_GRID,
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
        "params": MULTI_CONST_GRID,
        "group_by": ["preprocessing", "defense", "other_constraints"],
    },
    
    "test_7": {
        "model": ["CFG", "CF1", "CF2"],
        "graphs": ["delaunay"],
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], defense=["aggregated"], other_constraints=[[]], preprocessing=[False, True]),
        "params": TABLE7_PARAMS_SCA,
        "group_by": ["degree", "preprocessing", "n_points"],
    },

    "test_8": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [0],
        "seeds": SEEDS,
        "variants": [{}],
        "params": GRID_V,
        "group_by": ["n_points", "n_fires", "budget_level"],
    },

    "test_9": {
        "model": ["CVFG"],
        "graphs": ["gabriel"],
        "T_max": [1, 2, 3, 4, 5],
        "seeds": SEEDS,
        "variants": [{}],
        "params": GRID_V,
        "group_by": ["T_max", "n_points"],
    },

    "test_10": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [2, 5],
        "seeds": SEEDS,
        "variants": [{}],
        "params": MULTI_CONST_GRID_V,
        "group_by": ["T_max", "n_points", "n_fires"],
    },

    "test_11": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": MULTI_CONST_GRID_V,
        "group_by": ["relax"],
    },

    "test_12a": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[True])+
                    grid(defense=["4.2"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.3"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.4"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.3_alpha"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c", "4.5"]],  preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.5"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.6"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[["4.7"]], preprocessing=[False]),
        "params": MULTI_CONST_GRID_V,
        "group_by": ["monotone", "preprocessing", "defense", "other_constraints"],
    },

    "test_12b": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(
                        defense=["4.2"], 
                        monotone=[["4.1c"]],
                        other_constraints=[["4.3"], ["4.3_alpha"], ["4.3_alpha", "4.6"], ["4.4"]], 
                        preprocessing=[False, True]),
        "params": MULTI_CONST_GRID_V,
        "group_by": ["preprocessing", "other_constraints"],
    },

    "test_13": {
        "model": ["CVF1"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(
                        defense=["4.2"], 
                        other_constraints=[[], ["4.3"], ["4.4"], ["4.3", "4.6"], ["3.7"], ["3.7_alpha", "4.7"], ["4.4", "4.6", "4.7"]], 
                        preprocessing=[False, True]),
        "params": MULTI_CONST_GRID_V,
        "group_by": ["preprocessing", "other_constraints"],
    },

    "test_14a": {
        "model": ["CVF2"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c"]], preprocessing=[True])+
                    grid(defense=["4.2"], monotone=[["4.1c"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.1c", "4.5"]], preprocessing=[False])+
                    grid(defense=["4.1e"], monotone=[["4.5"]],  preprocessing=[False]),
        "params": MULTI_CONST_GRID_V,
        "group_by": ["preprocessing", "defense", "monotone"],
    },

    "test_14b": {
        "model": ["CVF2"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(
                    defense=["4.2"], 
                    monotone=[["4.5"]], 
                    other_constraints=[["4.4"], ["4.4", "4.6"], ["4.4", "4.7"], ["4.4", "4.6", "4.7"]], 
                    preprocessing=[False, True]),
        "params": MULTI_CONST_GRID_V,
        "group_by": ["preprocessing", "defense", "monotone", "other_constraints"],
    },
    
    "test_15": {
        "model": ["CVFG", "CVF1", "CVF2"],
        "graphs": ["delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none"], defense=["4.2"], other_constraints=[["4.4"]], preprocessing=[False, True]),
        "params": TABLE15_PARAMS_SCA,
        "group_by": ["degree", "preprocessing", "n_points"],
    },

}

SCALABILITY_GRID = grid(n_points=[20, 30, 50, 80, 100, 120, 150], n_fires=[1], n_firefighters=[1], degree=[None])

SCALABILITY_GRAPHS = {
    "model_1": {
        "model": ["CFG"],
        "graphs": ["delaunay"],  
        "T_max": [0],
        "seeds": SEEDS,
        "variants": grid(relax=["none"], preprocessing=[False], defense=["3.1f"], other_constraints=[[]]),
        "params": SCALABILITY_GRID
    },

    "model_2": {
        "model": ["CFG"],
        "graphs": ["delaunay"],  
        "T_max": [2],
        "seeds": SEEDS,
        "variants": grid(relax=["none"], preprocessing=[True], defense=["3.2"], other_constraints=[["3.1e"]]),
        "params": SCALABILITY_GRID
    },

    "model_3": {
        "model": ["CFG"],
        "graphs": ["delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], preprocessing=[False], defense=["3.2"], other_constraints=[["3.1e_alpha"]]),
        "params": SCALABILITY_GRID
    },

    "model_4": {
        "model": ["CF1"], 
        "graphs": ["delaunay"], 
        "T_max": [4], 
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], preprocessing=[True], defense=["3.5b"], other_constraints=[[]]),
        "params": SCALABILITY_GRID
    },

    "model_5": {
        "model": ["CF2"], 
        "graphs": ["delaunay"], 
        "T_max": [4], 
        "seeds": SEEDS,
        "variants": grid(relax=["defense"], preprocessing=[False], defense=["3.1f"], other_constraints=[["3.12_alpha"]]),
        "params": SCALABILITY_GRID
    },
}

SCALABILITY_GRID_V = grid(n_points=[20, 30, 50, 80, 100, 120, 150], n_fires=[1], budget_level=[1], degree=[None])

SCALABILITY_GRAPHS_V = {
    "model_1_V": {
        "model": ["CVFG"], 
        "graphs": ["delaunay"], 
        "T_max": [0], 
        "seeds": SEEDS,
        "variants": grid(relax=["none"], preprocessing=[False], defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[[]]),
        "params": SCALABILITY_GRID_V
    },
    
    "model_2_V": {
        "model": ["CVFG"], 
        "graphs": ["delaunay"], 
        "T_max": [5], 
        "seeds": SEEDS,
        "variants": grid(relax=["none"], preprocessing=[False], defense=["4.2"], monotone=[["4.1c"]], other_constraints=[[]]),
        "params": SCALABILITY_GRID_V
    },

    "model_3_V": {
        "model": ["CVF1"],
        "graphs": ["delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none"], preprocessing=[True], defense=["4.1e"], monotone=[["4.1c"]], other_constraints=[[]]),
        "params": SCALABILITY_GRID_V
    },

    "model_4_V": {
        "model": ["CVF2"],
        "graphs": ["delaunay"],
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none"], preprocessing=[False], defense=["4.2"], monotone=[["4.1c"]], other_constraints=[[]]),
        "params": SCALABILITY_GRID_V
    },
}   