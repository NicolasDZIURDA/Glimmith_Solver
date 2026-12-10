from . import Rule


def _sign_of(sign):
    """+1 : la région de la première case est plus grande ; -1 : elle est plus petite."""
    key = str(sign).strip().lower()
    if key in (">", "plus", "more", "greater", "gt"):
        return 1
    if key in ("<", "moins", "less", "fewer", "lt"):
        return -1
    raise ValueError(f"Sens d'inégalité inconnu : {sign!r} (attendu : \">\" ou \"<\")")


def _parse(raw):
    """Renvoie une liste de (case, case, sens) à partir de l'une des deux écritures :

        "inequality": {">": [[[0,0],[0,1]], [[2,1],[2,2]]], "<": [[[1,3],[1,4]]]}
        "inequality": [[[0,0],[0,1],">"], [[1,3],[1,4],"<"]]

    ">" : la région de la première case a plus de cases que celle de la seconde ; "<" : moins.
    """
    pairs = []
    if isinstance(raw, dict):
        for sign, items in raw.items():
            s = _sign_of(sign)
            for item in items:
                if len(item) != 2:
                    raise ValueError(f"Paire d'inégalité mal formée : {item!r} (attendu : [case, case])")
                pairs.append((tuple(item[0]), tuple(item[1]), s))
    elif isinstance(raw, list):
        for item in raw:
            if len(item) != 3:
                raise ValueError(f"Entrée d'inégalité mal formée : {item!r} (attendu : [case, case, \">\" ou \"<\"])")
            pairs.append((tuple(item[0]), tuple(item[1]), _sign_of(item[2])))
    else:
        raise ValueError('"inequality" doit être un objet ou une liste.')
    return pairs


class InequalityRule(Rule):
    """Pour chaque paire de cases (a, b) et un sens : les deux cases sont dans des régions
    différentes (l'inégalité est sur un mur), et la région de a a plus (">") ou moins ("<") de
    cases que celle de b.

    Comme gémeaux et delta, elle compare des régions sans les définir : elle se combine avec
    symbols, precision, shape_bank, area, polyomino, boxy..."""

    defines_regions = True

    def __init__(self, ctx, pairs):
        self.ctx = ctx
        self.pairs = []                     # (case dont la région est la plus grande, case dont la région est la plus petite)
        self.preferred_cells = 0
        for a, b, sign in pairs:
            ia, ib = ctx.idx.get(a), ctx.idx.get(b)
            if ia is None or ib is None or ia == ib or not (ctx.valid_mask >> ia & 1) \
                    or not (ctx.valid_mask >> ib & 1):
                self.unsatisfiable = True   # case hors puzzle, ou deux fois la même case
                continue
            big, small = (ia, ib) if sign > 0 else (ib, ia)
            # Régions différentes => conflit, exploité par le moteur dès la construction.
            ctx.conflict[ia] |= ctx.bit[ib]
            ctx.conflict[ib] |= ctx.bit[ia]
            self.pairs.append((big, small))
            self.preferred_cells |= ctx.bit[ia] | ctx.bit[ib]    # on construit d'abord les régions autour des paires

    def region_ok(self, region, chosen):
        bit = self.ctx.bit
        size = region.bit_count()
        for big, small in self.pairs:
            if region & bit[big]:
                for m in chosen:
                    if m & bit[small]:
                        if size <= m.bit_count():
                            return False
                        break
            elif region & bit[small]:
                for m in chosen:
                    if m & bit[big]:
                        if m.bit_count() <= size:
                            return False
                        break
        return True


def build(ctx):
    raw = ctx.puzzle.get("inequality")
    return InequalityRule(ctx, _parse(raw)) if raw else None