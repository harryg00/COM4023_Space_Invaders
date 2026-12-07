import os

import pygame

pygame.init()

# colours
white = (255, 255, 255)
green = (0, 255, 0)
blue = (0, 0, 128)

# font
global font, scoretxt, livestxt
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assests")
font = pygame.font.Font(os.path.join(ASSETS, "ATROX.TTF"), 80)


# write text function
def write(txt, colour1, X, Y, screen):
    text = font.render(
        txt,
        True,
        colour1,
    )
    textRect = text.get_rect()
    textRect.midleft = (X, Y)
    screen.blit(text, textRect)


def update(screen, defender):
    # score update
    scoretxt = "score: " + str(defender.getScore())
    # score
    write(scoretxt, green, 10, 40, screen)

    # lives updates
    livestxt = "Lives: " + str(defender.getLives())
    # lives
    write(livestxt, green, 770, 40, screen)
    # write(livestxt, green, white, 700, 100, screen )q
