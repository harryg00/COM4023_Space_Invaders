import os
import unittest
from unittest.mock import MagicMock, patch

os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

pygame.init()

import stats


class FakeDefender:
    def __init__(self, score: int, lives: int) -> None:
        self._score = score
        self._lives = lives

    def getScore(self) -> int:
        return self._score

    def getLives(self) -> int:
        return self._lives


class WriteTests(unittest.TestCase):
    def test_write_blits_text_with_midleft_at_position(self) -> None:
        screen = MagicMock()
        stats.write("hello", stats.green, 10, 40, screen)

        screen.blit.assert_called_once()
        _, rect = screen.blit.call_args[0]
        self.assertEqual(rect.midleft, (10, 40))

    def test_write_draws_visible_pixels(self) -> None:
        screen = pygame.Surface((600, 120), pygame.SRCALPHA)
        stats.write("score: 5", stats.green, 10, 60, screen)

        # get_bounding_rect ignores fully transparent pixels
        self.assertGreater(screen.get_bounding_rect().width, 0)

    def test_write_longer_text_is_wider(self) -> None:
        short = MagicMock()
        long = MagicMock()
        stats.write("a", stats.white, 0, 0, short)
        stats.write("aaaaaaaa", stats.white, 0, 0, long)

        self.assertGreater(long.blit.call_args[0][1].width, short.blit.call_args[0][1].width)


class UpdateTests(unittest.TestCase):
    def run_update(self, score: int, lives: int) -> MagicMock:
        screen = MagicMock()
        with patch("stats.write") as write:
            stats.update(screen, FakeDefender(score, lives))
        return write

    def test_update_writes_score_and_lives(self) -> None:
        write = self.run_update(120, 2)

        self.assertEqual(write.call_count, 2)
        texts = [call.args[0] for call in write.call_args_list]
        self.assertEqual(texts, ["score: 120", "Lives: 2"])

    def test_update_uses_green_and_expected_positions(self) -> None:
        write = self.run_update(0, 3)

        score_call, lives_call = write.call_args_list
        self.assertEqual(score_call.args[1:4], (stats.green, 10, 40))
        self.assertEqual(lives_call.args[1:4], (stats.green, 770, 40))

    def test_update_passes_screen_through(self) -> None:
        screen = MagicMock()
        with patch("stats.write") as write:
            stats.update(screen, FakeDefender(0, 3))

        for call in write.call_args_list:
            self.assertIs(call.args[4], screen)

    def test_update_reflects_zero_lives(self) -> None:
        write = self.run_update(50, 0)
        self.assertEqual(write.call_args_list[1].args[0], "Lives: 0")

    def test_update_renders_to_real_surface(self) -> None:
        screen = pygame.Surface((1000, 100), pygame.SRCALPHA)
        stats.update(screen, FakeDefender(10, 3))
        self.assertGreater(screen.get_bounding_rect().width, 0)


if __name__ == "__main__":
    unittest.main()
