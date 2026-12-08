import pygame


GHOST_SIZE = (36, 39)
SCORE_PANEL_SIZE = (300, 120)


# Cargar imagen

def load_image(path, size):
    image = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(image, size)

def load_background_image(path, size):
    image = pygame.image.load(path).convert()
    return pygame.transform.scale(image, size)

# Fantasmas

def load_images():
    return {
        "ghost_red": load_image("assets/img/ghs_red.png", GHOST_SIZE),
        "ghost_blue": load_image("assets/img/ghs_cyan.png", GHOST_SIZE),
        "ghost_pink": load_image("assets/img/ghs_pink.png", GHOST_SIZE),
        "ghost_orange": load_image("assets/img/ghs_orange.png", GHOST_SIZE),
        "ghost_green": load_image("assets/img/ghs_purple.png", GHOST_SIZE),
        "ghost_purple": load_image("assets/img/ghs_green.png", GHOST_SIZE)
    }


# Fondo

def load_background(window_size):
    background = pygame.image.load("assets/img/game_bg.png").convert()
    return pygame.transform.scale(background, window_size)


# Score

def load_score_panel():
    panel = pygame.image.load("assets/img/score.png").convert_alpha()
    return pygame.transform.scale(panel, SCORE_PANEL_SIZE)


# Fuente de letra

def load_pixel_font(size):
    return pygame.font.Font(
        "assets/font/Press_Start_2P/PressStart2P-Regular.ttf",
        size
    )


# Pantalla Lose

def load_game_over_image():
    return pygame.image.load("assets/img/game_over_bg.png").convert()


# Pantalla Win

def load_win_image():
    return pygame.image.load("assets/img/win_screen.png").convert()