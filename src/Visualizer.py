"""Dependency-free 2D scatter plot rendering for dataset instances."""

import os
from xml.sax.saxutils import escape

PALETTE = ("#5b5bd6", "#43a047", "#ef6c00", "#8e24aa", "#00897b", "#c62828")

WIDTH = 920
HEIGHT = 660
PLOT_LEFT = 80
PLOT_RIGHT = WIDTH - 30
PLOT_TOP = 55
PLOT_BOTTOM = HEIGHT - 70
PLOT_WIDTH = PLOT_RIGHT - PLOT_LEFT
PLOT_HEIGHT = PLOT_BOTTOM - PLOT_TOP
TICKS = 6


def _axis_range(values):
    low, high = min(values), max(values)
    if low == high:
        low -= 0.5
        high += 0.5
    return low, high


def _scale(value, low, high, start, end):
    return start + (value - low) / (high - low) * (end - start)


def _format_tick(value):
    if abs(value) < 0.005:
        value = 0.0
    text = f"{value:.2f}".rstrip("0")
    if text.endswith("."):
        text += "0"
    return text


def visualize_nodes(data, x_feature, y_feature, output_path, title=None):
    """Render dataset instances in a 2D scatter plot saved as an SVG file.

    Rows follow the dataset format: first column is the class and the
    remaining columns are features numbered starting at 1. Features are
    mapped to the plot axes using their minimum and maximum values.
    """
    if not data:
        raise ValueError("dataset is empty")

    number_of_features = len(data[0]) - 1
    for axis, feature in (("X", x_feature), ("Y", y_feature)):
        if not isinstance(feature, int) or not 1 <= feature <= number_of_features:
            raise ValueError(f"{axis} feature must be an integer between 1 and {number_of_features}")

    xs = [row[x_feature] for row in data]
    ys = [row[y_feature] for row in data]
    x_low, x_high = _axis_range(xs)
    y_low, y_high = _axis_range(ys)

    classes = sorted({row[0] for row in data})
    colors = {cls: PALETTE[index % len(PALETTE)] for index, cls in enumerate(classes)}
    radius = 5.0 if len(data) <= 200 else (3.5 if len(data) <= 500 else 2.5)
    point_opacity = 0.72 if len(data) <= 500 else 0.55

    if title is None:
        title = f"Feature {x_feature} vs Feature {y_feature}"
    title = escape(title)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" font-family="Helvetica, Arial, sans-serif">',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#ffffff"/>',
        f'<text x="{WIDTH / 2:.0f}" y="32" text-anchor="middle" font-size="20" font-weight="bold" fill="#1f2937">{title}</text>',
    ]

    for index in range(TICKS):
        fraction = index / (TICKS - 1)
        tick_x = PLOT_LEFT + fraction * PLOT_WIDTH
        tick_y = PLOT_BOTTOM - fraction * PLOT_HEIGHT
        x_value = x_low + fraction * (x_high - x_low)
        y_value = y_low + fraction * (y_high - y_low)
        lines.append(f'<line x1="{tick_x:.2f}" y1="{PLOT_TOP}" x2="{tick_x:.2f}" y2="{PLOT_BOTTOM}" stroke="#e5e7eb" stroke-width="1"/>')
        lines.append(f'<line x1="{PLOT_LEFT}" y1="{tick_y:.2f}" x2="{PLOT_RIGHT}" y2="{tick_y:.2f}" stroke="#e5e7eb" stroke-width="1"/>')
        lines.append(f'<text x="{tick_x:.2f}" y="{PLOT_BOTTOM + 24}" text-anchor="middle" font-size="13" fill="#374151">{_format_tick(x_value)}</text>')
        lines.append(f'<text x="{PLOT_LEFT - 12}" y="{tick_y + 4:.2f}" text-anchor="end" font-size="13" fill="#374151">{_format_tick(y_value)}</text>')

    lines.append(f'<rect x="{PLOT_LEFT}" y="{PLOT_TOP}" width="{PLOT_WIDTH}" height="{PLOT_HEIGHT}" fill="none" stroke="#374151" stroke-width="1.5"/>')
    lines.append(f'<text x="{(PLOT_LEFT + PLOT_RIGHT) / 2:.0f}" y="{HEIGHT - 16}" text-anchor="middle" font-size="15" fill="#1f2937">Feature {x_feature}</text>')
    y_label_center = (PLOT_TOP + PLOT_BOTTOM) / 2
    lines.append(f'<text x="22" y="{y_label_center:.0f}" text-anchor="middle" font-size="15" fill="#1f2937" transform="rotate(-90 22 {y_label_center:.0f})">Feature {y_feature}</text>')

    lines.append('<g class="points">')
    for row in data:
        cx = _scale(row[x_feature], x_low, x_high, PLOT_LEFT, PLOT_RIGHT)
        cy = _scale(row[y_feature], y_low, y_high, PLOT_BOTTOM, PLOT_TOP)
        color = colors[row[0]]
        lines.append(f'<circle class="point" cx="{cx:.2f}" cy="{cy:.2f}" r="{radius}" fill="{color}" fill-opacity="{point_opacity}" stroke="#111827" stroke-width="0.6"/>')
    lines.append("</g>")

    legend_x = PLOT_LEFT + 16
    legend_y = PLOT_TOP + 16
    legend_width = 132
    row_height = 22
    legend_height = 12 + row_height * len(classes)
    lines.append(f'<rect x="{legend_x}" y="{legend_y}" width="{legend_width}" height="{legend_height}" fill="#ffffff" fill-opacity="0.88" stroke="#9ca3af" stroke-width="1"/>')
    for index, cls in enumerate(classes):
        row_center = legend_y + 18 + index * row_height
        lines.append(f'<circle cx="{legend_x + 16}" cy="{row_center}" r="5" fill="{colors[cls]}" fill-opacity="0.8" stroke="#111827" stroke-width="0.6"/>')
        lines.append(f'<text x="{legend_x + 30}" y="{row_center + 4}" font-size="13" fill="#1f2937">Class {cls}</text>')
    lines.append("</svg>")

    directory = os.path.dirname(output_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as svg_file:
        svg_file.write("\n".join(lines) + "\n")
    return output_path
