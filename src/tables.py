import os
import shutil
import subprocess

import numpy as np
import pandas as pd

# these are the repeated values for each row
# METRICS is saved as: 
# label: (name_CSV, action_to_group, name_LaTEX, how_to_choose_best_value)
METRICS = {
    "T":     ("T", "mean", "$T$", None),
    "time":  ("time", "mean", "Time", "min"),
    "gap":   ("gap", "mean", "Gap", "min"),
    "feas":  ("feasible", "sum", "Feas", "max"),
    "opt":   ("optimal", "sum", "Opt", "max"),
    "T_opt": ("T_opt", "mean", "$T^{opt}$", None),
    "burn":  ("n_burned", "mean", "\\#Burn", None),
    "p_burn": ("p_burn", "mean", "Burn (\\%)", None),
}

# headers for each experiment
HEADERS = {"n_points": "Nodes", "n_fires": "Fires", "n_firefighters": "Firefighters",
           "T_max": "$T^{max}$", "relax": "Relax", "preprocessing": "Preprocessing",
           "defense": "Defense", "other_constraints": "Changes", "variant": "Variant",
           "degree": "Degree", "budget_level": "budget level", "monotone": "Monotone"}

def constraint_name_str(name):
    if name.endswith("_alpha"):
        # we have an alpha constraint
        idx_end = -len('_alpha')
        return f"$\\alpha$({name[:idx_end]})"
    # normal constraint
    return f"({name})"

# if more constraints changes occurs, split them with a +
def constraint_split(value):
    if pd.isna(value) or value in ("", "none"):
        return []
    return str(value).split("+")


def format_boolean(value):
    if str(value) == "True":
        return "Yes"
    else: 
        return "No"


def format_constraint(value):
    return constraint_name_str(str(value))

def format_more_constraints(value):
    return " + ".join(constraint_name_str(c) for c in constraint_split(value))

def format_config_changes(value):
    items = constraint_split(value)
    if "3.1e" in items:
        return " + ".join(constraint_name_str(c) for c in items if c != "3.1e")
    return " + ".join(["$-$(3.1e)"] + [f"+{constraint_name_str(c)}" for c in items]).replace(" + +", " + ")

def characters_escape_latex(text):
    text = str(text)
    for char, repl in (("\\", "\\textbackslash{}"), ("_", "\\_"), ("%", "\\%"), ("&", "\\&"), ("#", "\\#")):
        text = text.replace(char, repl)
    return text


def format_decimal_number(value, key):
    if pd.isna(value):
        return "--"
    if METRICS[key][1] == "sum":
        return str(int(value))
    return f"{value:.1f}" if key in ("T", "T_opt", "burn") else f"{value:.2f}"

def format_tmax(value):
    return f"$T^{{max}}_{{{value}}}$"


FORMATTERS = {"preprocessing": format_boolean, "defense": format_constraint, "other_constraints": format_more_constraints,
                "monotone": format_more_constraints}

# summarize the results by grouping the metrics
def summarize(df, group_by, metrics=("time", "gap", "opt", "T_opt", "burn"), blocks="graph"):
    df = df.copy()
    for col in ("T_opt", "n_burned", "p_burn"):
        # take the rows where the optimum was not found and assign nan
        if col in df.columns:
            df.loc[df["optimal"] == 0, col] = float("nan")
    
    agg = {key: (METRICS[key][0], METRICS[key][1]) for key in metrics}
    # split dataframe based on group_by values and then compute the operation (mean, sum)
    return df.groupby([blocks] + group_by, sort=False, dropna=False).agg(**agg).reset_index()


def to_latex(
    table, 
    group_by, 
    metrics=("time", "gap", "opt", "T_opt", "burn"),
    blocks="graph",
    block_values=("gabriel", "delaunay"), 
    headers=None, 
    formatters=None,
    highlight=True, # set True if you want to see the best values in bold
):  

    # headers refers to the name of the columns
    # formatters referes to the values of the rows
    
    # create the headers based on the HEADERS basic structure
    final_headers = HEADERS.copy()
    # update the headers names if specified in the call
    if headers is not None:
        final_headers.update(headers)
    
    # create the formatters based on the HEADERS basic structure
    final_formatters = FORMATTERS.copy()
    # format the values if specified in the call
    if formatters is not None:
        final_formatters.update(formatters)

    present = set(table[blocks])
    final_blocks = [b for b in block_values if b in present]
    k = len(group_by)
    m = len(metrics)

    # table now is like:
    #        graph      preprocessing     defense      other_constraints      time       gap      opt
    #   0    gabriel          False         3.1f             none          1870.509043  4.259188    3
    #   1    delaunay         False         3.1f             none          1373.605318  4.841136    4
    #

    table = table.copy()
    # do not consider NaNs
    table[group_by] = table[group_by].fillna("")

    # resume_table is the data structure we will use to fill in with the aggregated values based on each table
    resume_table = {}
    # iterarrows to iterate over indexes(_) and rows(row)
    for _, row in table.iterrows():
        # create the resume_table table where each rows contains all the runs for the same experiments (i.e. the seed runs)
        # (row[blocks],) create a simple tuple with only row[blocks]
        key = (row[blocks],) + tuple(row[c] for c in group_by)
        resume_table[key] = row

    configs = list(table[group_by].drop_duplicates().itertuples(index=False, name=None))

    # calculate the order based on the group_by order
    rank = []
    for j in range(k):
        order = {}
        for config in configs:
            order.setdefault(config[j], len(order))
        rank.append(order)
        
    # e.g: rank will be
    # [{5.3: 0, 6.0: 1, 7.0: 2}, {False: 0, True: 1}, {10: 0, 20: 1, 30: 2}]
    # we want (5.3, False, 10) = (0, 0, 0), then (5.3, False, 20) = (0, 0, 1) and so on
    configs.sort(key=lambda config: tuple(rank[j][config[j]] for j in range(k)))

    # Find best metrics
    best = {}
    if highlight:
        for key in metrics:
            # find min/max/none as evaluation metrics (times and opts)
            rule = METRICS[key][3]
            for b in final_blocks:
                # select the column of graph g of a particular key (metric)
                metric_column = table.loc[table[blocks] == b, key] 
                # check if rule non None and no values are Nan
                if rule and metric_column.notna().any():
                    if rule == "min":
                        best[(key, b)] = metric_column.min() 
                    else:
                        best[(key, b)] = metric_column.max()
    
    # specify the column structure
    # e.g. if k=3, m=4, len(final_blocks)=2
    # => lll@{\\hspace{1.5em}}rrrr@{\\hspace{1.5em}}rrrr
    colspec = "l" * k + "".join("@{\\hspace{1.5em}}" + "r" * m for _ in final_blocks)


    lines = [f"\\begin{{tabular}}{{{colspec}}}"]

    # first line only to define the block names (first k cells blank, then name of blocks over the m metrics)
    first = [""]*k + [f"\\multicolumn{{{m}}}{{c}}{{{b.capitalize()}}}" for b in final_blocks]
    
    #  &&& final_block[0] over m cells & final_block[1] over m cells \\
    # \multicolumn{number of columns}{align (c for center)}{text} 
    lines.append(" & ".join(first) + " \\\\")

    # second row: name of the columns of the groups and the evaluated metrics
    names = [final_headers[c] for c in group_by]

    # third column in METRICS represents the value to write in the pdf
    # repeat the METRICS for each block (e.g. if two graphs)
    names += [METRICS[key][2] for _ in final_blocks for key in metrics]

    # header1 & header2 & header3 & metrics1_block1 & metrics2_block1 & metrics3_block1 & metrics4_block1
    # & metrics1_block2 & metrics2_block2 & metrics3_block2 & metrics4_block2 \\
    lines.append(" & ".join(names) + " \\\\")
    lines.append("\\midrule")

    # each configuration row
    # previous contains the previous config row (e.g. k=3 => [None, None, None])
    previous = [None]*k
    
    for config in configs:
        # e.g. config = (10, 1, 3)
        # print a line when the first config param change
        if previous[0] is not None and config[0] != previous[0]:
            lines.append("\\midrule[0.3pt]")

        # save group names
        cells = []
        changed = False
        # e.g. j=2, value=3
        for j, value in enumerate(config):
            changed = changed or value != previous[j]
            if not changed:
                # e.g. firefighters number change but no the fire numbers, save ""
                cells.append("") 
            elif group_by[j] in final_formatters:
                # if the value has to be format append the correspond formatters
                cells.append(final_formatters[group_by[j]](value))
            else:
                # or search for the escape latex
                cells.append(characters_escape_latex(value))
        # update previous
        previous = list(config)

        # save metrics
        rows = {b: resume_table.get((b,) + config) for b in final_blocks}
        
        for b in final_blocks:
            for key in metrics:
                if rows[b] is not None:
                    value = rows[b][key]  
                else:
                    value = float("nan")

                text = format_decimal_number(value, key)

                # highlight the best results
                if (key, b) in best and not pd.isna(value) and np.isclose(value, best[(key, b)]):
                    text = f"\\textbf{{{text}}}"

                # save numerical values of the metrics
                cells.append(text)

        # join the cells of the row
        lines.append(" & ".join(cells) + " \\\\")
 
    lines += ["\\end{tabular}"]
    body = "\n".join(lines)

    return body


# save .tex file and compile it in pdf 
# NOTE: need to install pdflatex
def save_table(table, save_path, group_by, **kwargs):
    
    with open(save_path + ".tex", "w") as file:
        file.write(to_latex(table, group_by, **kwargs))

    if shutil.which("pdflatex") is None:
        print("pdflatex not found!")
        return

    out_dir, name = os.path.split(save_path)

    tmp = os.path.join(out_dir, name + "_tmp")

    r"""
        
    Create:
        \documentclass[border=8pt]{standalone}
        \usepackage{booktabs}

        \begin{document}

        to_latex()

        \end{document}
    """

    with open(tmp + ".tex", "w") as file:
        file.write(
            "\\documentclass[border=8pt]{standalone}\n\\usepackage{booktabs}\n"
            "\\begin{document}\n" + 
            to_latex(table, group_by, **kwargs) + 
            "\n\\end{document}\n"
        )
    
    # compile latex file with pdflatex
    subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-output-directory", out_dir, tmp + ".tex"],
        check=True, 
        stdout=subprocess.DEVNULL
    )
    
    os.replace(tmp + ".pdf", save_path + ".pdf")
    
    for ext in (".aux", ".log", ".tex"):
        if os.path.exists(tmp + ext):
            os.remove(tmp + ext)