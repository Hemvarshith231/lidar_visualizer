#!/usr/bin/env python3
"""Interactive 2-D LiDAR / ray-casting visualizer.

Controls:
  Left click twice: draw a wall (while stopped).
  Middle click near a wall: select it as the range-measurement target.
  Right click: cancel wall drawing / clear target.
  Play: start/stop scanning; move the mouse to move the sensor.
  Captured rays toggle: show the return path from each hit to the sensor.
"""
import math
import pygame
from classes import Wall, Button, InputBox

# --- Configuration ---
BOUNDARY_SPACING = 30
WALL_THICKNESS = 2
ROOM_WIDTH_METRES = 500.0
HIT_RADIUS = 4
SELECT_TOLERANCE = 12

pygame.init()
size = (900, 760)
surface = pygame.display.set_mode(size, pygame.RESIZABLE)
pygame.display.set_caption("2D LiDAR Visualizer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("monospace", 15)
small_font = pygame.font.SysFont("monospace", 13)

WHITE = (245, 245, 245)
BLACK = (12, 14, 18)
RED = (255, 75, 75)
YELLOW = (255, 220, 70)
GREEN = (90, 220, 120)
BLUE = (65, 150, 255)
GREY = (145, 155, 170)
PANEL = (35, 40, 48)

walls = []
rays = []
drawing = False
wall_starting_pos = (0, 0)
play = False
show_return_rays = False
show_outer_walls = True
selected_wall = None
given_angle = 3
max_range_metres = 250.0
sensor_pos = (size[0] // 2, size[1] // 2)

def add_boundaries():
    left, top = BOUNDARY_SPACING, BOUNDARY_SPACING
    right, bottom = size[0] - BOUNDARY_SPACING, size[1] - BOUNDARY_SPACING
    walls.extend([
        Wall((left, top), (right, top)),
        Wall((left, top), (left, bottom)),
        Wall((left, bottom), (right, bottom)),
        Wall((right, bottom), (right, top)),
    ])

def draw_text(text, x, y, color=WHITE, target=None, font_obj=font):
    if target is None:
        target = surface
    target.blit(font_obj.render(str(text), True, color), (int(x), int(y)))

def ray_color_for_distance(distance_px, range_px):
    """Blend from white at maximum range to red at a nearby obstacle."""
    proximity = 1.0 - max(0.0, min(1.0, distance_px / max(1.0, range_px)))
    return tuple(int(WHITE[i] + (RED[i] - WHITE[i]) * proximity) for i in range(3))

def distance_point_to_segment(point, a, b):
    px, py = point
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    if denom == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def ray_segment_intersection(origin, end, a, b):
    """Return the nearest ray/segment intersection point, or None."""
    x1, y1 = origin
    x2, y2 = end
    x3, y3 = a
    x4, y4 = b
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-9:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
    if 0.0 < t <= 1.0 and 0.0 <= u <= 1.0:
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    return None

def scan(sensor, angle_step, range_px):
    hits = []
    for angle in range(0, 360, angle_step):
        end = (sensor[0] + range_px * math.cos(math.radians(angle)),
               sensor[1] + range_px * math.sin(math.radians(angle)))
        nearest = None
        nearest_distance = range_px + 1
        nearest_wall = None
        for wall_index, wall in enumerate(walls):
            if wall_index < 4 and not show_outer_walls:
                continue
            point = ray_segment_intersection(sensor, end, wall.A, wall.B)
            if point is None:
                continue
            dist = math.hypot(point[0] - sensor[0], point[1] - sensor[1])
            if dist < nearest_distance:
                nearest, nearest_distance, nearest_wall = point, dist, wall_index
        hits.append({
            "angle": angle,
            "point": nearest if nearest is not None else end,
            "distance_px": nearest_distance if nearest is not None else None,
            "wall_index": nearest_wall,
            "hit": nearest is not None,
        })
    return hits

def draw_button(button):
    button.draw(surface)

def draw_controls():
    panel_rect = pygame.Rect(max(0, size[0] - 220), 0, min(220, size[0]), 190)
    pygame.draw.rect(surface, PANEL, panel_rect)
    reset_button.draw(surface)
    play_button.draw(surface)
    return_button.draw(surface)
    outer_walls_button.draw(surface)
    draw_text("Middle-click a wall to select it", 12, size[1] - 42, GREY, font_obj=small_font)
    draw_text("Left-click twice: draw wall | Right-click: cancel/clear", 12, size[1] - 24, GREY, font_obj=small_font)

add_boundaries()
reset_button = Button(size[0] - 205, 12, 88, 28, "Reset", RED)
play_button = Button(size[0] - 108, 12, 88, 28, "Play", GREEN)
return_button = Button(size[0] - 205, 49, 185, 28, "Captured rays: OFF", BLUE)
outer_walls_button = Button(size[0] - 205, 123, 185, 32, "Outer walls: ON", GREY)
angle_label = font.render("Angle step (deg):", True, WHITE)
range_label = font.render("Max range (m):", True, WHITE)
angle_box = InputBox(165, 12, 55, 30, "3")
range_box = InputBox(165, 52, 55, 30, "250")
input_boxes = [angle_box, range_box]

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.VIDEORESIZE:
            size = (max(500, event.w), max(420, event.h))
            surface = pygame.display.set_mode(size, pygame.RESIZABLE)
            old_user_walls = walls[4:]
            walls = []
            add_boundaries()
            walls.extend(old_user_walls)
            reset_button.x = size[0] - 205
            play_button.x = size[0] - 108
            return_button.x = size[0] - 205
            outer_walls_button.x = size[0] - 205
            selected_wall = None if selected_wall is not None and selected_wall >= len(walls) else selected_wall

        for box in input_boxes:
            box.handle_event(event)

        if event.type == pygame.MOUSEBUTTONUP:
            pos = event.pos
            if event.button == 1:
                if reset_button.clicked(pos):
                    walls = []
                    add_boundaries()
                    selected_wall = None
                    drawing = False
                elif play_button.clicked(pos):
                    play = not play
                    drawing = False
                    play_button.text = "Stop" if play else "Play"
                    play_button.color = YELLOW if play else GREEN
                elif return_button.clicked(pos):
                    show_return_rays = not show_return_rays
                    return_button.text = "Captured rays: ON" if show_return_rays else "Captured rays: OFF"
                elif outer_walls_button.clicked(pos):
                    show_outer_walls = not show_outer_walls
                    outer_walls_button.text = "Outer walls: ON" if show_outer_walls else "Outer walls: OFF"
                elif not play:
                    # Ignore clicks inside the two text-entry boxes.
                    if not any(box.rect.collidepoint(pos) for box in input_boxes):
                        if drawing:
                            if math.hypot(wall_starting_pos[0] - pos[0], wall_starting_pos[1] - pos[1]) > 3:
                                walls.append(Wall(wall_starting_pos, pos))
                            drawing = False
                        else:
                            drawing = True
                            wall_starting_pos = pos
            elif event.button == 2 and not play:
                candidates = [(distance_point_to_segment(pos, w.A, w.B), i)
                              for i, w in enumerate(walls[4:], start=4)]
                if candidates:
                    nearest_dist, nearest_index = min(candidates)
                    if nearest_dist <= SELECT_TOLERANCE:
                        selected_wall = nearest_index
            elif event.button == 3:
                drawing = False
                selected_wall = None

    # Validate numeric settings; clamp angle step to keep scanning responsive.
    try:
        given_angle = max(1, min(90, int(angle_box.text)))
    except (ValueError, TypeError):
        given_angle = 3
    try:
        max_range_metres = max(1.0, min(250.0, float(range_box.text)))
    except (ValueError, TypeError):
        max_range_metres = 250.0

    sensor_pos = pygame.mouse.get_pos()
    range_px = max_range_metres * ((size[0] - 2 * BOUNDARY_SPACING) / ROOM_WIDTH_METRES)
    if play:
        rays = scan(sensor_pos, given_angle, range_px)
    else:
        rays = []

    surface.fill(BLACK)
    draw_text("Angle step (deg):", 12, 18)
    draw_text("Max range (m):", 12, 58)
    for box in input_boxes:
        box.draw(surface)

    # Draw walls; selected target is highlighted in yellow.
    for index, wall in enumerate(walls):
        if index < 4 and not show_outer_walls:
            continue
        color = YELLOW if index == selected_wall else WHITE
        thickness = WALL_THICKNESS + (1 if index == selected_wall else 0)
        pygame.draw.line(surface, color, wall.A, wall.B, thickness)

    if drawing:
        pygame.draw.line(surface, GREY, wall_starting_pos, pygame.mouse.get_pos(), WALL_THICKNESS)

    selected_measurement = None
    if play:
        pygame.draw.circle(surface, GREEN, sensor_pos, 7)
        for result in rays:
            hit_point = result["point"]
            ray_distance = result["distance_px"] if result["hit"] else range_px
            ray_color = ray_color_for_distance(ray_distance, range_px)
            pygame.draw.line(surface, ray_color, sensor_pos, hit_point, 1)
            if result["hit"]:
                # Bright collision marker makes every captured point visible.
                pygame.draw.circle(surface, RED, (round(hit_point[0]), round(hit_point[1])), HIT_RADIUS)
                if show_return_rays:
                    # Visualize the captured return path in blue.
                    pygame.draw.line(surface, BLUE, hit_point, sensor_pos, 2)
                if result["wall_index"] == selected_wall:
                    metres = result["distance_px"] * (ROOM_WIDTH_METRES / (size[0] - 2 * BOUNDARY_SPACING))
                    if selected_measurement is None or metres < selected_measurement:
                        selected_measurement = metres

    # Status / target distance readout.
    status_y = 91
    if selected_wall is not None:
        draw_text("Target wall: {}".format(selected_wall - 3), 12, status_y, YELLOW)
        if play and selected_measurement is not None:
            draw_text("LiDAR distance: {:.2f} m".format(selected_measurement), 12, status_y + 21, GREEN)
        elif play:
            draw_text("Target outside scan/range", 12, status_y + 21, RED)
        else:
            draw_text("Press Play to measure", 12, status_y + 21, GREY)
    else:
        draw_text("Target: none (middle-click a wall)", 12, status_y, GREY)

    draw_controls()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
