import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

from bullet import Bullet
from defender import Defender

DISPLAY_X = 1000
DISPLAY_Y = 800
SPEED = 5
LIVES = 3


def keys_down(*keys):
    """Fake pygame.key.get_pressed() result with only `keys` held."""
    pressed = defaultdict(bool)
    for key in keys:
        pressed[key] = True
    return pressed


class DefenderTestCase(unittest.TestCase):
    def setUp(self) -> None:
        Bullet.bullets.clear()
        Bullet.bullet_count = 0
        Bullet.DISPLAY_X = DISPLAY_X
        self.defender = Defender(DISPLAY_X, DISPLAY_Y, SPEED, LIVES)
        self.screen = pygame.Surface((DISPLAY_X, DISPLAY_Y))

    def tearDown(self) -> None:
        Bullet.bullets.clear()


class DefenderInitTests(DefenderTestCase):
    def test_initial_state(self) -> None:
        self.assertEqual(self.defender.getLives(), LIVES)
        self.assertEqual(self.defender.getScore(), 0)
        self.assertEqual(self.defender.speed, SPEED)

    def test_starts_centred_at_bottom(self) -> None:
        self.assertEqual(
            self.defender.rect.center, (DISPLAY_X // 2, DISPLAY_Y - 10)
        )

    def test_image_is_scaled(self) -> None:
        self.assertEqual(self.defender.image.get_size(), (100, 60))


class DefenderMoveTests(DefenderTestCase):
    def move_with(self, *keys) -> int:
        start = self.defender.rect.x
        with patch("pygame.key.get_pressed", return_value=keys_down(*keys)):
            self.defender.move(self.screen)
        return self.defender.rect.x - start

    def test_no_keys_does_not_move(self) -> None:
        self.assertEqual(self.move_with(), 0)

    def test_left_arrow_moves_left(self) -> None:
        self.assertEqual(self.move_with(pygame.K_LEFT), -SPEED)

    def test_a_key_moves_left(self) -> None:
        self.assertEqual(self.move_with(pygame.K_a), -SPEED)

    def test_right_arrow_moves_right(self) -> None:
        self.assertEqual(self.move_with(pygame.K_RIGHT), SPEED)

    def test_d_key_moves_right(self) -> None:
        self.assertEqual(self.move_with(pygame.K_d), SPEED)

    def test_left_and_right_cancel_out(self) -> None:
        self.assertEqual(self.move_with(pygame.K_LEFT, pygame.K_RIGHT), 0)

    def test_clamped_at_left_edge(self) -> None:
        self.defender.rect.left = 0
        self.move_with(pygame.K_LEFT)
        self.assertEqual(self.defender.rect.left, 0)

    def test_clamped_at_right_edge(self) -> None:
        self.defender.rect.right = DISPLAY_X
        self.move_with(pygame.K_RIGHT)
        self.assertEqual(self.defender.rect.right, DISPLAY_X)


class DefenderShootTests(DefenderTestCase):
    def shoot_with(self, *keys) -> None:
        with patch("pygame.key.get_pressed", return_value=keys_down(*keys)):
            self.defender.shoot()

    def test_space_fires_upward_bullet_from_top_centre(self) -> None:
        self.shoot_with(pygame.K_SPACE)

        self.assertEqual(len(Bullet.bullets), 1)
        bullet = Bullet.bullets[0]
        self.assertEqual(bullet.direction, -1)
        self.assertEqual(bullet.rect.centerx, self.defender.rect.centerx)
        self.assertEqual(bullet.rect.centery, self.defender.rect.top)

    def test_no_space_does_not_fire(self) -> None:
        self.shoot_with()
        self.assertEqual(len(Bullet.bullets), 0)

    def test_only_one_defender_bullet_at_a_time(self) -> None:
        self.shoot_with(pygame.K_SPACE)
        self.shoot_with(pygame.K_SPACE)
        self.assertEqual(len(Bullet.bullets), 1)

    def test_can_fire_again_after_bullet_removed(self) -> None:
        self.shoot_with(pygame.K_SPACE)
        Bullet.bullets.clear()
        self.shoot_with(pygame.K_SPACE)
        self.assertEqual(len(Bullet.bullets), 1)

    def test_invader_bullet_does_not_block_shooting(self) -> None:
        Bullet(1, 10, 10)
        self.shoot_with(pygame.K_SPACE)
        self.assertEqual(len(Bullet.bullets), 2)


class DefenderLivesAndScoreTests(DefenderTestCase):
    def test_remove_life_decrements(self) -> None:
        self.defender.removeLife()
        self.assertEqual(self.defender.getLives(), LIVES - 1)

    def test_hit_removes_life_and_recentres(self) -> None:
        self.defender.rect.x = 0
        self.defender.hit()

        self.assertEqual(self.defender.getLives(), LIVES - 1)
        self.assertEqual(
            self.defender.rect.center, (DISPLAY_X // 2, DISPLAY_Y - 10)
        )

    def test_lives_reach_zero_after_enough_hits(self) -> None:
        for _ in range(LIVES):
            self.defender.hit()
        self.assertEqual(self.defender.getLives(), 0)

    def test_add_score_accumulates(self) -> None:
        self.defender.addScore(10)
        self.defender.addScore(30)
        self.assertEqual(self.defender.getScore(), 40)


class DefenderUpdateTests(DefenderTestCase):
    def test_update_moves_shoots_and_draws(self) -> None:
        keys = keys_down(pygame.K_RIGHT, pygame.K_SPACE)
        start_x = self.defender.rect.x
        with patch("pygame.key.get_pressed", return_value=keys):
            self.defender.update(self.screen)

        self.assertEqual(self.defender.rect.x, start_x + SPEED)
        self.assertEqual(len(Bullet.bullets), 1)
        # defender sprite was blitted onto the screen
        self.assertNotEqual(
            self.screen.get_at(self.defender.rect.center)[:3], (0, 0, 0)
        )


if __name__ == "__main__":
    unittest.main()
