from . import Rule

class VertexDegreeRule(Rule):
    """Règle générique sur le degré des sommets (bords).
    
    forbidden = {3}          → Loopy seul
    forbidden = {4}          → Bricky seul
    forbidden = {3, 4}       → Loopy + Bricky
    """

    defines_regions = True

    def __init__(self, ctx, forbidden={3}):
        self.n = ctx.n
        self.forbidden = forbidden
        self.blocks = []
        self.blocks_of = [[] for _ in range(ctx.n)]

        width, height = ctx.width, ctx.height

        for row in range(height + 1):
            for col in range(width + 1):
                around = (
                    (row - 1, col - 1),
                    (row - 1, col),
                    (row, col),
                    (row, col - 1),
                )

                sectors = []
                present = []
                for cell in around:
                    if cell in ctx.idx and (ctx.valid_mask >> ctx.idx[cell]) & 1:
                        idx = ctx.idx[cell]
                        sectors.append(idx)
                        present.append(idx)
                    else:
                        sectors.append(None)

                if len(present) < 2:
                    continue

                block_id = len(self.blocks)
                self.blocks.append(tuple(sectors))

                for i in present:
                    self.blocks_of[i].append(block_id)

    def region_ok(self, region, chosen):
        owner = [-3] * self.n
        for k, mk in enumerate(chosen):
            m = mk
            while m:
                low = m & -m
                i = low.bit_length() - 1
                owner[i] = k
                m ^= low

        m = region
        while m:
            low = m & -m
            i = low.bit_length() - 1
            owner[i] = -1
            m ^= low

        seen = set()
        m = region
        while m:
            low = m & -m
            i = low.bit_length() - 1
            m ^= low

            for bid in self.blocks_of[i]:
                if bid in seen:
                    continue
                seen.add(bid)

                sectors = self.blocks[bid]
                labels = []
                free = 0
                for s in sectors:
                    if s is None:
                        labels.append(-2)
                    else:
                        o = owner[s]
                        if o == -3:
                            free += 1
                        labels.append(o)

                if free:
                    continue

                transitions = (labels[0] != labels[1]) + \
                              (labels[1] != labels[2]) + \
                              (labels[2] != labels[3]) + \
                              (labels[3] != labels[0])

                if transitions in self.forbidden:
                    return False

        return True