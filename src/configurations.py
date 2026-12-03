from itertools import product

#SEEDS = [57, 982, 4, 322, 81]
SEEDS = [57, 4, 322]

def grid(**axes):
    """grid(a=[1,2], b=[3]) -> [{'a':1,'b':3}, {'a':2,'b':3}]"""
    return [dict(zip(axes.keys(), values)) for values in product(*axes.values())]

SMALL_D1 = grid(n_points=[50, 100], n_fires=[1, 2, 3], n_firefighters=[1], degree=[None])

TABLE1_PARAMS = (grid(n_points=[50, 100], n_fires=[1, 2, 3], n_firefighters=[1, 2, 3], degree=[None])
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

TABLE7_PARAMS = (
    grid(n_points=[50, 100], n_fires=[1, 2], n_firefighters=[1],
                      degree=[None, 10, 15])
)

TABLE15_PARAMS = (
    grid(n_points=[10, 20], n_fires=[1, 2], budget_level=[1],
                      degree=[None, 6, 7])
                 + grid(n_points=[30], n_fires=[1, 3], budget_level=[1],
                        degree=[None, 6, 7])
)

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
        "params": grid(n_points=[50, 100], n_fires=[1, 2, 3], n_firefighters=[1, 2, 3], degree=[None]),
        "group_by": ["T_max", "n_points"],
    },
    
    "test_3": {
        "model": ["CFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [4],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": SMALL_D1,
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
        "params": SMALL_D1,
        "group_by": ["preprocessing", "defense", "other_constraints"],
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
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1, 2, 3], degree=[None]),
        "group_by": ["n_points", "n_fires", "budget_level"],
    },

    "test_9": {
        "model": ["CVFG"],
        "graphs": ["gabriel"],
        "T_max": [1, 2, 3, 4, 5],
        "seeds": SEEDS,
        "variants": [{}],
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1, 2, 3], degree=[None]),
        "group_by": ["T_max", "n_points"],
    },

    "test_10": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],
        "T_max": [2, 5],
        "seeds": SEEDS,
        "variants": [{}],
        "params": grid(n_points=[30, 50, 70], n_fires=[1, 2, 3], budget_level=[1], degree=[None]),
        "group_by": ["T_max", "n_points", "n_fires"],
    },

    "test_11": {
        "model": ["CVFG"],
        "graphs": ["gabriel", "delaunay"],  
        "T_max": [5],
        "seeds": SEEDS,
        "variants": grid(relax=["none", "fires", "defense"]),
        "params": grid(n_points=[50, 80, 100], n_fires=[1, 3, 5], budget_level=[1], degree=[None]),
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
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1], degree=[None]),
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
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1], degree=[None]),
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
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1], degree=[None]),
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
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1], degree=[None]),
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
        "params": grid(n_points=[10, 20, 30], n_fires=[1, 2, 3], budget_level=[1], degree=[None]),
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

    "test_time": {
        "model": ["CFG"],
        "graphs": ["delaunay"],
        "T_max": [0],
        "seeds": [4],
        "variants": [{}],
        "params": grid(n_points=[100], n_fires=[1, 2, 3], n_firefighters=[1], degree=[None]),
        "group_by": ["n_points", "n_fires", "n_firefighters"]
    }

}