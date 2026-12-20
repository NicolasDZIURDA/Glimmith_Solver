from . import Rule


def _corner_of(block):
    """Le coin commun à quatre cases formant un carré 2x2, sous la forme (ligne, colonne) :
    le coin en haut à gauche de la case (ligne, colonne), qui est la case en bas à droite du carré."""
    try:
        cells = [(c[0], c[1]) for c in block]
    except (TypeError, IndexError):
        raise ValueError(f"Coin de watchtower mal formé : {block!r} (attendu : quatre cases [ligne, colonne])")
    rows, cols = sorted({r for r, c in cells}), sorted({c for r, c in cells})
    if (len(cells) != 4 or len(set(cells)) != 4 or len(rows) != 2 or len(cols) != 2
            or rows[1] != rows[0] + 1 or cols[1] != cols[0] + 1):
        raise ValueError(f"Un coin de watchtower est un carré de quatre cases voisines : {block!r}")
    return rows[1], cols[1]


def _parse(raw):
    """Renvoie une liste de (cellules, nombre de régions)."""

    towers = []

    if not isinstance(raw, list):
        raise ValueError('"watchtower" doit être une liste.')

    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Chaque groupe watchtower doit être un objet.")

        n = item.get("count")
        cells_list = item.get("cells")

        if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 4:
            raise ValueError(f"Nombre de régions invalide : {n!r}")

        if not isinstance(cells_list, list):
            raise ValueError('"cells" doit être une liste.')

        for cells in cells_list:
            if not isinstance(cells, list) or not 1 <= len(cells) <= 4:
                raise ValueError(
                    f"Une watchtower doit contenir entre 1 et 4 cellules : {cells!r}"
                )

            for cell in cells:
                if (
                    not isinstance(cell, (list, tuple))
                    or len(cell) != 2
                    or any(
                        not isinstance(v, int) or isinstance(v, bool)
                        for v in cell
                    )
                ):
                    raise ValueError(f"Coordonnée invalide : {cell!r}")

            if len({tuple(cell) for cell in cells}) != len(cells):
                raise ValueError(f"Cellules dupliquées : {cells!r}")

            towers.append((tuple(tuple(cell) for cell in cells), n))

    return towers


class WatchtowerRule(Rule):
    """Sur certains coins, le nombre de régions différentes qui les touchent est imposé.

    Un coin est le point commun à quatre cases. Les cases hors puzzle (trous, ou au-delà de la
    grille) forment une zone de plus, comme pour bricky ; le paramètre "outside": false de la règle
    les ignore et ne compte alors que les régions.

    Comme gémeaux ou delta, elle compare des régions : elle se combine avec symbols, precision,
    shape_bank, area, polyomino, boxy... Seule, elle laisse les régions libres."""

    defines_regions = True

    def __init__(self, ctx, towers):
        self.ctx = ctx
        self.towers = []                    # (cases du puzzle autour du coin, 1 s'il y a du hors-puzzle compté, nombre)
        self.towers_of = [[] for _ in range(ctx.n)]
        self.preferred_cells = 0            # on construit d'abord les régions autour des coins imposés
        seen = {}
        for cells, n in towers:
            indices = []

            for cell in cells:
                if cell not in ctx.idx:
                    raise ValueError(f"Cellule watchtower hors grille : {cell}")

                i = ctx.idx[cell]

                if not (ctx.valid_mask >> i & 1):
                    raise ValueError(f"Cellule watchtower invalide : {cell}")

                indices.append(i)

            cells = tuple(indices)

            lowest = 1 if cells else 0
            highest = len(cells)

            if not lowest <= n <= highest:
                self.unsatisfiable = True
                continue

            k = len(self.towers)
            self.towers.append((cells, 0, n))

            for i in cells:
                self.towers_of[i].append(k)
                self.preferred_cells |= ctx.bit[i]

    def region_ok(self, region, chosen):
        """Vérifie les coins que la région vient de toucher, une fois qu'elle est posée.

        Les régions déjà posées sont terminées : une case du coin pas encore attribuée sera dans une
        nouvelle région (une seule au mieux, autant que de cases au plus)."""
        assigned = region
        for m in chosen:
            assigned |= m
        checked = set()
        m = region
        while m:
            low = m & -m
            i = low.bit_length() - 1
            m ^= low
            for k in self.towers_of[i]:
                if k in checked:
                    continue
                checked.add(k)
                cells, _, n = self.towers[k]
                owners, free = set(), 0
                for c in cells:
                    if region >> c & 1:
                        owners.add(-1)
                    elif assigned >> c & 1:
                        owners.add(next(j for j, mj in enumerate(chosen) if mj >> c & 1))
                    else:
                        free += 1
                lowest = len(owners) + (1 if free else 0)
                highest = len(owners) + free
                if not lowest <= n <= highest:
                    return False
        return True


def build(ctx):
    rules = [r for r in ctx.puzzle["rules"] if r.get("type") == "watchtower"]

    if not rules or not ctx.puzzle.get("watchtower"):
        return None

    towers = _parse(ctx.puzzle["watchtower"])

    return WatchtowerRule(ctx, towers)