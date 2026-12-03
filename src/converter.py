def convert_status(game, T, b, d, *args):
    V = game.V
    
    burn = {i: min(t for t in range(T+1) if b[i, t].X > 0.5)
            for i in V if b[i, T].X > 0.5}
    defense = {i: min(t for t in range(1, T+1) if d[i, t].X > 0.5)
               for i in V if d[i, T].X > 0.5}
    return burn, defense

def convert_indicator(game, T, b_hat, d_hat, *args):
    V = game.V
    
    burn = {i: t for i in V for t in range(T+1) if b_hat[i, t].X > 0.5}
    defense = {i: t for i in V for t in range(1, T+1) if d_hat[i, t].X > 0.5}
    return burn, defense

def convert_firepath(game, T, x, d, *args):
    F = game.F
    V = game.V
    
    burn = {i: 0 for i in F}
    for (i, j, t), var in x.items():
        if var.X > 0.5:
            burn[j] = min(t, burn.get(j, t))
    defense = {i: min(t for t in range(1, T+1) if d[i, t].X > 0.5)
               for i in V if d[i, T].X > 0.5}
    return burn, defense

CONVERTERS = {
    "CFG": convert_status,
    "CF1": convert_indicator,
    "CF2": convert_firepath,
    "CVFG": convert_status,
    "CVF1": convert_indicator,
    "CVF2": convert_firepath
}