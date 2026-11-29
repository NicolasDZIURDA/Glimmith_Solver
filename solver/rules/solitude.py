from . import Rule


class SolitudeRule(Rule):
    """Chaque région contient une et une seule case indiquée.

    Les cases indiquées sont celles que les autres règles marquent d'un symbole : un nombre
    (area), une icône de palissade (palisade), une forme imposée (polyomino). Les symboles de
    couleur de la règle symbols n'en font pas partie. Il y a donc autant de régions que de cases
    indiquées, et chaque case de la grille appartient à la région d'une seule d'entre elles."""

    defines_regions = True
    needs_clues = True

    def __init__(self, ctx):
        self.ctx = ctx
        self.bit = ctx.bit

    @property
    def preferred_cells(self):
        return self.ctx.clue_cells          # on construit d'abord les régions autour des indications

    # --- construction d'une région : state = 1 si elle a déjà sa case indiquée, sinon 0 ---
    def start(self, i):
        return self.add(0, i)

    def add(self, has, i):
        clues = self.ctx.clue_cells
        if clues >> i & 1:
            if has:
                return None                     # une deuxième case indiquée dans la région
            return 1, clues & ~self.bit[i]      # toutes les autres indications sont interdites
        return has, 0

    def viable(self, has, count, reach):
        return bool(has) or bool(reach() & self.ctx.clue_cells)

    def complete(self, has, count):
        return bool(has)

    def accepts(self, mask):
        return (mask & self.ctx.clue_cells).bit_count() == 1

    def region_count(self, comp):
        """Un groupe de cases contient autant de régions que de cases indiquées (aucune : impossible)."""
        return (comp & self.ctx.clue_cells).bit_count()


def build(ctx):
    return SolitudeRule(ctx) if "solitude" in ctx.rule_types else None