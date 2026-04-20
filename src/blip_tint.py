"""Recolor the generic gray minimap blip to match a planet's dominant hue.

Strategy:
- Scan the planet sprite for opaque, saturated pixels and average them
  (weighted by saturation) to find a representative color.
- For each blip pixel, use its grayscale value as luminance and multiply by
  the tint color so the blip's shape (rim/core) is preserved.
"""

import colorsys

import pygame


def dominant_hs(sprite: pygame.Surface) -> tuple[float, float]:
    """Return (hue, saturation) roughly representative of the sprite's color."""
    w, h = sprite.get_size()
    total_weight = 0.0
    sum_x = 0.0  # x = cos(hue)*sat
    sum_y = 0.0  # y = sin(hue)*sat
    sat_sum = 0.0
    import math
    for py in range(0, h, 2):
        for px in range(0, w, 2):
            r, g, b, a = sprite.get_at((px, py))
            if a < 128:
                continue
            hh, _, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            # Reconstruct saturation in the HSL sense using max-min (simpler)
            mn = min(r, g, b) / 255
            mx = max(r, g, b) / 255
            sat = 0.0 if mx == 0 else (mx - mn) / mx
            if sat < 0.1 or v < 0.1:  # ignore near-gray and near-black
                continue
            weight = sat
            total_weight += weight
            sum_x += math.cos(hh * math.tau) * weight
            sum_y += math.sin(hh * math.tau) * weight
            sat_sum += sat * weight
    if total_weight == 0:
        return 0.0, 0.0
    hue = (math.atan2(sum_y, sum_x) / math.tau) % 1.0
    avg_sat = sat_sum / total_weight
    return hue, avg_sat


def dominant_rgb(sprite: pygame.Surface) -> tuple[int, int, int]:
    """Average RGB across opaque pixels. Used as a fallback dot color."""
    w, h = sprite.get_size()
    r_sum = g_sum = b_sum = 0
    n = 0
    for py in range(0, h, 2):
        for px in range(0, w, 2):
            r, g, b, a = sprite.get_at((px, py))
            if a < 128:
                continue
            r_sum += r
            g_sum += g
            b_sum += b
            n += 1
    if n == 0:
        return (200, 200, 200)
    return (r_sum // n, g_sum // n, b_sum // n)


def tint_blip(blip: pygame.Surface, hue: float, sat: float) -> pygame.Surface:
    """Recolor a gray blip by mapping each pixel's grayscale to HSV(hue, sat, gray)."""
    result = blip.copy()
    w, h = result.get_size()
    for py in range(h):
        for px in range(w):
            r, g, b, a = result.get_at((px, py))
            if a == 0:
                continue
            # Use the original pixel's brightness as Value
            v = max(r, g, b) / 255
            nr, ng, nb = colorsys.hsv_to_rgb(hue, sat, v)
            result.set_at(
                (px, py),
                (int(nr * 255), int(ng * 255), int(nb * 255), a),
            )
    return result
