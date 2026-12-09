EPS = 1e-3

def convert_status(game, T, b, d, *args):
    # for CFG and CVFG: take the first index when the variable is 1
    V = game.V

    burn = {i: None for i in V}
    defense = {i: None for i in V}

    for t in range(T+1):
        for i in V:
            if b[i, t].X >= 1-EPS and burn[i] is None:
                burn[i] = t
            if t>0 and d[i, t].X >= 1-EPS and defense[i] is None:
                defense[i] = t

    burn = {i: t for i, t in burn.items() if t is not None}
    defense = {i: t for i, t in defense.items() if t is not None}

    return burn, defense

def convert_indicator(game, T, b_hat, d_hat, *args):
    # for CFG and CVFG: take the index when the variable is 1
    V = game.V
    
    burn = {i: None for i in V}
    defense = {i: None for i in V}
    
    sum_b = {i: 0.0 for i in V}
    sum_d = {i: 0.0 for i in V}

    for t in range(T + 1):
        for i in V:
            sum_b[i] += b_hat[i, t].X
            if burn[i] is None and sum_b[i] >= 1 - EPS:
                burn[i] = t
            if t > 0:
                sum_d[i] += d_hat[i, t].X
                if defense[i] is None and sum_d[i] >= 1 - EPS:
                    defense[i] = t

    burn = {i: t for i, t in burn.items() if t is not None}
    defense = {i: t for i, t in defense.items() if t is not None}

    return burn, defense

def convert_firepath(game, T, x, d, *args):
    V = game.V
    
    burn = {i: None for i in V}
    defense = {i: None for i in V}

    for i in game.F:
        burn[i] = 0

    # sum only the components of the fire arriving to j
    arrived = {(j, t): 0.0 for j in V for t in range(1, T+1)}
    for (k, j, t), var in x.items():
        arrived[j, t] += var.X

    sum_b = {i: 0.0 for i in V}

    for t in range(1, T + 1):
        for i in V:
            sum_b[i] += arrived[i, t]
            # when the sum of the fire contributes is >= 1 - eps we can consider the node burned
            if burn[i] is None and sum_b[i] >= 1 - EPS:
                burn[i] = t
            # same for defense
            if defense[i] is None and d[i, t].X >= 1 - EPS:
                defense[i] = t

    burn = {i: t for i, t in burn.items() if t is not None}
    defense = {i: t for i, t in defense.items() if t is not None}

    return burn, defense

CONVERTERS = {
    "CFG": convert_status,
    "CF1": convert_indicator,
    "CF2": convert_firepath,
    "CVFG": convert_status,
    "CVF1": convert_indicator,
    "CVF2": convert_firepath
}