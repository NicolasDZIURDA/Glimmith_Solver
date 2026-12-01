from .mingle_shape import MingleShapeRule


class SizeSeparationRule(MingleShapeRule):
    """Deux régions voisines (qui partagent un côté) n'ont pas la même taille.

    C'est mingle_shape avec la taille à la place de la forme, plus une anticipation : quand les
    cases indiquées imposent une taille (area, polyomino), on évite de construire une région
    qui aurait la taille d'une région voisine déjà posée."""
    
    defines_regions = True

    def __init__(self, ctx):
        super().__init__(ctx)
        self.ctx = ctx
        self.clue_size = {}                 # case -> taille imposée par une indication
        self.by_size = {}                   # taille -> masque des cases qui l'imposent
        self.touching = {}                  # case -> tailles (en bits) des régions voisines déjà posées

    def _signature(self, mask):
        return mask.bit_count()

    def ready(self):
        self.clue_size = self.ctx.clue_sizes
        for i, size in self.clue_size.items():
            self.by_size[size] = self.by_size.get(size, 0) | self.ctx.bit[i]

    def begin(self, chosen):
        """Pour chaque case voisine d'une région déjà posée : la taille de cette région est interdite."""
        touching = {}
        for m in chosen:
            size_bit = 1 << m.bit_count()
            nb = self._neighbors(m)
            while nb:
                low = nb & -nb
                x = low.bit_length() - 1
                touching[x] = touching.get(x, 0) | size_bit
                nb ^= low
        self.touching = touching            # neuf à chaque appel : les états en gardent une référence

    # --- construction d'une région : state = (voisines, tailles interdites, taille imposée, cases) ---
    def start(self, i):
        return self.add((self.touching, 0, 0, 0), i)

    def add(self, state, i):
        touching, banned, required, mask = state
        mask |= self.ctx.bit[i]
        forbid = 0
        new = touching.get(i, 0) & ~banned
        if new:
            banned |= new
            while new:                      # une case qui impose une taille interdite n'a plus sa place ici
                low = new & -new
                forbid |= self.by_size.get(low.bit_length() - 1, 0)
                new ^= low
        need = self.clue_size.get(i, 0)
        if need:
            required = need
        if required and banned >> required & 1:
            return None                     # la taille imposée est celle d'une région voisine
        return (touching, banned, required, mask), forbid

    def complete(self, state, count):
        banned, mask = state[1], state[3]
        if banned >> count & 1:
            return False                    # région de la même taille qu'une voisine déjà posée
        # Une case voisine qui impose cette taille serait dans une région voisine de même taille.
        return not self._neighbors(mask) & self.by_size.get(count, 0)


def build(ctx):
    return SizeSeparationRule(ctx) if "size_separation" in ctx.rule_types else None