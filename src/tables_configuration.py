from src.tables import format_config_changes, format_tmax

# configuration/formatters for each table

"""
    "test_x": dict(
        metrics=(evaluation metrics: right columns),
        highlight=if true make the best values bold,
        headers={rename the columns on the left},
        blocks=types over the metrics columns: graphs or models, 
        block_values=(values over the metrics columns, )    
    ),
"""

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
        block_values=("gabriel", "delaunay"),
        headers={"variant": "Relax"}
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

    "test_8": dict(
        metrics=("time", "gap", "feas", "opt"),
        headers={"budget_level": "$d$ for $B_d$"},
        highlight=False,
        blocks="graph", 
        block_values=("gabriel", "delaunay")  
    ),

    "test_9": dict(
        metrics=("T", "time", "gap", "feas", "opt"),
        formatters={"T_max": format_tmax},
        highlight=False,
        blocks="graph", 
        block_values=("gabriel",)  
    ),

    "test_10": dict(
        metrics=("T", "time", "gap", "feas", "opt"),
        formatters={"T_max": format_tmax},
        highlight=False,
        blocks="graph", 
        block_values=("gabriel", "delaunay")  
    ),

    "test_11": dict(
        metrics=("time", "gap", "feas", "opt"),
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay"),
        headers={"variant": "Relax"}
    ),

    "test_12a": dict(
        metrics=("time", "gap", "feas", "opt"),
        headers={"other_constraints": "Valid"},
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay"),
    ),

    "test_12b": dict(
        metrics=("time", "gap", "feas", "opt"),
        headers={"other_constraints": "Valid"},
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay"),
    ),

    "test_13": dict(
        metrics=("time", "gap", "feas", "opt"),
        headers={"other_constraints": "Change"},
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay"),
    ),

    "test_14a": dict(
        metrics=("time", "gap", "feas", "opt"),
        headers={"other_constraints": "Valid"},
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay"),
    ),

    "test_14b": dict(
        metrics=("time", "gap", "feas", "opt"),
        headers={"other_constraints": "Valid"},
        highlight=True,
        blocks="graph", 
        block_values=("gabriel", "delaunay"),
    ),

    "test_15": dict(
        metrics=("time", "gap", "opt", "T_opt", "burn"),
        highlight=False,
        headers={"preprocessing": "Pre", "n_points": "Nodes"},
        blocks="model", 
        block_values=("CVFG", "CVF1", "CVF2")
    ),
}