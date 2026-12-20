from ._vertex_degree import VertexDegreeRule

def build(ctx):
    return VertexDegreeRule(ctx, forbidden={4})