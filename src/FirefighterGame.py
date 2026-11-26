import networkx as nx
from src.graph_generation import getPoints, GabrielGraph, DelaunayGraph
import src.utils as utils
import src.models as models

class FirefighterGame:
    def __init__(self, n_points: int, seed: int=49, n_fires: int=1, n_firefighters: int=1, budget: float=None, graph_type: str="gabriel"):
        self.seed = seed
        self.points = getPoints(n_points, seed)
        if graph_type == "gabriel":
            self.G = GabrielGraph(self.points)
        else:
            self.G = DelaunayGraph(self.points)
        self.n_fires = n_fires
        self.n_firefighters = n_firefighters
        # Only in CVFG
        self.B = budget
        self._update_structure()

    def _update_structure(self):
        # get supplementary information of the generated graph
        self.V = list(self.G.nodes())
        self.N = {i: list(self.G.neighbors(i)) for i in self.V}
        self.F = utils.getF(self.G, self.n_fires)
        self.dist_F = nx.multi_source_dijkstra_path_length(self.G, self.F)
        if self.B is not None:
            self.c, self.v = utils.get_cost_value(self.V, self.F, self.seed)

    def densify(self, target_degree):
        self.G = utils.add_density_graph(self.G, self.points, target_degree)
        self._update_structure()

    def solve(self, model_name, T, **options):
        model_fn = models.optimization_problems[model_name]
        return model_fn(self, T, **options)