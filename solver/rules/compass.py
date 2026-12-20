
from . import Rule


DIRECTIONS = ("north", "south", "west", "east")


def _parse(raw):
    """Renvoie une liste de (cellule, direction, nombre).

    Formats acceptés :

    {
        "cell": [2, 2],
        "north": 3,
        "east": 2
    }

    ou

    {
        "cells": [[2, 2], [3, 3]],
        "north": 3,
        "east": 2
    }
    """

    if not isinstance(raw, list):
        raise ValueError('"compass" doit être une liste.')

    clues = []

    for item in raw:
        if not isinstance(item, dict):
            raise ValueError(f"Balise compass mal formée : {item!r}")

        if "cell" in item and "cells" in item:
            raise ValueError("Utiliser 'cell' ou 'cells', pas les deux.")

        if "cell" in item:
            cells = [item["cell"]]
        elif "cells" in item:
            cells = item["cells"]
        else:
            raise ValueError("Une balise compass doit contenir 'cell' ou 'cells'.")

        if not isinstance(cells, list) or not cells:
            raise ValueError("'cells' doit contenir au moins une cellule.")

        directions = [key for key in item if key not in ("cell", "cells")]

        if not directions:
            raise ValueError("Aucune direction indiquée.")

        for cell in cells:
            if (
                not isinstance(cell, (list, tuple))
                or len(cell) != 2
                or any(not isinstance(v, int) or isinstance(v, bool) for v in cell)
            ):
                raise ValueError(f"Coordonnées invalides : {cell!r}")

            cell = tuple(cell)

            for direction in directions:
                if direction not in DIRECTIONS:
                    raise ValueError(f"Direction compass inconnue : {direction!r}")

                count = item[direction]

                if (
                    not isinstance(count, int)
                    or isinstance(count, bool)
                    or count < 0
                ):
                    raise ValueError(f"Nombre invalide : {count!r}")

                clues.append((cell, direction, count))

    return clues


class CompassRule(Rule):
    """Impose un nombre exact de cases dans chaque demi-plan directionnel."""

    defines_regions = True

    def __init__(self, ctx, clues):
        self.ctx = ctx
        self.clues = []
        self.preferred_cells = 0

        for cell, direction, expected in clues:
            origin = ctx.idx.get(cell)

            if origin is None or not (ctx.valid_mask >> origin & 1):
                self.unsatisfiable = True
                continue

            r0, c0 = cell
            direction_mask = 0

            # Construction du demi-plan correspondant à la direction.
            for i in range(ctx.n):
                if not (ctx.valid_mask >> i & 1):
                    continue

                r, c = ctx.cells[i]

                if (
                    (direction == "north" and r < r0)
                    or (direction == "south" and r > r0)
                    or (direction == "west" and c < c0)
                    or (direction == "east" and c > c0)
                ):
                    direction_mask |= ctx.bit[i]

            # Vérification du nombre maximal de cases disponibles.
            if expected > direction_mask.bit_count():
                self.unsatisfiable = True
                continue

            self.clues.append((origin, direction_mask, expected))
            self.preferred_cells |= ctx.bit[origin]

    def region_ok(self, region, chosen):
        for origin, direction_mask, expected in self.clues:

            # On vérifie uniquement la région contenant la balise.
            if not (region & self.ctx.bit[origin]):
                continue

            actual = (region & direction_mask).bit_count()

            if actual != expected:
                return False

        return True


def build(ctx):
    raw = ctx.puzzle.get("compass")
    return CompassRule(ctx, _parse(raw)) if raw else None
