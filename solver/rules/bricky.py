from . import Rule


class BrickyRule(Rule):
    """Aux coins, les régions se rejoignent « en briques ».

    Un coin est l'angle commun à quatre cases voisines deux à deux (une grille 2x2). Deux interdits :

    1. Quatre zones différentes ne se rejoignent jamais en un même coin. Les cases hors puzzle
       (les trous) forment une zone de plus : un coin qui touche un trou et trois cases du puzzle
       est donc interdit si ces trois cases sont dans trois régions différentes.
    2. Une région ne touche pas un coin par deux cases seulement opposées en diagonale : si elle
       contient les deux cases d'une diagonale, elle doit aussi contenir au moins une des deux
       autres cases du coin (la case qui relie la diagonale). Contre des trous, cette case doit
       être une case du puzzle.

    Le second interdit ne dépend que de la région elle-même : il est vérifié pendant sa construction.
    Le premier compare des régions : il est vérifié quand elle est posée.

    Cette règle compare des régions sans les définir : elle se combine avec symbols, precision,
    shape_bank, area, polyomino, boxy..."""

    defines_regions = True

    def __init__(self, ctx):
        self.bit = ctx.bit
        self.blocks_of = [[] for _ in range(ctx.n)]        # case -> coins à quatre zones qui la touchent
        self.diagonals = [[] for _ in range(ctx.n)]        # case -> [(case opposée, masque des cases qui relient)]
        width = ctx.width
        for row in range(ctx.height - 1):
            for col in range(ctx.width - 1):
                a, b = row * width + col, row * width + col + 1
                c, d = (row + 1) * width + col, (row + 1) * width + col + 1
                inside = [i for i in (a, b, c, d) if ctx.valid_mask >> i & 1]
                if len(inside) >= 3:                       # 4 cases du puzzle, ou 3 et un trou (la zone hors puzzle)
                    for i in inside:
                        self.blocks_of[i].append(tuple(inside))
                for p, q, others in ((a, d, (b, c)), (b, c, (a, d))):
                    if ctx.valid_mask >> p & 1 and ctx.valid_mask >> q & 1:
                        link = sum(ctx.bit[o] for o in others if ctx.valid_mask >> o & 1)
                        self.diagonals[p].append((q, link))
                        self.diagonals[q].append((p, link))

    # --- construction d'une région : state = (cases déjà prises, diagonales en attente d'une case qui les relie) ---
    def start(self, i):
        return self.add((0, frozenset()), i)

    def add(self, state, i):
        mask, waiting = state
        mask |= self.bit[i]
        if waiting:
            waiting = frozenset(link for link in waiting if not link & self.bit[i])   # i relie des diagonales
        for opposite, link in self.diagonals[i]:
            if mask >> opposite & 1 and not link & mask:
                if not link:
                    return None                 # les deux autres cases sont des trous : rien ne peut relier
                waiting |= {link}
        return (mask, waiting), 0

    def viable(self, state, count, reach):
        waiting = state[1]
        if not waiting:
            return True
        r = reach()
        return all(link & r for link in waiting)    # chaque diagonale doit pouvoir être reliée

    def complete(self, state, count):
        return not state[1]

    def accepts(self, mask):                # quand une autre règle fournit les régions (shape_bank)
        m = mask
        while m:
            low = m & -m
            i = low.bit_length() - 1
            m ^= low
            for opposite, link in self.diagonals[i]:
                if i < opposite and mask >> opposite & 1 and not link & mask:
                    return False
        return True

    # --- comparaison des régions : pas de coin à quatre zones ---
    def region_ok(self, region, chosen):
        """Vérifie les coins que la région vient de toucher, une fois qu'elle est posée."""
        assigned = region
        for m in chosen:
            assigned |= m
        seen = set()
        m = region
        while m:
            low = m & -m
            i = low.bit_length() - 1
            m ^= low
            for block in self.blocks_of[i]:
                if block in seen:
                    continue
                seen.add(block)
                done = [c for c in block if assigned >> c & 1]
                if len(done) < 3:
                    continue
                owners = set()
                for c in done:
                    if region >> c & 1:
                        owners.add(-1)
                    else:
                        owners.add(next(k for k, mk in enumerate(chosen) if mk >> c & 1))
                # Trois cases (ou quatre) dans des régions toutes différentes : la quatrième case,
                # si elle reste à attribuer, sera forcément dans une nouvelle région ; et avec un
                # trou, trois régions différentes font déjà quatre zones avec la zone hors puzzle.
                if len(owners) == len(done):
                    return False
        return True


def build(ctx):
    return BrickyRule(ctx) if "bricky" in ctx.rule_types else None