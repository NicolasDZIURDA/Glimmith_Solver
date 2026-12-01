from ._box import BoxRule


class NonBoxyRule(BoxRule):
    """Aucune région n'est un rectangle (un carré est un rectangle).

    Une région non rectangulaire a au moins 3 cases : un groupe de cases plus petit ne peut donc
    pas être découpé en régions valides."""

    def complete(self, box, count):
        return count != self.area(box)      # la région ne remplit pas toute sa boîte

    def accepts(self, mask):                # quand une autre règle fournit les régions (shape_bank)
        return not self.is_rectangle(mask)

    def region_count(self, comp):
        return None if comp.bit_count() >= 3 else 0


def build(ctx):
    return NonBoxyRule(ctx) if "non_boxy" in ctx.rule_types else None