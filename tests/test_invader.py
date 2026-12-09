import os
import unittest
from unittest.mock import patch

os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

pygame.init()

from invader import Invader


class InvaderUpdateTests(unittest.TestCase):
    def setUp(self) -> None:
        Invader.invaders.clear()
        Invader.total_num_invaders = 0
        Invader.direction = 1
        Invader.animation_frame = 0
        Invader.last_animation_update = 0
        self.screen = pygame.Surface((Invader.DISPLAY_X, Invader.DISPLAY_Y))

    def test_row_selects_expected_sprite_score(self) -> None:
        expected_scores = (40, 20, 20, 10, 10)

        for row, expected_score in enumerate(expected_scores):
            with self.subTest(row=row):
                invader = Invader(row, 0, 1)
                self.assertEqual(invader.score, expected_score)

        self.assertEqual(Invader.total_num_invaders, len(expected_scores))

    def test_current_speed_increases_as_invaders_are_removed(self) -> None:
        invaders = [Invader(row, 0, 1) for row in range(3)]

        self.assertEqual(Invader.currentSpeed(), Invader.speed)

        Invader.invaders.remove(invaders[0])
        self.assertEqual(Invader.currentSpeed(), Invader.speed * 2)

        Invader.invaders.clear()
        self.assertEqual(Invader.currentSpeed(), 0.0)

    def test_current_speed_reaches_maximum_with_one_invader_remaining(self) -> None:
        invaders = [Invader(row, 0, 1) for row in range(4)]
        Invader.invaders.remove(invaders[0])
        Invader.invaders.remove(invaders[1])
        Invader.invaders.remove(invaders[2])

        self.assertEqual(
            Invader.currentSpeed(), Invader.speed * Invader.MAX_SPEED_MULTIPLIER
        )

    def test_bellow_barriers_checks_barrier_line(self) -> None:
        invader = Invader(0, 0, 1)
        barrier_line = Invader.DISPLAY_Y - 200
        invader.rect.bottom = barrier_line - 1
        self.assertFalse(Invader.bellowBarriers())

        invader.rect.bottom = barrier_line
        self.assertTrue(Invader.bellowBarriers())

    def test_update_all_advances_animation_frame(self) -> None:
        invader = Invader(0, 0, 1)

        with (
            patch("pygame.time.get_ticks", side_effect=(0, 250)),
            patch("invader.random.random", return_value=1),
        ):
            Invader.updateAll(self.screen)
            first_pose = invader.image
            Invader.updateAll(self.screen)

        self.assertIsNot(invader.image, first_pose)

    def test_update_all_reverses_and_drops_at_screen_edge(self) -> None:
        invader = Invader(0, 0, 1)
        invader.rect.right = Invader.DISPLAY_X - Invader.EDGE_MARGIN
        invader.float_x = float(invader.rect.x)
        original_x = invader.rect.x
        original_y = invader.rect.y

        with (
            patch("pygame.time.get_ticks", return_value=0),
            patch("invader.random.random", return_value=1),
        ):
            Invader.updateAll(self.screen)

        self.assertEqual(Invader.direction, -1)
        self.assertEqual(invader.rect.y, original_y + Invader.DROP_DISTANCE)
        self.assertEqual(invader.rect.x, original_x - 1)

    def test_update_all_reverses_and_drops_at_left_edge(self) -> None:
        invader = Invader(0, 0, 1)
        Invader.direction = -1
        invader.rect.left = Invader.EDGE_MARGIN
        invader.float_x = float(invader.rect.x)
        original_x = invader.rect.x
        original_y = invader.rect.y

        with (
            patch("pygame.time.get_ticks", return_value=0),
            patch("invader.random.random", return_value=1),
        ):
            Invader.updateAll(self.screen)

        self.assertEqual(Invader.direction, 1)
        self.assertEqual(invader.rect.y, original_y + Invader.DROP_DISTANCE)
        self.assertEqual(invader.rect.x, original_x + 1)


if __name__ == "__main__":
    unittest.main()
