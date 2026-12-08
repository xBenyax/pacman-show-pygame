import pygame
import random
import time
from pygame import Vector2
import sys
import menu

from ani import PacmanAnimation, EyeAnimation
from assets import load_background
from assets import load_score_panel
from assets import load_pixel_font
from ani import countdown

from sounds import play_music_mult
from sounds import load_powerup_sounds
from sounds import load_go_sound
from sounds import load_effects
from sounds import play_ambient_sound
from assets import load_images


#---------------------------------
# CONFIGURACION
#---------------------------------
TILE_SIZE = 32
NUM_COLS = 20
NUM_ROWS = 20
WIDTH = TILE_SIZE * NUM_COLS
HEIGHT = TILE_SIZE * NUM_ROWS
FPS = 150
DIRECTIONS = [Vector2(1, 0), Vector2(-1, 0), Vector2(0, -1), Vector2(0, 1)]  # derecha, izquierda, arriba, abajo
PACMAN_RADIUS = TILE_SIZE // 2 - 2

# Reglas del modo multijugador
GAME_SECONDS = 60          # duración de la partida
RESPAWN_SECONDS = 5        # tiempo fuera del juego tras ser atrapado
SHIELD_AFTER_RESPAWN = 3   # escudo al reaparecer
HIT_PENALTY = 10           # puntos que se pierden al ser atrapado
GHOST_BONUS = 10           # puntos por recoger la super pastilla
TIMER_FONT_SIZE = 14       # tamaño del contador de tiempo (menor que el del SCORE, que es 22)
TIMER_Y_RATIO = 0.2        # altura del contador dentro del cartel (0 = arriba, 1 = abajo)
MAX_POWERUPS = 5           # máximo de power-ups en el mapa
SPAWN_SCORES = [25, 50, 75, 100, 150, 200, 250, 300, 350, 400, 450, 500]  # puntaje combinado que genera power-ups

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
DARK_BLUE = (0, 0, 139)

# Inicializar Pygame
pygame.init()
WINDOW_WIDTH = 1500
WINDOW_HEIGHT = 750
GAME_WIDTH = TILE_SIZE * NUM_COLS  # 640
GAME_HEIGHT = TILE_SIZE * NUM_ROWS  # 640
OFFSET_X = (WINDOW_WIDTH - GAME_WIDTH) // 2
OFFSET_Y = (WINDOW_HEIGHT - GAME_HEIGHT) // 2
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
background = load_background((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Pacman Pygame")
clock = pygame.time.Clock()

# Variables globales de efectos
pacman_anim = PacmanAnimation()
images = load_images()
eye_anim = EyeAnimation()
score_panel = load_score_panel()

# Sonidos
powerup_sounds = load_powerup_sounds()
go_sound = load_go_sound()
effects = load_effects()

# Fuentes (se cargan una sola vez)
font_score = load_pixel_font(22)
font_timer = load_pixel_font(TIMER_FONT_SIZE)
font_label = load_pixel_font(15)


#---------------------------------
# MAPA
#---------------------------------
# Tilemap: 0 = pared, 1 = bolita, 2 = vacío
def generate_map():
    layout = [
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
    ]
    tiles = []
    for row in layout:
        for ch in row:
            tiles.append(int(ch))
    return tiles

tiles = generate_map()

def get_random_free_position():
    while True:
        col = random.randint(0, NUM_COLS - 1)
        row = random.randint(0, NUM_ROWS - 1)
        index = row * NUM_COLS + col
        if tiles[index] != 0 and tiles[index] != 5:
            x = col * TILE_SIZE + TILE_SIZE / 2
            y = row * TILE_SIZE + TILE_SIZE / 2
            return Vector2(x, y)


#---------------------------------
# JUGADORES Y FANTASMAS
#---------------------------------
def new_player(name, start_col, color, keys):
    start = Vector2(start_col * TILE_SIZE + TILE_SIZE / 2, 15 * TILE_SIZE + TILE_SIZE / 2)
    return {
        "name": name,
        "start": start,
        "pos": Vector2(start),
        "aim": Vector2(1, 0),
        "next_aim": Vector2(1, 0),
        "score": 0,
        "powerups": {},   # power-ups activos: tipo -> frames restantes
        "respawn": 0,     # frames que faltan para reaparecer (0 = en juego)
        "color": color,
        "keys": keys,
    }

players = [
    # Jugador 1: amarillo, se mueve con WASD
    new_player("Jugador 1", 9, YELLOW,
               {"right": pygame.K_d, "left": pygame.K_a, "up": pygame.K_w, "down": pygame.K_s}),
    # Jugador 2: azul, se mueve con las flechas
    new_player("Jugador 2", 10, DARK_BLUE,
               {"right": pygame.K_RIGHT, "left": pygame.K_LEFT, "up": pygame.K_UP, "down": pygame.K_DOWN}),
]

ghosts = []
for _ in range(6):
    pos = get_random_free_position()
    direction = Vector2(random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)]))
    ghosts.append([pos, direction])

frozen_ghost = None
frozen_timer = 0


#---------------------------------
# POWER-UPS
#---------------------------------
powerup_colors = {
    'speed': ORANGE,
    'shield': GREEN,
    'ghost': CYAN,
    'magnet': MAGENTA
}

powerup_durations = {
    'speed': 10,
    'shield': 12,
    'ghost': 8,
    'magnet': 7
}

powerup_labels = {
    "shield": "Escudo",
    "speed": "Velocidad",
    "ghost": "Super Pastilla",
    "magnet": "Iman"
}

powerups = []

# Estado de la partida
running = True
game_timer = GAME_SECONDS * FPS


#---------------------------------
# FUNCIONES DEL MAPA Y MOVIMIENTO
#---------------------------------
def get_tile_index(pos):
    col = int(pos.x // TILE_SIZE)
    row = int(pos.y // TILE_SIZE)
    return row * NUM_COLS + col

def is_valid(pos, direction=None):
    radius = PACMAN_RADIUS - 1  # margen de tolerancia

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

def is_aligned(pos):
    return int(pos.x) % TILE_SIZE == TILE_SIZE // 2 and int(pos.y) % TILE_SIZE == TILE_SIZE // 2

def snap_to_grid(pos):
    col_center = round(pos.x / TILE_SIZE) * TILE_SIZE + TILE_SIZE / 2
    row_center = round(pos.y / TILE_SIZE) * TILE_SIZE + TILE_SIZE / 2
    return Vector2(col_center, row_center)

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

def is_decision_tile(pos):
    idx = get_tile_index(pos)
    if tiles[idx] == 3:
        col_center = (idx % NUM_COLS) * TILE_SIZE + TILE_SIZE // 2
        row_center = (idx // NUM_COLS) * TILE_SIZE + TILE_SIZE // 2
        return int(pos.x) == col_center and int(pos.y) == row_center
    return False

def is_turn_forced_tile(pos):
    idx = get_tile_index(pos)
    if tiles[idx] == 4:
        col_center = (idx % NUM_COLS) * TILE_SIZE + TILE_SIZE // 2
        row_center = (idx // NUM_COLS) * TILE_SIZE + TILE_SIZE // 2
        return int(pos.x) == col_center and int(pos.y) == row_center
    return False

def move_entity_pixel(pos, direction, speed=2):
    new_pos = pos + direction * speed
    if is_valid(new_pos):
        return new_pos
    return pos

def opposite_direction(direction):
    return Vector2(-direction.x, -direction.y)


#---------------------------------
# FUNCIONES DE POWER-UPS
#---------------------------------
def spawn_powerup():
    # Agrega hasta 2 power-ups, sin pasar del máximo en el mapa
    kinds = ['speed', 'shield', 'ghost', 'magnet']
    random.shuffle(kinds)
    added = 0
    for kind in kinds:
        if len(powerups) >= MAX_POWERUPS or added >= 2:
            break
        for _ in range(100):  # intenta 100 veces encontrar una celda válida
            index = random.randint(0, len(tiles) - 1)
            if tiles[index] in [1, 3, 4, 5]:
                pos = Vector2((index % NUM_COLS) * TILE_SIZE, (index // NUM_COLS) * TILE_SIZE)
                if not any(p[0] == pos for p in powerups):  # evitar duplicados
                    powerups.append((pos, kind))
                    added += 1
                    break

def attract_nearby_dots(player):
    for i, tile in enumerate(tiles):
        if tile in [1, 3, 4]:
            x = (i % NUM_COLS) * TILE_SIZE
            y = (i // NUM_COLS) * TILE_SIZE
            dot_pos = Vector2(x, y)
            if player["pos"].distance_to(dot_pos) <= TILE_SIZE * 2:
                tiles[i] = 2
                player["score"] += 1

def collect_powerups(player):
    global frozen_ghost, frozen_timer
    pickup_radius = 22.5
    for pu in powerups[:]:
        pos, kind = pu
        center = pos + Vector2(TILE_SIZE / 2, TILE_SIZE / 2)  # donde se dibuja el power-up
        if player["pos"].distance_to(center) < pickup_radius:
            if kind in powerup_sounds:
                powerup_sounds[kind].play()
            player["powerups"][kind] = int(powerup_durations[kind] * FPS)
            powerups.remove(pu)
            if kind == "ghost" and ghosts:
                frozen_ghost = random.choice(ghosts)  # congela un fantasma
                frozen_timer = FPS * 5
                player["score"] += GHOST_BONUS


#---------------------------------
# MOVIMIENTO Y COLISIONES
#---------------------------------
def read_input(player, keys):
    k = player["keys"]
    if keys[k["right"]]:
        player["aim"] = Vector2(1, 0)
    elif keys[k["left"]]:
        player["aim"] = Vector2(-1, 0)
    elif keys[k["up"]]:
        player["aim"] = Vector2(0, -1)
    elif keys[k["down"]]:
        player["aim"] = Vector2(0, 1)

def move_player(player):
    pos, aim, next_aim = player["pos"], player["aim"], player["next_aim"]
    base_speed = TILE_SIZE / 4
    speed = base_speed * (2 if 'speed' in player["powerups"] else 1)
    step_size = 2.0  # píxeles por subpaso
    steps = int(speed // step_size)
    for _ in range(steps):
        next_pos = pos + aim * step_size
        if is_valid(next_pos):
            pos = next_pos
        else:
            break  # detiene movimiento si hay colisión

    # Reencajar a la grilla si está muy cerca del centro
    snapped = snap_to_grid(pos)
    if pos.distance_to(snapped) < 1.0:
        pos = snapped
    if abs(pos.x - snapped.x) <= 1.0 and abs(pos.y - snapped.y) <= 1.0:
        pos = snapped

    # Intentar cambiar de dirección si está alineado y hay hueco
    if not is_valid(pos + aim * step_size):
        if is_valid(pos + next_aim * step_size, next_aim) and is_aligned(pos):
            aim = next_aim

    player["pos"], player["aim"] = pos, aim

def collect_dots(player):
    idx = get_tile_index(player["pos"])
    if tiles[idx] in [1, 3, 4, 5]:
        tiles[idx] = 2
        player["score"] += 1
        if "waka" in effects:
            effects["waka"].play()
            pygame.time.set_timer(pygame.USEREVENT + 1, 100)

def move_ghosts():
    for ghost in ghosts:
        if ghost is frozen_ghost and frozen_timer > 0:
            continue  # fantasma congelado no se mueve
        pos, direction = ghost
        ghost_speed = 7.5
        next_pos = move_entity_pixel(pos, direction, ghost_speed)

        must_change = False
        forced_turn = False

        if next_pos == pos or is_decision_tile(pos):
            must_change = True
        elif is_turn_forced_tile(pos):
            must_change = True
            forced_turn = True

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
                if move_entity_pixel(pos, new_dir, ghost_speed) != pos:
                    direction = new_dir
                    found = True
                    break

            if not found:
                if move_entity_pixel(pos, opposite, ghost_speed) != pos:
                    direction = opposite

        ghost[0] = move_entity_pixel(pos, direction, ghost_speed)
        ghost[1] = direction

def hit_player(player):
    player["score"] = max(0, player["score"] - HIT_PENALTY)
    if "death" in effects:
        effects["death"].play()
    if "hit" in effects:
        effects["hit"].play()
    player["respawn"] = FPS * RESPAWN_SECONDS
    player["pos"] = Vector2(player["start"])

def check_ghost_collisions():
    for player in players:
        if player["respawn"] > 0 or 'shield' in player["powerups"]:
            continue
        for ghost in ghosts:
            if ghost is frozen_ghost and frozen_timer > 0:
                continue  # el fantasma congelado no atrapa
            if player["pos"].distance_to(ghost[0]) < TILE_SIZE // 2:
                if 'ghost' in player["powerups"]:
                    player["powerups"].pop('ghost')  # la super pastilla absorbe el golpe
                else:
                    hit_player(player)
                break  # evita golpes múltiples en el mismo frame


#---------------------------------
# DIBUJO
#---------------------------------
def draw_powerups():
    for pos, kind in powerups:
        pygame.draw.circle(screen, powerup_colors[kind], (
            int(pos.x + OFFSET_X + TILE_SIZE // 2),
            int(pos.y + OFFSET_Y + TILE_SIZE // 2)
        ), 10)

def draw_pacman(player, mouth_open):
    if player["respawn"] > 0:
        return  # fuera de juego hasta reaparecer
    pos, aim = player["pos"], player["aim"]
    center = (int(pos.x + OFFSET_X), int(pos.y + OFFSET_Y))
    pygame.draw.circle(screen, player["color"], center, PACMAN_RADIUS)

    if mouth_open:
        angle_offset = {
            (1, 0): 0,       # derecha
            (0, 1): 90,      # abajo
            (-1, 0): 180,    # izquierda
            (0, -1): 270     # arriba
        }
        angle = angle_offset.get((int(aim.x), int(aim.y)), 0)
        mouth_radius = TILE_SIZE // 2
        point2 = (
            int(pos.x + OFFSET_X + mouth_radius * Vector2(1, 0).rotate(angle + 30).x),
            int(pos.y + OFFSET_Y + mouth_radius * Vector2(1, 0).rotate(angle + 30).y)
        )
        point3 = (
            int(pos.x + OFFSET_X + mouth_radius * Vector2(1, 0).rotate(angle - 30).x),
            int(pos.y + OFFSET_Y + mouth_radius * Vector2(1, 0).rotate(angle - 30).y)
        )
        pygame.draw.polygon(screen, BLACK, [center, point2, point3])

def draw_ghosts():
    ghost_sprites = ["ghost_red", "ghost_blue", "ghost_pink", "ghost_orange", "ghost_green", "ghost_purple"]
    for i, ghost in enumerate(ghosts):
        pos = ghost[0]
        sprite = images[ghost_sprites[i % len(ghost_sprites)]]
        rect = sprite.get_rect(center=(int(pos.x + OFFSET_X), int(pos.y + OFFSET_Y)))
        screen.blit(sprite, rect)

        # Efecto de ojos
        eye_dir = eye_anim.update()
        cx, cy = int(pos.x + OFFSET_X), int(pos.y + OFFSET_Y)
        eye_offset = 2
        eye_width = 5
        eye_height = 7
        eye_color = (0, 0, 128)
        pygame.draw.rect(screen, eye_color,
                         pygame.Rect(cx - 9 + eye_dir * eye_offset, cy - 2, eye_width, eye_height))
        pygame.draw.rect(screen, eye_color,
                         pygame.Rect(cx + 5 + eye_dir * eye_offset, cy - 2, eye_width, eye_height))

def draw_active_powerups(player, panel_x):
    # Círculos de power-ups activos, debajo del cartel del score
    powerup_x = panel_x + 150
    start_y = 20 + score_panel.get_height() + 80
    for i, kind in enumerate(player["powerups"]):
        y = start_y + i * 280
        pygame.draw.circle(screen, powerup_colors[kind], (powerup_x, y), 50)
        label = powerup_labels.get(kind, kind)
        label_surf = font_label.render(label, True, WHITE)
        screen.blit(label_surf, label_surf.get_rect(center=(powerup_x, y + 90)))

def draw_score_panel(player, panel_x):
    panel_y = 20
    screen.blit(score_panel, (panel_x, panel_y))
    center_x = panel_x + score_panel.get_width() // 2

    score_text = font_score.render(f"SCORE: {player['score']}", True, WHITE)
    screen.blit(score_text, score_text.get_rect(center=(
        center_x, panel_y + score_panel.get_height() // 2
    )))


def draw_timers():
    # Se dibuja al final de todo para que ningún sprite lo tape.
    # Letra blanca con contorno oscuro para que se lea sobre cualquier parte del cartel.
    seconds = (game_timer + FPS - 1) // FPS
    label = f"TIEMPO: {seconds}"
    white = font_timer.render(label, True, WHITE)
    shadow = font_timer.render(label, True, BLACK)
    for panel_x in (20, WINDOW_WIDTH - score_panel.get_width() - 20):
        center = (panel_x + score_panel.get_width() // 2,
                  20 + int(score_panel.get_height() * TIMER_Y_RATIO))
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            screen.blit(shadow, shadow.get_rect(center=(center[0] + dx, center[1] + dy)))
        screen.blit(white, white.get_rect(center=center))


#---------------------------------
# PANTALLA DE VICTORIA
#---------------------------------
def get_winner():
    s1, s2 = players[0]["score"], players[1]["score"]
    if s1 > s2:
        return "Jugador 1"
    if s2 > s1:
        return "Jugador 2"
    return "Empate"

def show_win_screen(screen, winner="Empate"):
    from assets import load_win_image, load_pixel_font
    from sounds import play_win_sound

    messages = {
        "Jugador 1": ("¡GANASTE JUGADOR 1!", YELLOW),
        "Jugador 2": ("¡GANASTE JUGADOR 2!", (0, 0, 128)),
        "Empate": ("¡EMPATE!", WHITE),
    }
    message, color = messages.get(winner, messages["Empate"])

    bg = pygame.transform.scale(load_win_image(), screen.get_size())
    play_win_sound()

    font = load_pixel_font(36)
    font_detail = load_pixel_font(20)
    detail = f"J1: {players[0]['score']}   J2: {players[1]['score']}"
    clock = pygame.time.Clock()
    timer = pygame.time.get_ticks()

    running = True
    while running:
        screen.blit(bg, (0, 0))

        text = font.render(message, True, color)
        screen.blit(text, (screen.get_width() // 2 - text.get_width() // 2,
                           screen.get_height() // 2 - text.get_height() // 2))
        detail_text = font_detail.render(detail, True, WHITE)
        screen.blit(detail_text, (screen.get_width() // 2 - detail_text.get_width() // 2,
                                  screen.get_height() // 2 + text.get_height()))

        pygame.display.flip()
        clock.tick(60)

        if pygame.time.get_ticks() - timer > 5000:
            running = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    menu.main()


#---------------------------------
# CONTADOR Y MUSICA
#---------------------------------
def start_intro():
    # Se ejecuta al empezar la partida y no al importar el archivo,
    # así el contador sale una sola vez aunque el módulo se importe dos veces
    pygame.mixer.music.stop()
    countdown(screen, load_pixel_font(40), (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2), go_sound)
    play_music_mult()
    play_ambient_sound()


#---------------------------------
# BUCLE PRINCIPAL
#---------------------------------
def main_loop():
    global running, game_timer, frozen_ghost, frozen_timer

    start_intro()
    game_timer = GAME_SECONDS * FPS  # el tiempo corre desde que termina el contador

    ghost_timer = 0
    pacman_timer = 0
    spawned_at = set()  # puntajes que ya generaron power-ups

    spawn_powerup()
    while running:
        screen.blit(background, (0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Fin del tiempo: gana quien tenga más puntos
        game_timer -= 1
        if game_timer <= 0:
            show_win_screen(screen, get_winner())
            running = False
            break

        # Reaparición (una sola vez por frame) y fantasma congelado
        for player in players:
            if player["respawn"] > 0:
                player["respawn"] -= 1
                if player["respawn"] == 0:
                    player["pos"] = Vector2(player["start"])
                    player["powerups"]['shield'] = int(FPS * SHIELD_AFTER_RESPAWN)

        if frozen_timer > 0:
            frozen_timer -= 1
            if frozen_timer == 0:
                frozen_ghost = None

        # Controles
        keys = pygame.key.get_pressed()
        for player in players:
            read_input(player, keys)

        # Movimiento de los jugadores
        pacman_timer += 1
        if pacman_timer >= 26:  # ajusta la velocidad
            pacman_timer = 0
            for player in players:
                if player["respawn"] == 0:
                    move_player(player)

        # Recolección de bolitas y power-ups
        for player in players:
            if player["respawn"] == 0:
                collect_dots(player)
        for player in players:
            if player["respawn"] == 0:
                collect_powerups(player)
        for player in players:
            if 'magnet' in player["powerups"]:
                attract_nearby_dots(player)

        draw_powerups()

        # Mover fantasmas
        ghost_timer += 1
        if ghost_timer >= 25:
            ghost_timer = 0
            move_ghosts()

        # Colisión con fantasmas
        check_ghost_collisions()

        draw_world()

        # Efecto de boca
        mouth_open = pacman_anim.update()

        # Dibujar jugadores y fantasmas
        for player in players:
            draw_pacman(player, mouth_open)
        draw_ghosts()

        # Power-ups activos (J1 a la izquierda, J2 a la derecha)
        panel_x1 = 20
        panel_x2 = WINDOW_WIDTH - score_panel.get_width() - 20
        draw_active_powerups(players[0], panel_x1)
        draw_active_powerups(players[1], panel_x2)

        # Actualizar tiempos de los power-ups
        for player in players:
            for key in list(player["powerups"]):
                player["powerups"][key] -= 1
                if player["powerups"][key] <= 0:
                    del player["powerups"][key]

        # Cartel del score de cada jugador y tiempo restante
        draw_score_panel(players[0], panel_x1)
        draw_score_panel(players[1], panel_x2)

        draw_timers()  # siempre al final: queda por encima de todo

        pygame.display.flip()
        clock.tick(FPS)

        # Generación de power-ups según el puntaje combinado
        combined_score = players[0]["score"] + players[1]["score"]
        for threshold in SPAWN_SCORES:
            if combined_score >= threshold and threshold not in spawned_at:
                spawned_at.add(threshold)
                spawn_powerup()

        # Si no quedan bolitas, gana quien tenga más puntos
        if not any(tile == 1 or tile == 5 for tile in tiles):
            show_win_screen(screen, get_winner())
            running = False

if __name__ == "__main__":
    main_loop()
    pygame.quit()
