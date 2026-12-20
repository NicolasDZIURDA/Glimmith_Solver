
from . import Rule


def _parse(raw):
    """Renvoie une liste de (case_a, case_b, différence).

    Formats acceptés :

    "difference": {
        "3": [[[0,0],[0,1]]],
        "2": [[[2,1],[2,2]]]
    }

    ou

    "difference": [
        [[0,0],[0,1],3],
        [[2,1],[2,2],2]
    ]
    """
    pairs = []

    if isinstance(raw, dict):
        for difference, items in raw.items():
            try:
                diff = int(difference)
            except (TypeError, ValueError):
                raise ValueError(
                    f"Différence invalide : {difference!r}"
                )

            for item in items:
                if len(item) != 2:
                    raise ValueError(
                        f"Paire mal formée : {item!r} "
                        "(attendu : [case, case])"
                    )
                pairs.append((tuple(item[0]), tuple(item[1]), diff))

    elif isinstance(raw, list):
        for item in raw:
            if len(item) != 3:
                raise ValueError(
                    f"Entrée mal formée : {item!r} "
                    "(attendu : [case, case, différence])"
                )
            pairs.append((
                tuple(item[0]),
                tuple(item[1]),
                item[2]
            ))

    else:
        raise ValueError('"difference" doit être un objet ou une liste.')

    for a, b, diff in pairs:
        if not isinstance(diff, int) or isinstance(diff, bool) or diff < 0:
            raise ValueError(
                f"Différence invalide : {diff!r} (attendu : entier positif ou nul)"
            )

    return pairs


class DifferenceRule(Rule):
    """La différence de taille entre deux régions adjacentes est exacte."""

    defines_regions = True

    def __init__(self, ctx, pairs):
        self.ctx = ctx
        self.pairs = []
        self.preferred_cells = 0

        for a, b, diff in pairs:
            ia, ib = ctx.idx.get(a), ctx.idx.get(b)

            if (ia is None or ib is None or ia == ib
                    or not (ctx.valid_mask >> ia & 1)
                    or not (ctx.valid_mask >> ib & 1)):
                self.unsatisfiable = True
                continue

            # Les deux cases doivent appartenir à des régions différentes.
            ctx.conflict[ia] |= ctx.bit[ib]
            ctx.conflict[ib] |= ctx.bit[ia]

            self.pairs.append((ia, ib, diff))
            self.preferred_cells |= ctx.bit[ia] | ctx.bit[ib]

    def region_ok(self, region, chosen):
        bit = self.ctx.bit
        size = region.bit_count()

        for a, b, diff in self.pairs:
            if region & bit[a]:
                for m in chosen:
                    if m & bit[b]:
                        if abs(size - m.bit_count()) != diff:
                            return False
                        break

            elif region & bit[b]:
                for m in chosen:
                    if m & bit[a]:
                        if abs(size - m.bit_count()) != diff:
                            return False
                        break

        return True


def build(ctx):
    raw = ctx.puzzle.get("difference")
    return DifferenceRule(ctx, _parse(raw)) if raw else None
