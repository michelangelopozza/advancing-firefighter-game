import networkx as nx
from src.graph_generation import getPoints, GabrielGraph, DelaunayGraph
import src.utils as utils
import src.models as models
from src.converter import CONVERTERS
import gurobipy as gp
from gurobipy import GRB

class FirefighterGame:
    def __init__(
        self, 
        n_points: int=10, 
        seed: int=49, 
        n_fires: int=1, 
        n_firefighters: int=1, 
        budget: float=None, 
        graph_type: str="gabriel"
    ):

        self.seed = seed
        self.points = getPoints(n_points, seed)
        self.graph_type = graph_type
        
        if graph_type == "gabriel":
            self.G = GabrielGraph(self.points)
        else:
            self.G = DelaunayGraph(self.points)
        
        self.n_fires = n_fires
        self.n_firefighters = n_firefighters
        
        # Only in CVFG
        self.B = budget
        
        self.degree = self._get_degree
        self._update_structure()

    @property
    def _get_degree(self):
        degrees = dict(self.G.degree())
        return sum(degrees.values())/len(degrees)

    def _update_structure(self):
        # get supplementary information of the generated graph
        self.V = list(self.G.nodes())
        self.E = list(self.G.edges())
        self.N = {i: list(self.G.neighbors(i)) for i in self.V}
        self.F = utils.getF(self.G, self.n_fires)
        
        self.dist_F = nx.multi_source_dijkstra_path_length(self.G, self.F)
        
        if self.B is not None:
            self.c, self.v = utils.get_cost_value(self.V, self.F, self.seed + 394)

    def densify(self, target_degree):
        self.G = utils.add_density_graph(self.G, self.points, target_degree, self.seed)
        # after "densification" the information of the graph must be update
        self._update_structure()

    def get_T_opt(self):
        if not self.burn:
            return float("nan")

        # last time instant when a node catch fire
        last_fire = max(self.burn.values())

        # find all the defense nodes in which there are neighbors that are burning
        last_defense = []
        for i, t in self.defense.items():
            neighboors_of_defense_node = [k in self.burn for k in self.N[i]]
            if i not in self.burn and any(neighboors_of_defense_node):
                last_defense.append(t)
        
        available_T_opt = [last_fire] + last_defense

        return max(available_T_opt)

    def solve(self, model_name, T, time_limit=300, **options):
        m, *variables = models.optimization_problems[model_name](self, T, **options)

        m.Params.OutputFlag = 0
        m.Params.TimeLimit = time_limit
        # 1 threads to have a fair comparison, as the paper
        m.Params.Threads = 1
        m.optimize()

        self.burn = {}
        self.defense = {}
        self.spent = {}

        if m.SolCount > 0:
            self.burn, self.defense = CONVERTERS[model_name](self, T, *variables)
            if self.B is not None:
                s = variables[-1]
                self.spent = {(i, t): var.X for (i, t), var in s.items()}
        return m