import pygame
import os
from bullet import Bullet

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assests")


class Defender:
    global P_score

    def __init__(self, dis_x, dis_y, speed, Lives):
        self.lives = Lives
        self.score = 0
        self.speed = speed
        img = pygame.image.load(ASSETS + "/images/defender.png").convert_alpha()
        self.image = pygame.transform.scale(img, (100, 60))
        self.rect = self.image.get_rect()
        self.rect.center = (dis_x // 2, dis_y - 10)
        self.Dis_x = dis_x
        self.Dis_y = dis_y

    def update(self, screen):
        self.move(screen)
        self.shoot()
        screen.blit(self.image, self.rect)

    def move(self, screen):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed

        self.rect.clamp_ip(screen.get_rect())

    def shoot(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and not Bullet.has_defender_bullet():
            Bullet(-1, self.rect.centerx, self.rect.top)

    def hit(self):
        self.removeLife()

        if self.getLives() <= 0:
            # game oevr
            pass

        # reset player to centre
        self.rect.center = (self.Dis_x // 2, self.Dis_y - 10)

    def getLives(self):
        return self.lives

    def removeLife(self):
        self.lives -= 1

    def addScore(self, score):
        self.score += score

    def getScore(self):
        return self.score
