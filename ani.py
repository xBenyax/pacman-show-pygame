import sys
import pygame

#Boca Pac Man

class PacmanAnimation:
    def __init__(self):
        self.timer = 0
        self.mouth_open = True
        self.interval = 20  # cambia cada 20 frames

    def update(self):
        self.timer += 1
        if self.timer >= self.interval:
            self.timer = 0
            self.mouth_open = not self.mouth_open
        return self.mouth_open
    
#Fantasmas ojos

class EyeAnimation:
    def __init__(self, interval=2000):  # 2 segundos
        self.interval = interval
        self.direction = 1  # 1 = derecha, -1 = izquierda
        self.last_switch = pygame.time.get_ticks()

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_switch >= self.interval:
            self.direction *= -1
            self.last_switch = now
        return self.direction

#Contador

def countdown(screen, font, center, go_sound=None):
    for count in ["3", "2", "1", "GO!"]:
        screen.fill((0, 0, 0))
        text = font.render(count, True, (255, 255, 0))
        rect = text.get_rect(center=center)
        screen.blit(text, rect)
        pygame.display.flip()

        if count == "GO!" and go_sound:
            go_sound.play()

        pygame.time.delay(1000)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
