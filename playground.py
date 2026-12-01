import numpy as np
import networkx as nx
import src.utils as utils
import matplotlib.pyplot as plt
import src.models as models
from src.graph_generation import getPoints, DelaunayGraph, GabrielGraph
from src.FirefighterGame import FirefighterGame

vals = np.column_stack((
        np.random.uniform(0, 10, 10),
        np.random.uniform(0, 10, 10)
    ))

keys = np.zeros(10).astype(int)
for i in range(10):
    keys[i] = i

e = zip(keys, vals)
d = dict(e)
print(d)

points = getPoints(10, 45)
G = GabrielGraph(points)
V = list(G.nodes())
distances = dict(nx.all_pairs_shortest_path_length(G))
F = utils.getF(G, 1)
T = 10

# fig, ax = plt.subplots(figsize=(8,8))
# utils.plot_graph(ax, G, points, "Gabriel Graph")
# plt.show()

# m, b, d = models.CFG(G, T, 1, F)

N = utils.get_N(9, G)
print(N)
print(F)
print(set(N) & set(F))

print(G.edges())

print(V[0])

c, v = utils.get_cost_value(V, F, 45)
B = utils.get_defense_budget(n_firefighters=1)

utils.get_largest_r(c, B, 10)

array = ["aa", "bb"]
print("a" in array)
print(*array)

fig, ax = plt.subplots(figsize=(8,8))
utils.plot_graph(ax, G, points, "Gabriel Graph")
plt.show()
degrees = dict(G.degree())
avg_degree = sum(degrees.values())/len(degrees)
print(avg_degree)

G = utils.add_density_graph(G, points, 9)
fig, ax = plt.subplots(figsize=(8,8))
utils.plot_graph(ax, G, points, "Gabriel Graph denser")
plt.show()

degrees = dict(G.degree())
avg_degree = sum(degrees.values())/len(degrees)
print(avg_degree)


fg1 = FirefighterGame(10, 20, 1, 1, graph_type="gabriel")
fig, ax = plt.subplots(figsize=(8,8))
utils.plot_graph(ax, fg1.G, fg1.points, "Gabriel Graph")
plt.show()

print(fg1.degree)

a = "bbb"
print(a)
print(isinstance((a,), tuple))