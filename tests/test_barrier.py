import os
import unittest

import pygame

os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["SDL_VIDEODRIVER"] = "dummy"

pygame.init()

from barrier import Barrier

"""
This unit test ensures that the radius destruction for a barrier being hit is working as expected.
The unit test can accept variables for the are that is hit (by row, column, and the radius that should be destroyed)

With the following grid layout and a radius input of 1:
[
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 1, 1, 0, 0, 0, 0, 1, 1, 1],
    [1, 1, 0, 0, 0, 0, 0, 0, 1, 1],
]

If (0, 0) is hit, 3 are expected to be destroyed
If (1, 0) is hit, 5 are expected to be destroyed
If (2, 2) is hit, 9 are expected to be destroyed
"""
class BarrierDestructionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.barrier = Barrier(1 * 200 + 170, 20 - 200, 6)

    def test_radius_destruction(self, row=2, col=2, radius=1):
        initial_ones = sum(r.count(1) for r in self.barrier.grid)

        expected_destroyed = sum(
            1
            for r in range(self.barrier.rows)
            for c in range(self.barrier.cols)
            if max(abs(r - row), abs(c - col)) <= radius
            and self.barrier.grid[r][c] == 1
        )

        self.barrier.destroy_radius(row, col, radius)

        remaining_ones = sum(r.count(1) for r in self.barrier.grid)

        print(
            f"Initial Barrier block count: {initial_ones}\nRemaining Barrier block count: {remaining_ones}\nExpected Destroyed: {expected_destroyed}\n\nSettings: Row {row}, Col {col}, Radius {radius}"
        )

        self.assertEqual(remaining_ones, initial_ones - expected_destroyed)

if __name__ == "__main__":
    unittest.main()