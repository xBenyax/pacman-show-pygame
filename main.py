# ========================================
# IMPORTACIONES
# ========================================

#Librerias Estandar
import random
import time
import sys

#Librerias Externas
import pygame
from pygame import Vector2

#Archivos del Proyecto (Menu, animaciones, assets, sonidos)
import menu

from ani import (
    PacmanAnimation,
    EyeAnimation,
    countdown
)

from assets import (
    load_background,
    load_score_panel,
    load_pixel_font,
    load_images,
    load_game_over_image,
    load_win_image
)

from sounds import (
    play_music,
    play_ambient_sound,
    play_game_over_sound,
    play_win_sound,
    load_powerup_sounds,
    load_go_sound,
    load_effects
)

# ========================================
# CONFIGURACIÓN DEL JUEGO
# ========================================

TILE_SIZE = 32
NUM_COLS = 20
NUM_ROWS = 20

WIDTH = TILE_SIZE * NUM_COLS
HEIGHT = TILE_SIZE * NUM_ROWS

WINDOW_WIDTH = 1500
WINDOW_HEIGHT = 750

GAME_WIDTH = TILE_SIZE * NUM_COLS
GAME_HEIGHT = TILE_SIZE * NUM_ROWS

OFFSET_X = (WINDOW_WIDTH - GAME_WIDTH) // 2
OFFSET_Y = (WINDOW_HEIGHT - GAME_HEIGHT) // 2

FPS = 150

PACMAN_RADIUS = TILE_SIZE // 2 - 2
MAGNET_RADIUS = TILE_SIZE * 2
POWERUP_RADIUS = 10

DOT_TILES = (1, 3, 4, 5)

DIRECTIONS = [
    Vector2(1, 0),
    Vector2(-1, 0),
    Vector2(0, -1),
    Vector2(0, 1)
]

RIGHT = Vector2(1, 0)
LEFT = Vector2(-1, 0)
UP = Vector2(0, -1)
DOWN = Vector2(0, 1)

GHOST_SPEED = 7.5
CENTER_TOLERANCE = 1.5

PANEL_X = 20
PANEL_Y = 20
POWERUP_X_OFFSET = 150
POWERUP_SPACING = 280

POWERUP_LABELS = {
    "shield": "Escudo",
    "speed": "Velocidad",
    "ghost": "Super Pastilla",
    "magnet": "Imán"
}

POWERUP_SPAWN_SCORES = {30, 60, 90, 110}

# ========================================
# ESTETICA DEL JUEGO
# ========================================

# Colores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (160, 32, 240)
GREEN = (0, 255, 0)
MAGENTA = (255, 0, 255)

GHOST_SPRITES = [
    "ghost_red",
    "ghost_blue",
    "ghost_pink",
    "ghost_orange",
    "ghost_green",
    "ghost_purple"
]

EYE_COLOR = (0, 0, 128)

EYE_OFFSET = 2
EYE_WIDTH = 5
EYE_HEIGHT = 7

# ========================================
# INICIALIZAR PYGAME
# ========================================

pygame.init()

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
background = load_background((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("Pacman Pygame")

#Animaciones
pacman_anim = PacmanAnimation()
eye_anim = EyeAnimation()
PACMAN_ANGLES = {
    (1, 0): 0,
    (0, 1): 90,
    (-1, 0): 180,
    (0, -1): 270
}

#Assets
images = load_images()

score_panel = load_score_panel()

font = load_pixel_font(22)
font_small = load_pixel_font(15)

#Sonidos
powerup_sounds = load_powerup_sounds()
go_sound = load_go_sound()
effects = load_effects()

# ========================================
# FUNCIONES DE GENERACION
# ========================================

#Generación del Mapa:
    # Tipos de casilla:
    # 0 = Pared
    # 1 = Bolita
    # 2 = Vacío
    # 3 = Intersección (decisión de fantasmas)
    # 4 = Giro obligatorio
    # 5 = Zona de la casa de los fantasmas
def generate_map():

    layout = (
        "00000000000000000000",
        "04111404111140411140",
        "01000101000010100010",
        "03111113111111311130",
        "01000100000000100010",
        "01140311111111304110",
        "00010100000000101000",
        "03140101111110104130",
        "01000101000010100010",
        "04111311111111311140",
        "00000100000000100000",
        "04111131111113111140",
        "01000010000001000010",
        "03111311111111311130",
        "01000100000000100010",
        "01140105555550104110",
        "00010100055000101000",
        "04140355555555304140",
        "01000100033000100010",
        "00000000000000000000",
    )

    tiles = []
    for row in layout:
        for ch in row:
            tiles.append(int(ch))
    return tiles

#Generacion Aleatoria
def get_random_free_position():
    while True:
        col = random.randint(0, NUM_COLS - 1)
        row = random.randint(0, NUM_ROWS - 1)
        index = row * NUM_COLS + col
        if tiles[index] not in (0, 5):
            
            return Vector2(
                col * TILE_SIZE + TILE_SIZE / 2,
                row * TILE_SIZE + TILE_SIZE / 2
            )
        
# ========================================
# ESTADO DEL JUEGO
# ========================================

tiles = generate_map()

#JUGADOR
pacman = Vector2(
    9 * TILE_SIZE + TILE_SIZE / 2,
    15 * TILE_SIZE + TILE_SIZE / 2
)
aim = Vector2(1, 0)

#ENEMIGOS
ghosts = []
for _ in range(6):
    pos = get_random_free_position()
    direction = Vector2(
        random.choice([(1,0),(-1,0),(0,1),(0,-1)])
    )
    ghosts.append([pos, direction])

#PODERES

POWERUP_COLORS = {
    'speed': ORANGE,
    'shield': GREEN,
    'ghost': CYAN,
    'magnet': MAGENTA
}

POWERUP_DURATIONS = {
    'speed': 10,
    'shield': 12,
    'ghost': 8,
    'magnet': 7
}

#EVENTOS
def handle_events():
    global running

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

powerups = []
active_powerups = {}

#PARTIDA
score = 0

running = True

show_end_screen = False
end_message = ""

# ========================================
# FUNCIONES AUXILIARES
# ========================================

def get_tile_index(pos: Vector2):
    col = int(pos.x // TILE_SIZE)
    row = int(pos.y // TILE_SIZE)
    return row * NUM_COLS + col

def is_valid(pos, direction=None):
    radius = PACMAN_RADIUS - 1

    offsets = [
        Vector2(-radius, -radius),
        Vector2(radius, -radius),
        Vector2(-radius, radius),
        Vector2(radius, radius),
    ]

    for offset in offsets:
        point = pos + offset
        if point.x < 0 or point.y < 0 or point.x >= WIDTH or point.y >= HEIGHT:
            return False
        idx = get_tile_index(point)
        if tiles[idx] == 0:
            return False

    return True

def check_win():
    global running

    if not any(tile in (1, 5) for tile in tiles):
        show_win_screen(screen)
        running = False

def is_aligned(pos):
    return int(pos.x) % TILE_SIZE == TILE_SIZE // 2 and int(pos.y) % TILE_SIZE == TILE_SIZE // 2

def snap_to_grid(pos):
    col_center = round(pos.x / TILE_SIZE) * TILE_SIZE + TILE_SIZE / 2
    row_center = round(pos.y / TILE_SIZE) * TILE_SIZE + TILE_SIZE / 2
    return Vector2(col_center, row_center)

# ========================================
# FUNCIONES DE DIBUJADO
# ========================================

def draw_world():
    for i, tile in enumerate(tiles):
        x = OFFSET_X + (i % NUM_COLS) * TILE_SIZE
        y = OFFSET_Y + (i // NUM_COLS) * TILE_SIZE
        if tile == 0:
            pygame.draw.rect(screen, (60, 0, 0), (x, y, TILE_SIZE, TILE_SIZE))
        elif tile in [3, 4, 5]:
            pygame.draw.rect(screen, BLACK, (x, y, TILE_SIZE, TILE_SIZE))  # fondo primero
            pygame.draw.circle(screen, YELLOW, (x + TILE_SIZE // 2, y + TILE_SIZE // 2), 5)  # bolita encima
        elif tile == 1:
            pygame.draw.circle(screen, YELLOW, (x + TILE_SIZE // 2, y + TILE_SIZE // 2), 5)

def draw_powerups():
    for pos, kind in powerups:
        pygame.draw.circle(
            screen,
            POWERUP_COLORS[kind],
            (
                int(pos.x + OFFSET_X + TILE_SIZE // 2),
                int(pos.y + OFFSET_Y + TILE_SIZE // 2)
            ),
            POWERUP_RADIUS
        )

def draw_pacman_body(screen, pos):
    pygame.draw.circle(
        screen,
        YELLOW,
        (
            int(pos.x + OFFSET_X),
            int(pos.y + OFFSET_Y)
        ),
        PACMAN_RADIUS
    )

def draw_pacman_mouth(screen, pos, direction):
    direction_tuple = (
        int(direction.x),
        int(direction.y)
    )

    angle = PACMAN_ANGLES.get(direction_tuple, 0)

    center = (
        int(pos.x + OFFSET_X),
        int(pos.y + OFFSET_Y)
    )

    base_vector = Vector2(1, 0)

    left_vector = base_vector.rotate(angle + 30)
    right_vector = base_vector.rotate(angle - 30)

    mouth_radius = TILE_SIZE // 2

    point1 = center

    point2 = (
        int(center[0] + mouth_radius * left_vector.x),
        int(center[1] + mouth_radius * left_vector.y)
    )

    point3 = (
        int(center[0] + mouth_radius * right_vector.x),
        int(center[1] + mouth_radius * right_vector.y)
    )

    pygame.draw.polygon(
        screen,
        BLACK,
        [point1, point2, point3]
    )

def draw_ghosts():

    eye_dir = eye_anim.update()

    for i, ghost in enumerate(ghosts):

        pos = ghost[0]

        center = (
            int(pos.x + OFFSET_X),
            int(pos.y + OFFSET_Y)
        )

        sprite = images[GHOST_SPRITES[i]]
        rect = sprite.get_rect(center=center)
        screen.blit(sprite, rect)

        cx, cy = center

        # Ojo izquierdo
        pygame.draw.rect(
            screen,
            EYE_COLOR,
            pygame.Rect(
                cx - 9 + eye_dir * EYE_OFFSET,
                cy - 2,
                EYE_WIDTH,
                EYE_HEIGHT
            )
        )

        # Ojo derecho
        pygame.draw.rect(
            screen,
            EYE_COLOR,
            pygame.Rect(
                cx + 5 + eye_dir * EYE_OFFSET,
                cy - 2,
                EYE_WIDTH,
                EYE_HEIGHT
            )
        )

def draw_active_powerups(active_powerups, panel_x, panel_y):
    panel_h = score_panel.get_height()

    powerup_x = panel_x + POWERUP_X_OFFSET
    start_y = panel_y + panel_h + 80

    for i, kind in enumerate(active_powerups):
        y = start_y + i * POWERUP_SPACING

        pygame.draw.circle(
            screen,
            POWERUP_COLORS[kind],
            (powerup_x, y),
            50
        )

        label = POWERUP_LABELS.get(kind, kind)

        label_surf = font_small.render(
            label,
            True,
            WHITE
        )

        label_rect = label_surf.get_rect(
            center=(powerup_x, y + 90)
        )

        screen.blit(label_surf, label_rect)

def draw_score(score, panel_x, panel_y):
    screen.blit(score_panel, (panel_x, panel_y))

    score_text = font.render(f"SCORE: {score}", True, WHITE)

    text_rect = score_text.get_rect(
        center=(
            panel_x + score_panel.get_width() // 2,
            panel_y + score_panel.get_height() // 2
        )
    )

    screen.blit(score_text, text_rect)
    
# ========================================
# FUNCIONES DE CASILLAS ESPECIALES
# ========================================

def is_special_tile(pos, tile_type):
    idx = get_tile_index(pos)

    if tiles[idx] != tile_type:
        return False

    col_center = (idx % NUM_COLS) * TILE_SIZE + TILE_SIZE // 2
    row_center = (idx // NUM_COLS) * TILE_SIZE + TILE_SIZE // 2

    return (
        abs(pos.x - col_center) <= CENTER_TOLERANCE
        and
        abs(pos.y - row_center) <= CENTER_TOLERANCE
    )

# ========================================
# FUNCIONES DE RECOLECCION
# ========================================

def collect_dots(pos, score):
    tile_index = get_tile_index(pos)

    if tiles[tile_index] in DOT_TILES:
        tiles[tile_index] = 2
        score += 1

        if "waka" in effects:
            effects["waka"].play()
            pygame.time.set_timer(pygame.USEREVENT + 1, 100)

    return score

def collect_powerups(pos, active_powerups):
    for powerup in powerups[:]:
        powerup_pos, kind = powerup

        if pos.distance_to(powerup_pos) < TILE_SIZE:

            if kind in powerup_sounds:
                powerup_sounds[kind].play()

            active_powerups[kind] = int(
                POWERUP_DURATIONS[kind] * FPS
            )

            powerups.remove(powerup)


# ========================================
# FUNCIONES DE POWER-UPS
# ========================================

def spawn_powerup():
    if len(powerups) < 2:
        kinds = ['speed', 'shield', 'ghost', 'magnet']
        random.shuffle(kinds)
        for kind in kinds:
            for _ in range(100):  # intenta 100 veces encontrar una celda válida
                index = random.randint(0, len(tiles) - 1)
                if tiles[index] in [1, 3, 4]:
                    x = (index % NUM_COLS) * TILE_SIZE
                    y = (index // NUM_ROWS) * TILE_SIZE
                    pos = Vector2(x, y)
                    if not any(p[0] == pos for p in powerups):  # evitar duplicados
                        powerups.append((pos, kind))
                        break
            if len(powerups) >= 2:
                break

def attract_nearby_dots(pos, score):
    for i, tile in enumerate(tiles):
        if tile in [1, 3, 4]:
            x = (i % NUM_COLS) * TILE_SIZE
            y = (i // NUM_COLS) * TILE_SIZE
            dot_pos = Vector2(x, y)

            if pos.distance_to(dot_pos) <= MAGNET_RADIUS:
                tiles[i] = 2
                score += 1

    return score

def update_powerups(active_powerups):
    for key in list(active_powerups):
        active_powerups[key] -= 1

        if active_powerups[key] <= 0:
            del active_powerups[key]

def check_powerup_spawn(score):
    if score in POWERUP_SPAWN_SCORES and len(powerups) < 2:
        spawn_powerup()

# ========================================
# FUNCIONES DE MOVIMIENTO
# ========================================

def move_entity_pixel(pos, direction, speed=2):
    new_pos = pos + direction * speed
    if is_valid(new_pos):
        return new_pos
    return pos

def opposite_direction(direction):
    return Vector2(-direction.x, -direction.y)

def handle_input():
    global aim

    keys = pygame.key.get_pressed()

    if keys[pygame.K_RIGHT]:
        aim = RIGHT

    elif keys[pygame.K_LEFT]:
        aim = LEFT

    elif keys[pygame.K_UP]:
        aim = UP

    elif keys[pygame.K_DOWN]:
        aim = DOWN

def get_pacman_movement(active_powerups):
    base_speed = TILE_SIZE / 4
    speed = base_speed * (2 if 'speed' in active_powerups else 1)

    step_size = 2.0
    steps = int(speed // step_size)

    return step_size, steps

def move_pacman(pos, direction, step_size, steps):
    for _ in range(steps):
        next_pos = pos + direction * step_size

        if is_valid(next_pos):
            pos = next_pos
        else:
            break

    return pos

def align_pacman(pos):
    snapped = snap_to_grid(pos)

    if pos.distance_to(snapped) < 1.0:
        pos = snapped

    if abs(pos.x - snapped.x) <= 1.0 and abs(pos.y - snapped.y) <= 1.0:
        pos = snapped

    return pos

def can_move(pos, direction, speed):
    return is_valid(pos + direction * speed)

# ========================================
# ESCENAS DEL JUEGO
# ========================================

def show_game_over_screen(screen):

    bg = pygame.transform.scale(load_game_over_image(), screen.get_size())
    play_game_over_sound()

    font = load_pixel_font(36)
    clock = pygame.time.Clock()
    timer = pygame.time.get_ticks()

    running = True
    while running:
        screen.blit(bg, (0, 0))

        text = font.render("GAME OVER", True, (255, 255, 255))
        screen.blit(text, (screen.get_width() // 2 - text.get_width() // 2,
                           screen.get_height() // 2 - text.get_height() // 2))

        pygame.display.flip()
        clock.tick(60)

        # Cierra la pantalla tras 5 segundos o si se presiona una tecla
        if pygame.time.get_ticks() - timer > 5000:
            running = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    menu.main()

def show_win_screen(screen):

    bg = pygame.transform.scale(load_win_image(), screen.get_size())
    play_win_sound()

    font = load_pixel_font(36)
    clock = pygame.time.Clock()
    timer = pygame.time.get_ticks()

    running = True
    while running:
        screen.blit(bg, (0, 0))

        text = font.render("¡GANASTE!", True, (255, 255, 0))
        screen.blit(text, (screen.get_width() // 2 - text.get_width() // 2,
                           screen.get_height() // 2 - text.get_height() // 2))

        pygame.display.flip()
        clock.tick(60)

        if pygame.time.get_ticks() - timer > 5000:
            running = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    menu.main()

# ========================================
# FUNCIONES DE MECANICAS
# ========================================

def check_ghost_collisions(pos, active_powerups):
    global running

    for ghost in ghosts[:]:
        ghost_pos = ghost[0]

        if pos.distance_to(ghost_pos) < TILE_SIZE // 2:

            if "ghost" in active_powerups:
                ghosts.remove(ghost)
                active_powerups.pop("ghost")

            elif "shield" not in active_powerups:
                show_game_over_screen(screen)
                running = False

            break

# ========================================
# INICIO DE LA PARTIDA
# ========================================

pygame.mixer.music.stop()

countdown(
    screen,
    load_pixel_font(40),
    (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2),
    go_sound
)

play_music()
play_ambient_sound()

# ========================================
# BUCLE PRINCIPAL
# ========================================

def main_loop():
    global running, pacman, score, aim
    
    show_end_screen = False

    ghost_timer = 0
    pacman_timer = 0
    
    spawn_powerup()

    while running:
        screen.blit(background, (0, 0))

        handle_events()

        handle_input()

        pacman_timer += 1

        #PACMAN
        if pacman_timer >= 26:

            # Velocidad
            pacman_timer = 0
            step_size, steps = get_pacman_movement(active_powerups)
            
            # Colision
            pacman = move_pacman(
                        pacman,
                        aim,
                        step_size,
                        steps
                    )

            # Alinear
            pacman = align_pacman(pacman)

        #RECOLECCION
        score = collect_dots(pacman, score)

        collect_powerups(pacman, active_powerups)

        if 'magnet' in active_powerups:
            score = attract_nearby_dots(pacman, score)

        #INTELIGENCIA DE FANTASMAS
        ghost_timer += 1
        if ghost_timer >= 25:
            ghost_timer = 0
            for ghost in ghosts:
                pos, direction = ghost
                must_change = (
                    not can_move(pos, direction, GHOST_SPEED)
                    or is_special_tile(pos, 3)
                    or is_special_tile(pos, 4)
                )

                forced_turn = is_special_tile(pos, 4)

                opposite = opposite_direction(direction)

                if must_change:
                    if forced_turn:
                        if direction.y != 0:
                            directions_to_try = [Vector2(1, 0), Vector2(-1, 0)]
                        else:
                            directions_to_try = [Vector2(0, -1), Vector2(0, 1)]
                    else:
                        directions_to_try = [d for d in DIRECTIONS if d != opposite]

                    random.shuffle(directions_to_try)

                    found = False
                    for new_dir in directions_to_try:
                        if can_move(pos, new_dir, GHOST_SPEED):
                            direction = new_dir
                            found = True
                            break

                    if not found:
                        if can_move(pos, opposite, GHOST_SPEED):
                            direction = opposite

                ghost[0] = move_entity_pixel(pos, direction, GHOST_SPEED)
                ghost[1] = direction

        # COLISION DE FANTASMAS
        check_ghost_collisions(pacman, active_powerups)

        # DIBUJADOS
        draw_world()

        draw_powerups()

        draw_pacman_body(screen, pacman)

        mouth_open = pacman_anim.update()
        if mouth_open:
            draw_pacman_mouth(screen, pacman, aim)

        draw_ghosts()

        draw_score(score, PANEL_X, PANEL_Y)

        draw_active_powerups(active_powerups, PANEL_X, PANEL_Y)

        # POWERUPS
        update_powerups(active_powerups)

        check_powerup_spawn(score)

        pygame.display.flip()
        clock.tick(FPS)

        # VICTORIA
        check_win()

if __name__ == "__main__":
    main_loop()
    pygame.quit()