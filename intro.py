import pygame
import sys

from sounds import load_intro_music
from assets import load_pixel_font, load_image


def run_intro(screen):
    font_big = load_pixel_font(48)
    font_small = load_pixel_font(12)
    clock = pygame.time.Clock()

    # Reproducir música del intro
    load_intro_music()
    pygame.mixer.music.play(-1)

    # Cargar logos de desarrolladores
    developer_logos = [
        load_image("assets/img/logo_dev1.png", (220, 200)),
        load_image("assets/img/logo_dev2.png", (220, 200)),
        load_image("assets/img/logo_dev3.png", (220, 200)),
        load_image("assets/img/logo_dev4.png", (220, 200)),
        load_image("assets/img/logo_dev5.png", (220, 200)),
        load_image("assets/img/logo_dev6.png", (220, 200))
    ]

    developer_names = [
        "Benja",
        "Edriam",
        "Wilson",
        "Shirley",
        "Juan",
        "Jhona"
    ]

    # Cargar logos de auspiciadores
    logo_uni = load_image("assets/img/logo_uni.png", (150, 150))
    logo_team = load_image("assets/img/logo_team.png", (150, 150))

    # Timer total
    start_time = pygame.time.get_ticks()

    running = True

    while running:
        elapsed = (pygame.time.get_ticks() - start_time) / 1000

        screen.fill((0, 0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # ETAPA 1 – Mostrar desarrolladores
        if 0 <= elapsed < 4:
            title = font_big.render(
                "Desarrollado por:",
                True,
                (255, 255, 255)
            )

            screen.blit(
                title,
                (
                    screen.get_width() // 2 - title.get_width() // 2,
                    150
                )
            )

            logo_spacing = 30

            total_width = (
                sum(logo.get_width() for logo in developer_logos)
                + logo_spacing * (len(developer_logos) - 1)
            )

            start_x = screen.get_width() // 2 - total_width // 2
            logo_y = 250

            x = start_x

            for logo in developer_logos:
                screen.blit(logo, (x, logo_y))
                x += logo.get_width() + logo_spacing

            # Nombres debajo de los logos
            name_y = logo_y + 230
            name_spacing = 177.5

            text_surfaces = [
                font_small.render(name, True, (255, 255, 255))
                for name in developer_names
            ]

            total_width = (
                sum(text.get_width() for text in text_surfaces)
                + name_spacing * (len(text_surfaces) - 1)
            )

            start_x = screen.get_width() // 2 - total_width // 2

            x = start_x

            for text in text_surfaces:
                screen.blit(text, (x, name_y))
                x += text.get_width() + name_spacing

        # ETAPA 2 – Mostrar auspiciadores
        elif 4 <= elapsed < 8:
            title = font_big.render(
                "Con el auspicio de:",
                True,
                (255, 255, 255)
            )

            screen.blit(
                title,
                (
                    screen.get_width() // 2 - title.get_width() // 2,
                    150
                )
            )

            logos = [logo_uni, logo_team]
            spacing = 300

            total_width = (
                sum(logo.get_width() for logo in logos)
                + spacing * (len(logos) - 1)
            )

            start_x = screen.get_width() // 2 - total_width // 2
            logo_y = 300

            x = start_x

            for logo in logos:
                screen.blit(logo, (x, logo_y))
                x += logo.get_width() + spacing

            labels = [
                "Universidad Salesiana de Bolivia",
                "Grupo ERROR 1198"
            ]

            label_y = logo_y + logo_uni.get_height() + 50

            x = start_x

            for i, label in enumerate(labels):
                text = font_small.render(
                    label,
                    True,
                    (255, 255, 255)
                )

                text_x = (
                    x
                    + logos[i].get_width() // 2
                    - text.get_width() // 2
                )

                screen.blit(text, (text_x, label_y))

                x += logos[i].get_width() + spacing

        # Finalizar intro
        elif elapsed >= 10:
            running = False
            pygame.mixer.music.stop()

        pygame.display.flip()
        clock.tick(60)