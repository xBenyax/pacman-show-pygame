import os
import pygame


BASE_PATH = os.path.dirname(os.path.abspath(__file__))
SOUND_PATH = os.path.join(BASE_PATH, "assets", "sound")


# Música de fondo

def play_music():
    pygame.mixer.music.load(os.path.join(SOUND_PATH, "game_music.ogg"))
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)


def play_music_mult():
    pygame.mixer.music.load(os.path.join(SOUND_PATH, "multi_song.ogg"))
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)


# Efectos de sonido de Power-Ups

def load_powerup_sounds():
    return {
        "shield": pygame.mixer.Sound(os.path.join(SOUND_PATH, "powerup_shield.wav")),
        "speed": pygame.mixer.Sound(os.path.join(SOUND_PATH, "powerup_speed.wav")),
        "ghost": pygame.mixer.Sound(os.path.join(SOUND_PATH, "powerup_ghost.wav")),
        "magnet": pygame.mixer.Sound(os.path.join(SOUND_PATH, "powerup_magnet.wav"))
    }


# Sonido de inicio

def load_go_sound():
    return pygame.mixer.Sound(os.path.join(SOUND_PATH, "enc.wav"))


def load_effects():
    return {
        "waka": pygame.mixer.Sound(os.path.join(SOUND_PATH, "waka.wav")),
        "death": pygame.mixer.Sound(os.path.join(SOUND_PATH, "death.wav"))
    }


# Música de introducción

def load_intro_music():
    pygame.mixer.music.load(os.path.join(SOUND_PATH, "intro_music.mp3"))
    pygame.mixer.music.set_volume(0.5)


# Música del menú

def play_menu_music():
    pygame.mixer.music.load(os.path.join(SOUND_PATH, "menu_music.ogg"))
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)


# Música ambiente

def play_ambient_sound():
    ambient = pygame.mixer.Sound(os.path.join(SOUND_PATH, "ambience.ogg"))
    ambient.set_volume(0.3)
    ambient.play(loops=-1)


# Música de Game Over

def play_game_over_sound():
    pygame.mixer.music.load(os.path.join(SOUND_PATH, "game_over.mp3"))
    pygame.mixer.music.set_volume(0.6)
    pygame.mixer.music.play()


# Música de victoria

def play_win_sound():
    pygame.mixer.music.load(os.path.join(SOUND_PATH, "win_sound.mp3"))
    pygame.mixer.music.set_volume(0.6)
    pygame.mixer.music.play()