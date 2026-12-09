# Advancing Firefighter games - Mathematical Optimisation project

Project for the Mathematical Optimisation exam. I implemented in Python with Gurobi the models from the paper:

> Baldomero-Naranjo, Kalcsics, Rodríguez-Chía, Wedderburn – *Advancing firefighter games: novel integer programming formulations and the cost-value model*, Annals of Operations Research (2026).

In the firefighter game a fire starts from some nodes of a graph and at each time step it spreads to the neighbours. At each step some nodes can be defended, and a defended node never burns. The goal is to minimise the number of burned nodes. The paper studies two versions:

- **classic**: at each step at most d nodes can be defended;
- **cost-value**: each node has a defence cost and a value, there is a budget per time step, and the goal is to minimise the total burned value.


## Structure

```
figures/
    test/
    scalability/

results/
    test/
    scalability/

src/
  - configurations.py        configuration of all the experiments

  - converter.py             gets from the solution the time each node burns or is defended

  - FirefighterGame.py       class            representing an instance (graph, fires, budget) and solving it

  - graph_generation.py      support function for graph generations

  - graph_status.py          struct for graph status in animations

  - models.py                all the Gurobi models

  - run.py                   runs the experiments and saves the results to CSV

  - tables_configuration.py  settings of each table

  - tables.py                builds the LaTeX/PDF tables from the CSV files

  - utils.py                 helper functions (bounds on T, preprocessing, costs, plots, animations)

test.py                    tests on small instances (tables 1–15 and animations)

scalability.py             scalability analysis
```

## Requirements

- Python 3.10 or newer
- Gurobi with a valid licence (the free pip licence only works for the smallest instances)
- The libraries in `requirements.txt`:

```bash
pip install -r requirements.txt
```

- `pdflatex`, only to compile the tables to PDF.

## How to run

Tests on small instances (tables and animations):

```bash
python test.py
```

Scalability analysis:

```bash
python scalability.py
```


Results are saved to CSV after every run, so if the execution stops nothing already computed is lost. At the end the PDF tables and the scalability plots (time, solved instances, number of variables and constraints) are generated.

## Notes

- All experiments use `Threads = 1`, so that running times are comparable.
- The largest scalability experiments take several hours. Instances with 200 nodes are not included because they ran out of memory on my PC.