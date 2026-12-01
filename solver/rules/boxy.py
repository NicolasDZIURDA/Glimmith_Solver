from ._box import BoxRule


class BoxyRule(BoxRule):
    """Chaque région est un rectangle (un carré est un rectangle).

    Une boîte qui touche un trou, un mur, ou une case déjà prise par une autre région est
    abandonnée tout de suite : tout ce qu'elle contient doit finir dans la région.

    Seule, elle laisse les régions libres parmi les rectangles ; combinée à area et solitude,
    elle donne un Shikaku."""

    def __init__(self, ctx):
        super().__init__(ctx)
        self._boxes = {}                    # (ligne min, ligne max, colonne min, colonne max) -> masque, 0 si impossible

    def _mask(self, box):
        """Masque du rectangle, ou 0 s'il contient un trou ou deux cases séparées par un mur."""
        mask = self._boxes.get(box)
        if mask is None:
            ctx = self.ctx
            r0, r1, c0, c1 = box
            mask = 0
            for r in range(r0, r1 + 1):
                for c in range(c0, c1 + 1):
                    mask |= ctx.bit[r * ctx.width + c]
            m, ok = mask, not mask & ~ctx.valid_mask
            while ok and m:
                low = m & -m
                ok = not ctx.conflict[low.bit_length() - 1] & mask
                m ^= low
            mask = mask if ok else 0
            self._boxes[box] = mask
        return mask

    def add(self, box, i):
        box, forbid = super().add(box, i)
        if not self._mask(box):
            return None                     # la boîte contient un trou ou un mur
        return box, forbid

    def viable(self, box, count, reach):
        return not self._mask(box) & ~reach()       # tout le rectangle doit rester atteignable

    def complete(self, box, count):
        return count == self.area(box)

    def accepts(self, mask):                # quand une autre règle fournit les régions (shape_bank)
        return self.is_rectangle(mask)


def build(ctx):
    return BoxyRule(ctx) if "boxy" in ctx.rule_types else None