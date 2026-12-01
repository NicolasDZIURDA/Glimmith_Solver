from . import Rule


class BoxRule(Rule):
    """Socle commun de boxy et non_boxy : suit la boîte englobante de la région en construction,
    c'est-à-dire (ligne min, ligne max, colonne min, colonne max).

    Une région est un rectangle quand elle remplit toute sa boîte, c'est-à-dire quand son nombre
    de cases est égal à la surface de sa boîte."""

    defines_regions = True

    def __init__(self, ctx):
        self.ctx = ctx
        self.row = [i // ctx.width for i in range(ctx.n)]
        self.col = [i % ctx.width for i in range(ctx.n)]

    @staticmethod
    def area(box):
        return (box[1] - box[0] + 1) * (box[3] - box[2] + 1)

    def start(self, i):
        return self.add(None, i)

    def add(self, box, i):
        r, c = self.row[i], self.col[i]
        if box is None:
            return (r, r, c, c), 0
        return (min(box[0], r), max(box[1], r), min(box[2], c), max(box[3], c)), 0

    def is_rectangle(self, mask):
        """Vrai si les cases de `mask` remplissent exactement leur boîte englobante."""
        rows, cols, m = [], [], mask
        while m:
            low = m & -m
            i = low.bit_length() - 1
            rows.append(self.row[i])
            cols.append(self.col[i])
            m ^= low
        return len(rows) == (max(rows) - min(rows) + 1) * (max(cols) - min(cols) + 1)