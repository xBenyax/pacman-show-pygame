import pygame
import sys

from intro import run_intro
from assets import load_pixel_font, load_image, load_background_image
from sounds import play_menu_music


def main():
    # Inicializar
    pygame.init()

    WIDTH, HEIGHT = 1500, 750
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    run_intro(screen)
    play_menu_music()

    pygame.display.set_caption("PAC-MAN MENU")
    font = load_pixel_font(20)

    # Cargar imágenes
    logo = load_image("assets/img/logo.png", (700, 400))
    sub_logo = load_image("assets/img/score.png", (400, 300))
    
    background = load_background_image(
        "assets/img/menu_bg.png",
        (WIDTH, HEIGHT)
    )

    # Opciones
    options = ["1 Jugador", "Multijugador"]
    selected = 0

    def draw_menu():
        screen.blit(background, (0, 0))

        screen.blit(
            logo,
            (
                WIDTH // 2 - logo.get_width() // 2,
                40
            )
        )

        screen.blit(
            sub_logo,
            (
                WIDTH // 2 - sub_logo.get_width() // 2,
                450
            )
        )

        for i, text in enumerate(options):
            color = (255, 255, 255) if i != selected else (0, 255, 255)

            option = font.render(text, True, color)

            screen.blit(
                option,
                (
                    WIDTH // 2 - option.get_width() // 2,
                    540 + i * 60
                )
            )

        pygame.display.flip()

    while True:
        draw_menu()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)

                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)

                elif event.key == pygame.K_RETURN:

                    if selected == 0:
                        import main
                        main.main_loop()

                        pygame.quit()
                        sys.exit()

                    else:
                        import multi
                        multi.main_loop()

                        pygame.quit()
                        sys.exit()


if __name__ == "__main__":
    main()