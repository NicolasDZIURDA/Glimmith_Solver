import string
import math
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle
from matplotlib.patches import Circle
from matplotlib.patches import Polygon
from matplotlib.patches import Wedge
from matplotlib.collections import LineCollection
from pathlib import Path

def display_solution(puzzle, solution):
    """Affiche les régions dans le terminal et crée solution.png."""
    grid = [list(row) for row in puzzle["grid"]]
    height = len(grid)
    width = len(grid[0])

    fig, ax = plt.subplots(figsize=(width, height))
    cmap = plt.colormaps["tab20"]
    
    valid_cells = {
    (r, c)
    for r in range(height)
    for c in range(width)
    if grid[r][c] == "."
    }

    contours = []

    for r, c in valid_cells:
        # Bord supérieur
        if (r - 1, c) not in valid_cells:
            contours.append([(c, height - r), (c + 1, height - r)])

        # Bord inférieur
        if (r + 1, c) not in valid_cells:
            contours.append([
                (c, height - 1 - r),
                (c + 1, height - 1 - r)
            ])

        # Bord gauche
        if (r, c - 1) not in valid_cells:
            contours.append([
                (c, height - 1 - r),
                (c, height - r)
            ])

        # Bord droit
        if (r, c + 1) not in valid_cells:
            contours.append([
                (c + 1, height - 1 - r),
                (c + 1, height - r)
            ])

    ax.add_collection(
        LineCollection(contours, colors="black", linewidths=4)
    )

    walls = {
        frozenset((tuple(a), tuple(b)))
        for a, b in (puzzle.get("walls", []) or [])
    }
    
    for index, region in enumerate(solution):

        for r, c in region:
            ax.add_patch(Rectangle(
                (c, height - 1 - r),
                1, 1,
                facecolor=cmap(index % 20),
                edgecolor="black",
                linewidth=1,
            ))

    for r in range(height):
        for c in range(width):
            if grid[r][c] == "#":
                x = c
                y = height - 1 - r

                ax.add_patch(Rectangle(
                    (x, y),
                    1, 1,
                    facecolor="lightgray",
                    edgecolor="black",
                ))

                # Croix dans la case
                ax.plot(
                    [x, x + 1],
                    [y, y + 1],
                    color="black",
                    linewidth=1.5
                )

                ax.plot(
                    [x, x + 1],
                    [y + 1, y],
                    color="black",
                    linewidth=1.5
                )
                
    for wall in walls:
        a, b = tuple(wall)
        r1, c1 = a
        r2, c2 = b

        if r1 == r2:
            # Séparation verticale entre deux colonnes.
            x = max(c1, c2)
            y = height - 1 - r1
            ax.plot(
                [x, x], [y, y + 1],
                color="black", linewidth=4,
                solid_capstyle="butt",
            )
        else:
            # Séparation horizontale entre deux lignes.
            x = c1
            y = height - max(r1, r2)
            ax.plot(
                [x, x + 1], [y, y],
                color="black", linewidth=4,
                solid_capstyle="butt",
            )
    
    # Affichage murs gemini et delta
    draw_gemini_delta_walls(ax, puzzle)
            
    symbols = puzzle.get("symbols") or {}
    symbol_chars = {
        "red": "R",
        "blue": "B",
        "yellow": "Y",
        "green": "G",
        "purple": "P"
    }
         
    # Affichage des symboles
    for symbol_type, positions in symbols.items():
        char = symbol_chars.get(symbol_type, "?")

        for r, c in positions:
            ax.text(
                c + 0.5,
                height - r - 0.5,
                char,
                ha="center",
                va="center",
                fontsize=16,
                fontweight="bold"
            )
            
    # Affichage des polyominos imposés
    for rule in puzzle.get("polyomino", []):
        shape = rule["shape"]

        for cell in rule["cells"]:
            draw_polyomino(
                ax,
                tuple(cell),
                shape,
                height
            )
            
    # Affichage des surfaces
    draw_area(ax, puzzle, height)
    
    # Affichage des palissades
    draw_palisade(ax, puzzle, height)
    
    # Affichage des inégalités
    draw_inequality(ax, puzzle, height)
    
    # Affichage des différences
    draw_difference(ax, puzzle, height)
    
    # Affichage des tours de guet
    draw_watchtower(ax, puzzle, height)

    # Affichage des boussoles
    draw_compass(ax, puzzle, height)

    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect("equal")
    ax.axis("off")
    
    Path("solutions").mkdir(parents=True, exist_ok=True)

    plt.savefig(
        f"./solutions/solution_{puzzle.get('name', 'sans_nom')}.png",
        dpi=200,
        bbox_inches="tight",
        pad_inches=0
    )
    plt.close(fig)
    
def draw_gemini_delta_walls(ax, puzzle):
    height = len(puzzle["grid"])
    active_rules = {rule["type"] for rule in puzzle["rules"]}

    symbols = {
        "gemini": "♊",
        "delta": "δ",
    }

    for rule_type, symbol in symbols.items():
        if rule_type not in active_rules:
            continue

        # Style selon le type de mur
        if rule_type == "gemini":
            text_color = "black"
            background_color = "white"
        else:
            text_color = "white"
            background_color = "black"

        for wall in puzzle.get(rule_type, []):
            (r1, c1), (r2, c2) = wall

            x = (c1 + c2) / 2 + 0.5
            y = height - ((r1 + r2) / 2 + 0.5)

            ax.text(
                x,
                y,
                symbol,
                ha="center",
                va="center",
                fontsize=9,
                color=text_color,
                fontweight="bold",
                bbox=dict(
                    facecolor=background_color,
                    edgecolor="black",
                    linewidth=2,
                    boxstyle="square,pad=0.5"
                ),
                zorder=10
            )

            if r1 == r2:
                # Mur vertical
                ax.plot(
                    [x, x],
                    [y - 0.5, y + 0.5],
                    color="black",
                    linewidth=4,
                    solid_capstyle="butt",
                    zorder=9
                )
            else:
                # Mur horizontal
                ax.plot(
                    [x - 0.5, x + 0.5],
                    [y, y],
                    color="black",
                    linewidth=4,
                    solid_capstyle="butt",
                    zorder=9
                )

def draw_polyomino(ax, cell, shape, height, color="black"):
    r, c = cell

    x0 = c
    y0 = height - 1 - r

    max_r = max(p[0] for p in shape) + 1
    max_c = max(p[1] for p in shape) + 1

    # Taille maximale pour conserver une marge dans la cellule
    scale = min(0.6 / max_c, 0.6 / max_r)

    shape_width = max_c * scale
    shape_height = max_r * scale

    offset_x = x0 + (1 - shape_width) / 2
    offset_y = y0 + (1 - shape_height) / 2

    for sr, sc in shape:
        ax.add_patch(Rectangle(
        (
            offset_x + sc * scale,
            offset_y + (max_r - 1 - sr) * scale
        ),
        scale,
        scale,
        facecolor="white",
        edgecolor="black",
        linewidth=0.5,
        zorder=5
    ))

def draw_area(ax, puzzle, height):
    """Affiche les tailles de régions indiquées dans le puzzle."""
    for area, positions in puzzle.get("area", {}).items():
        for r, c in positions:
            ax.text(
                c + 0.5,
                height - r - 0.5,
                str(area),
                ha="center",
                va="center",
                fontsize=25,
                color="white",
                fontweight="bold",
                zorder=10,
                path_effects=[
                    pe.Stroke(linewidth=1, foreground="black"),
                    pe.Normal()
                ]
            )
            
def draw_palisade(ax, puzzle, height):
    """Affiche les motifs de palissade à l'intérieur des cellules."""

    sides = {
        "top":    ((0.25, 0.75), (0.75, 0.75)),
        "right":  ((0.75, 0.75), (0.75, 0.25)),
        "bottom": ((0.75, 0.25), (0.25, 0.25)),
        "left":   ((0.25, 0.25), (0.25, 0.75)),
    }

    patterns = {
        "closed":   ["top", "right", "bottom", "left"],
        "corner":   ["bottom", "right"],
        "straight": ["left", "right"],
        "open":     [],
        "tee":      ["bottom"],
        "dead_end": ["right", "bottom", "left"],
    }

    corner_length = 0.05

    for motif, positions in puzzle.get("palisade", {}).items():
        for r, c in positions:
            x = c
            y = height - r - 1

            # Coordonnées des coins
            corners = {
                "tl": (x + 0.25, y + 0.75),
                "tr": (x + 0.75, y + 0.75),
                "br": (x + 0.75, y + 0.25),
                "bl": (x + 0.25, y + 0.25),
            }

            side_corners = {
                "top": ("tl", "tr"),
                "right": ("tr", "br"),
                "bottom": ("br", "bl"),
                "left": ("bl", "tl"),
            }

            closed = patterns.get(motif, [])

            # Dessin des côtés
            for side, (p1, p2) in side_corners.items():
                a = corners[p1]
                b = corners[p2]

                if side in closed:
                    # Côté fermé : trait épais
                    ax.plot(
                        [a[0], b[0]],
                        [a[1], b[1]],
                        color="black",
                        linewidth=3,
                        solid_capstyle="projecting",
                        zorder=10
                    )
                else:
                    # Côté ouvert : uniquement les deux petits coins
                    if side == "top":
                        segments = [
                            (a, (a[0] + corner_length, a[1])),
                            ((b[0] - corner_length, b[1]), b)
                        ]
                    elif side == "right":
                        segments = [
                            (a, (a[0], a[1] - corner_length)),
                            ((b[0], b[1] + corner_length), b)
                        ]
                    elif side == "bottom":
                        segments = [
                            (a, (a[0] - corner_length, a[1])),
                            ((b[0] + corner_length, b[1]), b)
                        ]
                    else:
                        segments = [
                            (a, (a[0], a[1] + corner_length)),
                            ((b[0], b[1] - corner_length), b)
                        ]

                    for start, end in segments:
                        ax.plot(
                            [start[0], end[0]],
                            [start[1], end[1]],
                            color="black",
                            linewidth=1.5,
                            solid_capstyle="projecting",
                            zorder=10
                        )

            ax.plot(
                x + 0.5,
                y + 0.5,
                marker="o",
                markersize=2.5,
                color="black",
                zorder=10
            )
            
def draw_inequality(ax, puzzle, height):
    """Affiche les inégalités entre deux cellules dans un petit cercle."""

    for symbol, pairs in puzzle.get("inequality", {}).items():
        for pos1, pos2 in pairs:
            r1, c1 = pos1
            r2, c2 = pos2

            # Centre des deux cellules
            x1, y1 = c1 + 0.5, height - r1 - 0.5
            x2, y2 = c2 + 0.5, height - r2 - 0.5

            # Milieu entre les deux cellules
            x = (x1 + x2) / 2
            y = (y1 + y2) / 2

            # Cercle blanc avec contour noir
            circle = Circle(
                (x, y),
                radius=0.18,
                facecolor="white",
                edgecolor="black",
                linewidth=1.2,
                zorder=10
            )
            ax.add_patch(circle)

            # Angle entre les deux cellules
            angle = math.degrees(math.atan2(y2 - y1, x2 - x1))

            # Symbole au centre du cercle
            ax.text(
                x, y,
                symbol,
                ha="center",
                va="center",
                fontsize=11,
                fontweight="bold",
                color="black",
                rotation=angle,
                rotation_mode="anchor",
                zorder=10
            )
            
            # Dessiner le mur entre les deux cellules
            if r1 == r2:  # Cellules côte à côte
                wall_x = max(c1, c2)
                wall_y = height - r1 - 1

                ax.plot(
                    [wall_x, wall_x],
                    [wall_y, wall_y + 1],
                    color="black",
                    linewidth=4,
                    solid_capstyle="butt",
                    zorder=9
                )

            else:  # Cellules l'une au-dessus de l'autre
                wall_x = c1
                wall_y = height - max(r1, r2)

                ax.plot(
                    [wall_x, wall_x + 1],
                    [wall_y, wall_y],
                    color="black",
                    linewidth=4,
                    solid_capstyle="butt",
                    zorder=9
                )
                
def draw_difference(ax, puzzle, height):
    """Affiche les différences de taille entre deux régions dans un losange."""

    raw = puzzle.get("difference", [])

    # Accepte les deux formats JSON
    pairs = []

    if isinstance(raw, dict):
        for difference, items in raw.items():
            for pos1, pos2 in items:
                pairs.append((pos1, pos2, str(difference)))

    elif isinstance(raw, list):
        for pos1, pos2, difference in raw:
            pairs.append((pos1, pos2, str(difference)))

    for pos1, pos2, value in pairs:
        r1, c1 = pos1
        r2, c2 = pos2

        # Centre des deux cellules
        x1, y1 = c1 + 0.5, height - r1 - 0.5
        x2, y2 = c2 + 0.5, height - r2 - 0.5

        # Milieu entre les deux cellules
        x = (x1 + x2) / 2
        y = (y1 + y2) / 2

        # Taille du losange
        radius = 0.23

        # Losange blanc avec contour noir
        diamond = Polygon(
            [
                (x, y + radius),
                (x + radius, y),
                (x, y - radius),
                (x - radius, y)
            ],
            closed=True,
            facecolor="white",
            edgecolor="black",
            linewidth=1.2,
            zorder=10
        )
        ax.add_patch(diamond)

        # Nombre au centre
        ax.text(
            x, y,
            value,
            ha="center",
            va="center",
            fontsize=10,
            fontweight="bold",
            color="black",
            zorder=11
        )

        # Dessiner le mur entre les deux cellules
        if r1 == r2:
            wall_x = max(c1, c2)
            wall_y = height - r1 - 1

            ax.plot(
                [wall_x, wall_x],
                [wall_y, wall_y + 1],
                color="black",
                linewidth=4,
                solid_capstyle="butt",
                zorder=9
            )

        else:
            wall_x = c1
            wall_y = height - max(r1, r2)

            ax.plot(
                [wall_x, wall_x + 1],
                [wall_y, wall_y],
                color="black",
                linewidth=4,
                solid_capstyle="butt",
                zorder=9
            )

def draw_watchtower(ax, puzzle, height):
    """Affiche les watchtowers sous forme de cercles avec 1 à 4 points."""

    watchtowers = puzzle.get("watchtower", [])

    for group in watchtowers:
        count = group["count"]

        for cells in group["cells"]:
            # Coordonnées des centres des cellules
            centers = [
                (c + 0.5, height - r - 0.5)
                for r, c in cells
            ]

            # Le coin est à l'intersection des cases.
            # On récupère les limites communes des cellules.
            x = sum(p[0] for p in centers) / len(centers)
            y = sum(p[1] for p in centers) / len(centers)

            # Pour les configurations partielles, le centre moyen
            # ne correspond pas nécessairement au coin.
            # On utilise les coordonnées des cellules pour retrouver
            # l'intersection commune.
            rows = [r for r, c in cells]
            cols = [c for r, c in cells]

            x = min(cols) + (1 if len(set(cols)) > 1 else 0)
            y = height - min(rows) - (1 if len(set(rows)) > 1 else 0)

            radius = 0.17

            # Cercle blanc
            circle = Circle(
                (x, y),
                radius=radius,
                facecolor="white",
                edgecolor="black",
                linewidth=1,
                zorder=20
            )
            ax.add_patch(circle)

            # Positions des points selon leur nombre
            dot_positions = {
                1: [(0, 0)],
                2: [(-0.055, 0.055), (0.055, -0.055)],
                3: [(-0.055, 0.055), (0, 0), (0.055, -0.055)],
                4: [
                    (-0.055, 0.055),
                    (0.055, 0.055),
                    (-0.055, -0.055),
                    (0.055, -0.055)
                ]
            }

            for dx, dy in dot_positions[count]:
                dot = Circle(
                    (x + dx, y + dy),
                    radius=0.018,
                    facecolor="black",
                    edgecolor="black",
                    zorder=21
                )
                ax.add_patch(dot)
                
def draw_compass(ax, puzzle, height):
    """Affiche une croix fine en X avec quatre secteurs circulaires blancs."""

    directions = {
        "north": (45, 135, 90),
        "east": (-45, 45, 0),
        "south": (-135, -45, -90),
        "west": (135, 225, 180)
    }

    for item in puzzle.get("compass", []):
        cells = item.get("cells", [item["cell"]] if "cell" in item else [])

        for r, c in cells:
            x = c + 0.5
            y = height - r - 0.5

            # Rayon extérieur des secteurs
            radius = 0.38

            # Secteurs blancs partant du centre
            for direction, (start, end, angle) in directions.items():
                if direction not in item:
                    continue

                sector = Wedge(
                    (x, y),
                    radius,
                    start,
                    end,
                    facecolor="white",
                    edgecolor="black",
                    linewidth=0.8,
                    zorder=10
                )
                ax.add_patch(sector)

                # Position du chiffre au milieu du secteur
                theta = math.radians(angle)
                text_radius = radius * 0.68

                px = x + math.cos(theta) * text_radius
                py = y + math.sin(theta) * text_radius

                ax.text(
                    px, py,
                    str(item[direction]),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="black",
                    zorder=14
                )

            # Croix fine tournée de 45 degrés
            angle = math.radians(45)
            length = radius
            half_width = 0.012

            for a in (angle, angle + math.pi / 2):
                dx = math.cos(a) * length
                dy = math.sin(a) * length

                px = -math.sin(a) * half_width
                py = math.cos(a) * half_width

                points = [
                    (x - dx - px, y - dy - py),
                    (x + dx - px, y + dy - py),
                    (x + dx + px, y + dy + py),
                    (x - dx + px, y - dy + py)
                ]

                ax.add_patch(Polygon(
                    points,
                    closed=True,
                    facecolor="black",
                    edgecolor="black",
                    zorder=12
                ))