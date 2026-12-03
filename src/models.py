import gurobipy as gp
from gurobipy import GRB
import src.utils as utils	
import math

def CFG(game, T, relax="none", alpha=0.7, preprocessing=False, defense="3.1f", other_constraints=["3.1e"]):

    assert 0 <= alpha <= 1, "alpha must be in [0,1]"
    assert relax == "defense" or relax == "fires" or relax == "none", "relax must be equal to defense, fires or none"
    assert isinstance(preprocessing, bool), "preprocessing must be True or False"
    assert defense == "3.1f" or defense == "3.2" or defense == "aggregated", "defense must include one of the following constraints: 3.1f or 3.2"

    V = game.V
    F = game.F
    N = game.N
    n_firefighters = game.n_firefighters

    m = gp.Model("CFG")

    vtype_b = GRB.BINARY
    vtype_d = GRB.BINARY

    # relax none or one of the variables
    if relax == "defense":
        vtype_d = GRB.CONTINUOUS
    elif relax == "fires":
        vtype_b = GRB.CONTINUOUS

    # 3.1i
    b = m.addVars(V, range(T+1), vtype=vtype_b, lb=0, ub=1, name="b")
    d = m.addVars(V, range(T+1), vtype=vtype_d, lb=0, ub=1, name="d")

    m.addConstrs(
        (b[i, t-1] <= b[i, t] for i in V for t in range(1, T+1)),
        name="3.1b"
    )

    m.addConstrs(
        (d[i, t-1] <= d[i, t] for i in V for t in range(1, T+1)),
        name="3.1c"
    )

    m.addConstrs(
        (b[i, t-1] <= b[j, t] + d[j, t] for i in V for j in N[i] for t in range(1, T+1)),
        name="3.1d"
    )

    if "3.1e" in other_constraints:
        m.addConstrs(
            (b[i, t] + d[i, t] <= 1 for i in V for t in range(1, T+1)),
            name="3.1e"
        )
    
    if "3.1e_alpha" in other_constraints:
        m.addConstrs(
            (b[i, t] + d[i, t] <= 1 for i in V for t in range(1, math.ceil(alpha*T)+1)),
            name="3.1e_alpha"
        )

    if "3.4" in other_constraints:
        m.addConstrs(
            (b[i, T] + d[i, T] <= 1 for i in V),
            name="3.4"
        )

    if defense == "3.1f":
        m.addConstrs(
            (gp.quicksum(d[i, t] - d[i, t-1] for i in V) <= n_firefighters for t in range(1, T+1)),
            name="3.1f"
        )
    
    if defense in ("3.2", "aggregated"):
        m.addConstrs(
            (gp.quicksum(d[i, t] for i in V) <= n_firefighters*t for t in range(1, T+1)),
            name="3.2"
        )

    # 3.1g, 3.1h
    for i in V:
        # fix nodes in F to burn in t=0 (3.1g)
        if i in F:
            b[i, 0].lb = 1
        # fix defense to 0 for t=0 (3.1h)
        d[i, 0].ub = 0
    
    # preprocessing
    if preprocessing:
        b = utils.preprocessing_CFG(game, T, b)

    # 3.1a
    m.setObjective(gp.quicksum(b[i, T] for i in V), GRB.MINIMIZE)

    #m.optimize()

    return m, b, d


def CF1(game, T, relax="none", alpha=0.7, preprocessing=True, defense="3.5b", other_constraints=[]):

    assert 0 <= alpha <= 1, "alpha must be in [0,1]"
    assert relax == "defense" or relax == "fires" or relax == "none", "relax must be equal to defense, fires or none"
    assert isinstance(preprocessing, bool), "preprocessing must be True or False"
    assert defense == "3.5b" or defense == "3.6" or defense == "aggregated", "defense must include one of the following constraints: 3.5b or 3.6"

    V = game.V
    F = game.F
    N = game.N
    n_firefighters = game.n_firefighters

    m = gp.Model("CF1")

    vtype_b_hat = GRB.BINARY
    vtype_d_hat = GRB.BINARY

    # relax none or one of the variables
    if relax == "defense":
        vtype_d_hat = GRB.CONTINUOUS
    elif relax == "fires":
        vtype_b_hat = GRB.CONTINUOUS

    b_hat = m.addVars(V, range(T+1), vtype=vtype_b_hat, lb=0, ub=1, name="b_hat")
    d_hat = m.addVars(V, range(T+1), vtype=vtype_d_hat, lb=0, ub=1, name="d_hat")

    if defense == "3.5b":
        # max n_firefighters set each time step
        m.addConstrs(
            (gp.quicksum(d_hat[i, t] for i in V) <= n_firefighters for t in range(1, T+1)),
            name="3.5b"
        )
    
    # vertex j adjacent to i burning at t-1 must be defended or burn at time t
    m.addConstrs(
        (gp.quicksum(b_hat[i, r] for r in range(0, t)) <= gp.quicksum(b_hat[j, r] 
        for r in range(0, t+1)) + gp.quicksum(d_hat[j, r] for r in range(1, t+1)) 
        for i in V for j in N[i] for t in range(1, T+1)),
        name="3.5c"
    )

    if defense in ("3.6", "aggregated"):
        # aggregate constraint for the maximum number of defenders per time step
        m.addConstrs(
            (gp.quicksum(gp.quicksum(d_hat[i, r] for r in range(1, t+1)) for i in V) <= t*n_firefighters for t in range(1, T+1)),
            name="3.6"
        )

    if "3.7" in other_constraints:
        # a vertex can burn for the first time only at one t
        m.addConstrs(
            (gp.quicksum(b_hat[i, r] for r in range(0, t+1)) <= 1 for i in V for t in range(0, T+1)),
            name="3.7_1"
        )
        
        # a vertex can be defended for the first time only at one t
        m.addConstrs(
            (gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1 for i in V for t in range(1, T+1)),
            name="3.7_2"
        )

    if "3.7_alpha" in other_constraints:
        # a vertex can burn for the first time only at one t (alpha formulation to reduce the total number of inequalities)
        m.addConstrs(
            (gp.quicksum(b_hat[i, r] for r in range(0, t+1)) <= 1 for i in V for t in range(0, math.ceil(alpha*(T))+1)),
            name="alpha3.7_1"
        )
        
        # a vertex can be defended for the first time only at one t (alpha formulation to reduce the total number of inequalities)
        m.addConstrs(
            (gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1 for i in V for t in range(1, math.ceil(alpha*(T))+1)),
            name="alpha3.7_2"
        )

    if "3.8" in other_constraints:
        # a vertex can be defended or burn, not both for each time t
        m.addConstrs(
            (gp.quicksum(b_hat[i, r] for r in range(0, t+1)) + gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1 for i in V for t in range(0, T+1)),
            name="3.8"
        )

    if "3.8_alpha" in other_constraints:
        # a vertex can be defended or burn, not both for each time t (alpha formulation to reduce the total number of inequalities)
        m.addConstrs(
            (gp.quicksum(b_hat[i, r] for r in range(0, t+1)) + gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1 for i in V for t in range(0, math.ceil(alpha*(T))+1)),
            name="alpha3.8"
        )

    if "3.9" in other_constraints:
        m.addConstrs(
            (gp.quicksum(b_hat[i, t] for t in range(0, T+1)) <= 1 for i in V),
            name="3.9_1"
        )
    
        m.addConstrs(
            (gp.quicksum(d_hat[i, t] for t in range(1, T+1)) <= 1 for i in V),
            name="3.9_2"
        )

    if "3.10" in other_constraints:
        m.addConstrs(
            (gp.quicksum(b_hat[i, t] for t in range(0, T+1)) + gp.quicksum(d_hat[i, t] for t in range(1, T+1)) <= 1 for i in V),
            name="3.10"
        )


    # 3.5d -> set vertices in F to burn at t=0
    for i in F:
        b_hat[i, 0].lb = 1
    
    # preprocessing -> set b[i, t]=0 for t<dist(i,j) where j in F
    if preprocessing:
        b_hat = utils.preprocessing_CFG(game, T, b_hat)

    # 3.5a -> minimize the sum of vertices that starts burning at t for all t and for all i in V
    m.setObjective(gp.quicksum(gp.quicksum(b_hat[i, t] for t in range(0, T+1)) for i in V), GRB.MINIMIZE)

    return m, b_hat, d_hat


def CF2(game, T, relax="none", alpha=0.7, beta=0.5, preprocessing=True, defense="3.1f", other_constraints=[]):

    assert 0 <= alpha <= 1, "alpha must be in [0,1]"
    assert 0 <= beta <= 1, "beta must be in [0,1]"
    assert relax == "defense" or relax == "fires" or relax == "none", "relax must be equal to defense, fires or none"
    assert isinstance(preprocessing, bool), "preprocessing must be True or False"
    assert defense == "3.1f" or defense == "3.2" or defense == "aggregated", "defense must include one of the following constraints: 3.1f or 3.2"

    V = game.V
    F = game.F
    N = game.N
    n_firefighters = game.n_firefighters

    m = gp.Model("CF2")

    vtype_x = GRB.BINARY
    vtype_d = GRB.BINARY

    # relax none or one of the variables
    if relax == "defense":
        vtype_d = GRB.CONTINUOUS
    elif relax == "fires":
        vtype_x = GRB.CONTINUOUS

    # x_ij^t is 1 if the fire spreads from vertex i to j at time t
    x = m.addVars(((i, j, t) for i in V for j in N[i] for t in range(1, T+1)), 
    lb=0, ub=1, vtype=vtype_x, name="x")
    d = m.addVars(V, range(T+1), lb=0, ub=1, vtype=vtype_d, name="d")

    m.addConstrs(
        (d[i, t-1] <= d[i, t] for i in V for t in range(1, T+1)),
        name="3.1c"
    )

    if defense == "3.1f":
        m.addConstrs(
            (gp.quicksum(d[i, t] - d[i, t-1] for i in V) <= n_firefighters for t in range(1, T+1)),
            name="3.1f"
        )

    if defense in ("3.2", "aggregated"):
        # substitute 3.1f
        m.addConstrs(
            (gp.quicksum(d[i, t] for i in V) <= n_firefighters*t for t in range(1, T+1)),
            name="3.2"
        )

    # 3.1h
    for i in V:
        # fix defense to 0 for t=0 (3.1h)
        d[i, 0].ub = 0

    # case for t=1: vertices adjacent to F must be defended at t=1 or the fire will burn them
    # TODO: modify function call
    m.addConstrs(
        (1 <= d[i, 1] + gp.quicksum(x[k, i, 1] for k in (set(N[i]) & set(F))) for i in (set(utils.get_N_set(F, game.G))-set(F))),
        name="3.11b"
    )

    # case for t>=2: 
        # -take all the nodes not in F, compute their neighborhood N(i)
        # -if the fire reaches i at time t-1
            # -then at t the fires spread to j (neighbors of i)
            # -or the node is already defended (d_j^t)
            # -or it has been already burned by others nodes (neighbors of the neighbors of i)
    m.addConstrs(
        (gp.quicksum(x[k, i, t-1] for k in set(N[i]) - {j}) <= x[i, j, t] + d[j, t] + 
        gp.quicksum(gp.quicksum(x[k, j, r] for k in (set(N[j])-set({i}))) 
        for r in range(max(1, t-2),t+1)) for i in (set(V)-set(F)) 
        for j in N[i] if j not in F for t in range(2, T+1)),
        name="3.11c"
    ) # Ho aggiunto j not in F!!!! Prepara spiegazione relativa all'infeasibility del problema

    # 3.11d -> no spontaneous ignition constraint
    for i in (set(V)-set(F)):
        for j in utils.get_N(i, game.G):
            x[i, j, 1].ub = 0

    # 3.11e -> no spontaneous ignition constraint
    m.addConstrs(
        (x[i, j, t] <= gp.quicksum(x[k, i, t-1] for k in (set(N[i])-set({j}))) 
        for i in (set(V)-set(F)) for j in N[i] for t in range(2, T+1)),
        name="3.11e"
    )


    if "3.12_alpha" in other_constraints:
        # add 3.12alpha
        m.addConstrs(
            (d[i, t] + gp.quicksum(gp.quicksum(x[k, i, r] for k in N[i]) 
            for r in range(1, t+1)) <= 1 for i in V for t in range(1, math.ceil(alpha*T)+1)),
            name="3.12_alpha"
        )

    if "3.13" in other_constraints:
        m.addConstrs(
            (d[i, T] + gp.quicksum(gp.quicksum(x[k, i, t] for k in N[i]) 
            for t in range(1, T+1)) <= 1 for i in V),
            name="3.13"
        )

    if "3.15" in other_constraints:
        m.addConstrs(
            (beta*d[i, T] + (1-beta)*d[j, T] + gp.quicksum(x[i, j, t] for t in range(1, T+1))
            + gp.quicksum(x[j, i, t] for t in range(1, T+1)) <= 1 for (i,j) in game.E),
            name="3.15"
        )

    if preprocessing:
        # preprocessing
        x = utils.preprocessing_CF2(game, T, x)


    # 3.11a -> minimize the number of vertices the fire spreads to
    m.setObjective(gp.quicksum(gp.quicksum(gp.quicksum(x[i, j, t] for t in range(1, T+1)) for j in utils.get_N(i, game.G)) for i in V), GRB.MINIMIZE)

    return m, x, d

def CVFG(game, T, relax="none", alpha=0.1, preprocessing=False, defense="4.1e", monotone=["4.1c"], other_constraints=[]):

    V = game.V
    N = game.N
    F = game.F
    c = game.c
    v = game.v
    B = game.B


    assert 0 <= alpha <= 1, "alpha must be in [0,1]"
    assert relax == "defense" or relax == "fires" or relax == "none", "relax must be equal to defense, fires or none"
    assert isinstance(preprocessing, bool), "preprocessing must be True or False"
    assert defense == "4.1e" or defense == "4.2", "defense must use 4.1e or 4.2"

    m = gp.Model("CVFG_improved")

    vtype_b = GRB.BINARY
    vtype_d = GRB.BINARY

    # relax none or one of the variables
    if relax == "defense":
        vtype_d = GRB.CONTINUOUS
    elif relax == "fires":
        vtype_b = GRB.CONTINUOUS

    # 4.1i
    b = m.addVars(V, range(0, T+1), vtype=vtype_b, lb=0, ub=1, name="b")
    # 4.1j
    d = m.addVars(V, range(1, T+1), vtype=vtype_d, lb=0, ub=1, name="d")
    # total amount of defense budget spent on vertex i up to and including time t
    # 4.1k
    s = m.addVars(V, range(0, T+1), vtype=GRB.CONTINUOUS, lb=0,
    ub={(i, t): c[i] for i in V for t in range(0, T+1)}, 
    name="s")

    # 4.1b
    m.addConstrs(
        (b[i, t-1] <= b[i, t] for i in V for t in range(1, T+1)),
        name="4.1b"
    )

    if "4.1c" in monotone:
        # 4.1c
        m.addConstrs(
            (d[i, t-1] <= d[i, t] for i in V for t in range(2, T+1)),
            name="4.1c"
        )

    # 4.1d
    m.addConstrs(
        (b[i, t-1] <= b[j, t] + d[j, t] for i in V for j in N[i] for t in range(1, T+1)),
        name="4.1d"
    )

    if defense == "4.1e":
        # 4.1e: max B defensive budget per timestep
        m.addConstrs(
            (gp.quicksum(s[i, t] - s[i, t-1] for i in V) <= B for t in range(1, T+1)),
            name="4.1e"
        )
        # 4.1g -> no node starts with spent defensive budget
        for i in V:
            s[i, 0].ub = 0

    if defense == "4.2":
        # 4.2: max B defensive budget per timestep
        m.addConstrs(
            (gp.quicksum(s[i, t] for i in V) <= t*B for t in range(1, T+1)),
            name="4.2"
        )

    # 4.1f: dsufficient defensive budget spent on the node
    m.addConstrs(
        (c[i]*d[i, t] <= s[i, t] for i in V for t in range(1, T+1)),
        name="4.1f"
    )

    if "4.3" in other_constraints:
        m.addConstrs(
            (b[i, t] + d[i, t] <= 1 for i in V for t in range(1, T+1)),
            name="4.3"
        )

    if "4.3_alpha" in other_constraints:
        m.addConstrs(
            (b[i, t] + d[i, t] <= 1 for i in V for t in range(1, math.ceil(alpha*T)+1)),
            name="4.3_alpha"
        )
    
    if "4.4" in other_constraints:
        m.addConstrs(
            (b[i, T] + d[i, T] <= 1 for i in V),
            name="4.4"
        )

    if "4.5" in monotone:
        m.addConstrs(
            (s[i, t-1] <= s[i, t] for i in V for t in range(1, T+1)),
            name="4.5"
        )

    if "4.6" in other_constraints:
        m.addConstrs((s[i, T] == c[i] * d[i, T] for i in V), name="4.6")

    if "4.7" in other_constraints:
        k = utils.get_largest_k(c, B, len(V), len(F), T)
        m.addConstrs(
            (gp.quicksum(d[i, t] for i in V) <= k[t] for t in range(1, T+1)),
            name="4.7"
        )

    # 4.1h
    for i in F:
        b[i, 0].lb = 1

    if preprocessing:
        b = utils.preprocessing_b(game, T, b)

    # 4.1a -> minimize the value of burning vertices
    m.setObjective(gp.quicksum(v[i]*b[i, T] for i in V), GRB.MINIMIZE)

    return m, b, d, s

def CVF1(game, T,relax="none", alpha=0.1, preprocessing=False, defense="4.1e", other_constraints=[]):
    
    V = game.V
    N = game.N
    F = game.F
    c = game.c
    v = game.v
    B = game.B

    assert 0 <= alpha <= 1, "alpha must be in [0,1]"
    assert relax == "defense" or relax == "fires" or relax == "none", "relax must be equal to defense, fires or none"
    assert isinstance(preprocessing, bool), "preprocessing must be True or False"
    assert defense == "4.1e" or defense == "4.2", "defense must use 4.1e or 4.2"

    m = gp.Model("CVF1")

    vtype_b = GRB.BINARY
    vtype_d = GRB.BINARY

    # relax none or one of the variables
    if relax == "defense":
        vtype_d = GRB.CONTINUOUS
    elif relax == "fires":
        vtype_b = GRB.CONTINUOUS

    # 3.5e
    b_hat = m.addVars(V, range(T+1), vtype=vtype_b, lb=0, ub=1, name="b_hat")
    # 3.5f
    d_hat = m.addVars(V, range(1, T+1), vtype=vtype_d, lb=0, ub=1, name="d_hat")
    # total amount of defense budget spent on vertex i up to and including time t
    # 4.1k
    s = m.addVars(V, range(0, T+1), vtype=GRB.CONTINUOUS, lb=0,
    ub={(i, t): c[i] for i in V for t in range(0, T+1)}, 
    name="s")

    # vertex j adjacent to i burning at t-1 must be defended or burn at time t
    m.addConstrs(
        (gp.quicksum(b_hat[i, r] for r in range(0, t)) <= gp.quicksum(b_hat[j, r] 
        for r in range(0, t+1)) + gp.quicksum(d_hat[j, r] for r in range(1, t+1)) 
        for i in V for j in N[i] for t in range(1, T+1)),
        name="3.5c"
    )

    # 3.5d -> set vertices in F to burn at t=0
    for i in F:
        b_hat[i, 0].lb = 1

    # 4.1g -> no node starts with spent defensive budget
    for i in V:
        s[i, 0].ub = 0

    if defense == "4.1e":
        m.addConstrs((gp.quicksum(s[i, t] - s[i, t-1] for i in V) <= B
                      for t in range(1, T+1)), name="4.1e")

    if defense == "4.2":
        m.addConstrs((gp.quicksum(s[i, t] for i in V) <= t * B
                      for t in range(1, T+1)), name="4.2")
    
    m.addConstrs(
        (c[i]*gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= s[i, t] for i in V for t in range(1, T+1)),
        name="4.8b"
    )

    if "4.3" in other_constraints:
        m.addConstrs((gp.quicksum(b_hat[i, r] for r in range(0, t+1)) + 
                        gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1
                      for i in V for t in range(1, T+1)), name="4.3")

    if "4.3_alpha" in other_constraints:
        m.addConstrs((gp.quicksum(b_hat[i, r] for r in range(0, t+1)) + 
                        gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1
                      for i in V for t in range(1, math.ceil(alpha * T) + 1)), name="4.3_alpha")

    if "3.7" in other_constraints:
        # a vertex can burn for the first time only at one t
        m.addConstrs(
            (gp.quicksum(b_hat[i, r] for r in range(0, t+1)) <= 1 for i in V for t in range(0, T+1)),
            name="3.7_1"
        )
        
        # a vertex can be defended for the first time only at one t
        m.addConstrs(
            (gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1 for i in V for t in range(1, T+1)),
            name="3.7_2"
        )

    if "3.7_alpha" in other_constraints:
        # a vertex can burn for the first time only at one t (alpha formulation to reduce the total number of inequalities)
        m.addConstrs(
            (gp.quicksum(b_hat[i, r] for r in range(0, t+1)) <= 1 for i in V for t in range(0, math.ceil(alpha*(T))+1)),
            name="alpha3.7_1"
        )
        
        # a vertex can be defended for the first time only at one t (alpha formulation to reduce the total number of inequalities)
        m.addConstrs(
            (gp.quicksum(d_hat[i, r] for r in range(1, t+1)) <= 1 for i in V for t in range(1, math.ceil(alpha*(T))+1)),
            name="alpha3.7_2"
        )

    if "4.4" in other_constraints:
        m.addConstrs((gp.quicksum(b_hat[i, r] for r in range(0, T+1)) + 
                    gp.quicksum(d_hat[i, r] for r in range(1, T+1)) <= 1 
                    for i in V), name="4.4")

    if "4.6" in other_constraints:
        m.addConstrs((s[i, T] == c[i] * gp.quicksum(d_hat[i, r] 
        for r in range(1, T+1)) for i in V), name="4.6")

    if "4.7" in other_constraints:
        k = utils.get_largest_k(c, B, len(V), len(F), T)
        m.addConstrs((gp.quicksum(gp.quicksum(d_hat[i, r] for r in range(1, t+1))
             for i in V) <= k[t] for t in range(1, T+1)), name="4.7")

    if preprocessing:
        b_hat = utils.preprocessing_CFG(game, T, b_hat)

    # 4.8a -> minimize the value of burning vertices
    m.setObjective(gp.quicksum(v[i]*b_hat[i, t] for i in V for t in range(0, T+1)), GRB.MINIMIZE)


    return m, b_hat, d_hat, s

def CVF2(game, T,relax="none", alpha=0.1, beta=0.5, preprocessing=False, defense="4.1e", monotone=["4.1c"], other_constraints=[]):
    V = game.V
    N = game.N
    F = game.F
    c = game.c
    v = game.v
    B = game.B

    assert 0 <= alpha <= 1, "alpha must be in [0,1]"
    assert relax == "defense" or relax == "fires" or relax == "none", "relax must be equal to defense, fires or none"
    assert isinstance(preprocessing, bool), "preprocessing must be True or False"
    assert defense == "4.1e" or defense == "4.2", "defense must use 4.1e or 4.2"

    m = gp.Model("CVF2")

    vtype_x = GRB.BINARY
    vtype_d = GRB.BINARY

    # relax none or one of the variables
    if relax == "defense":
        vtype_d = GRB.CONTINUOUS
    elif relax == "fires":
        vtype_x = GRB.CONTINUOUS

    # x_ij^t is 1 if the fire spreads from vertex i to j at time t
    x = m.addVars(((i, j, t) for i in V for j in N[i] for t in range(1, T+1)), 
    lb=0, ub=1, vtype=vtype_x, name="x")
    d = m.addVars(V, range(0, T+1), lb=0, ub=1, vtype=vtype_d, name="d")
    # total amount of defense budget spent on vertex i up to and including time t
    # 4.1k
    s = m.addVars(V, range(0, T+1), vtype=GRB.CONTINUOUS, lb=0,
    ub={(i, t): c[i] for i in V for t in range(0, T+1)}, 
    name="s")

    # case for t=1: vertices adjacent to F must be defended at t=1 or the fire will burn them
    m.addConstrs(
        (1 <= d[i, 1] + gp.quicksum(x[k, i, 1] for k in (set(N[i]) & set(F))) for i in (set(utils.get_N_set(F, game.G))-set(F))),
        name="3.11b"
    )

    # case for t>=2: 
        # -take all the nodes not in F, compute their neighborhood N(i)
        # -if the fire reaches i at time t-1
            # -then at t the fires spread to j (neighbors of i)
            # -or the node is already defended (d_j^t)
            # -or it has been already burned by others nodes (neighbors of the neighbors of i)
    m.addConstrs(
        (gp.quicksum(x[k, i, t-1] for k in set(N[i]) - {j}) <= x[i, j, t] + d[j, t] + 
        gp.quicksum(gp.quicksum(x[k, j, r] for k in (set(N[j])-set({i}))) 
        for r in range(max(1, t-2),t+1)) for i in (set(V)-set(F)) 
        for j in N[i] if j not in F for t in range(2, T+1)),
        name="3.11c"
    )

    # 3.11d -> no spontaneous ignition constraint
    for i in (set(V)-set(F)):
        for j in N[i]:
            x[i, j, 1].ub = 0

    # 3.11e -> no spontaneous ignition constraint
    m.addConstrs(
        (x[i, j, t] <= gp.quicksum(x[k, i, t-1] for k in (set(N[i])-set({j}))) 
        for i in (set(V)-set(F)) for j in N[i] for t in range(2, T+1)),
        name="3.11e"
    )

    if "4.1c" in monotone:
        m.addConstrs((d[i, t-1] <= d[i, t] for i in V for t in range(1, T+1)), name="4.1c")
    
    if "4.5" in monotone:
        m.addConstrs((s[i, t-1] <= s[i, t] for i in V for t in range(1, T+1)), name="4.5")


    # max B defensive budget per timestep
    if defense == "4.1e":
        m.addConstrs(
            (gp.quicksum(s[i, t] - s[i, t-1] for i in V) <= B for t in range(1, T+1)),
            name="4.1e"
        )

    if defense == "4.2":
        m.addConstrs((gp.quicksum(s[i, t] for i in V) <= t * B
                      for t in range(1, T+1)), name="4.2")

    # dsufficient defensive budget spent on the node
    m.addConstrs(
        (c[i]*d[i, t] <= s[i, t] for i in V for t in range(1, T+1)),
        name="4.1f"
    )

    if "4.4" in other_constraints:
        m.addConstrs((d[i, T] + gp.quicksum(x[k, i, r] for k in N[i] for r in range(1, T+1)) <= 1 
        for i in V), name="4.4")

    if "4.6" in other_constraints:
        m.addConstrs((s[i, T] == c[i] * d[i, T] for i in V), name="4.6")
    
    if "4.7" in other_constraints:
        k = utils.get_largest_k(c, B, len(V), len(F), T)
        m.addConstrs((gp.quicksum(d[i, t] for i in V) <= k[t] for t in range(1, T+1)), name="4.7")


    # 4.1g -> no node starts with spent defensive budget
    for i in V:
        s[i, 0].ub = 0

    # 4.9a -> minimize the value of burning vertices
    m.setObjective(gp.quicksum(gp.quicksum(gp.quicksum(v[j]*x[i, j, t] for t in range(1, T+1)) 
    for j in N[i]) for i in V), GRB.MINIMIZE)


    if preprocessing:
        x = utils.preprocessing_CF2(game, T, x)

    return m, x, d, s

optimization_problems = {
    "CFG": CFG,
    "CF1": CF1,
    "CF2": CF2,
    "CVFG": CVFG,
    "CVF1": CVF1,
    "CVF2": CVF2
}