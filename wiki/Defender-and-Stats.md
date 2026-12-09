# Defender and Stats

> **Author:** Oscar Pocock

The **Defender** is the player-controlled ship at the bottom of the screen. The **Stats** module draws the heads-up display (HUD), showing the player's score and remaining lives.

## Defender

### Responsibilities

The `Defender` class in `defender.py` owns the player's movement, shooting, lives, and score.

| Method | What it does |
| --- | --- |
| `__init__(dis_x, dis_y, speed, Lives)` | Loads and scales the ship sprite, stores the starting lives and speed, sets the score to zero, and positions the ship at the bottom centre of the display. |
| `update(screen)` | Runs movement and shooting, then draws the ship. Call once per frame. |
| `move(screen)` | Reads the keyboard and moves the ship. Left arrow / **A** moves left; right arrow / **D** moves right. The ship is clamped to the screen edges. |
| `shoot()` | Fires a `Bullet` upwards from the top centre of the ship when **Space** is held and no defender bullet is already active. |
| `hit()` | Removes one life and returns the ship to its starting position after a hit. |
| `getLives()` / `removeLife()` | Read the remaining lives / decrement the lives counter. |
| `getScore()` / `addScore(n)` | Read the score / add points for a destroyed invader. |

### Controls and gameplay rules

- Move with **← / →** or **A / D**; hold **Space** to fire.
- The ship cannot move beyond the screen edges. Pressing left and right together cancels out.
- Only one defender bullet may be active at a time (`Bullet.hasDefenderBullet()`). Invader bullets do not prevent the player from firing.
- When the defender is hit, it loses a life and respawns at the centre. `main.py` checks whether lives have reached zero and handles game over.

### Position and appearance

- **Sprite:** `assests/images/defender.png`, scaled to **100 × 60 px**.
- **Starting position:** horizontally centred, 10 px from the bottom edge: `rect.center = (dis_x // 2, dis_y - 10)`.
- **Speed and lives:** passed into the class from `main.py` (`PLAYER_SPEED` and `START_LIVES`) so they can be tuned in one place.

## Stats HUD

### Displayed values

The HUD is implemented in `stats.py`. It reads values from the defender and draws them in green using the game's retro font; it does not change game state.

| Display | Text | Position |
| --- | --- | --- |
| Score | `score: <current score>` | `(10, 40)` — top left |
| Lives | `Lives: <remaining lives>` | `(770, 40)` — top right |

The `write(txt, colour, X, Y, screen)` helper renders text and places its middle-left edge at `(X, Y)`. The HUD uses `assests/ATROX.TTF` at size 80.

> **Persistent end-of-game statistics:** High score, play time, bullets shot, and related values are saved to and read from `stats.json` by `save_stats()` and `get_stats()` in `main.py`.

## Data flow

```text
Keyboard ──► Defender.move / Defender.shoot ──► Bullet
                                                   │ hits invader
                                Defender.addScore ◄┘
Invader bullet ──► Defender.hit ──► removeLife
Defender.getScore / getLives ──► stats.update ──► screen
```

## Development notes

1. The `Defender` class and sprite loading were added, followed by left/right movement.
2. Screen clamping (`rect.clamp_ip(screen.get_rect())`) prevents the ship moving off-screen.
3. Shooting was added with `Bullet` objects and limited to one active player bullet.
4. Lives and score methods let bullet collision handling update the defender.
5. **A / D** controls were added alongside the arrow keys.
6. The HUD was added in `stats.py` and unified on the game's font.
7. The stats and death screens in PR #56 use the final score and lives, alongside persistent data in `stats.json`.
8. Unit tests cover both modules (`tests/test_defender.py` and `tests/test_stats.py`) and run through GitHub Actions.

### Known limitations

- `Defender.hit()` contains an empty `if lives <= 0: pass` placeholder. Game-over handling currently lives in `main.py`.
- Defender input is read directly through `pygame.key.get_pressed()`, so tests need to patch keyboard input.
- `stats.py` calls `pygame.init()` and loads its font at import time.

## Testing

Tests use `unittest` test cases run through `pytest`. Set `SDL_VIDEODRIVER=dummy` and `SDL_AUDIODRIVER=dummy` to run pygame headlessly, including in GitHub Actions.

### Defender tests

| Area | Coverage |
| --- | --- |
| Initialization | Initial values, starting position, and sprite size. |
| Movement | No input, arrow keys, **A / D**, simultaneous left/right input, and screen-edge clamping. |
| Shooting | Space fires upward from the ship; no firing without Space; one player bullet at a time; firing resumes after removal; invader bullets do not block firing. |
| Lives and score | Life decrement, hit and respawn, reaching zero lives, and accumulated score. |
| Frame update | Movement, shooting, and drawing in one update. |

### Stats tests

| Area | Coverage |
| --- | --- |
| `write` | Text blitting and alignment, visible pixels, and width for longer text. |
| `update` | Score and lives text, green colour and expected positions, screen forwarding, zero lives, and drawing to a real surface. |

### Manual checks

- Run `python main.py`; check movement with arrow keys and **A / D**, including both screen edges.
- Check that **Space** fires only one bullet at a time.
- Check that a hit reduces the HUD life count and returns the ship to the centre.
- Check that destroying an invader increases the displayed score.

## Test results

Run the tests with:

```sh
python -m pytest -v tests
```

| Test file | Passed | Failed |
| --- | ---: | ---: |
| `tests/test_defender.py` | 21 | 0 |
| `tests/test_stats.py` | 8 | 0 |
| **Full suite (including `test_invader.py`)** | **31** | **0** |

The recorded full-suite run completed in about 0.06 seconds. GitHub Actions also runs the tests on pushes and pull requests using Python 3.12 and headless SDL drivers.

### Testing notes

- The drawing tests use `Surface.get_bounding_rect()` because `pygame.surfarray` requires NumPy, which is not listed in `requirements.txt`.
- `Bullet.DISPLAY_X` must be set before creating a bullet because it is used for stereo panning of the shooting sound. The defender tests set it in `setUp`.
- **Manual test results:** _Fill in after running the manual checks above._

## Related files

| File | Purpose |
| --- | --- |
| [`defender.py`](../blob/main/defender.py) | `Defender` class. |
| [`stats.py`](../blob/main/stats.py) | HUD helpers: `write` and `update`. |
| [`bullet.py`](../blob/main/bullet.py) | Bullet behaviour and collision callbacks for score and hits. |
| [`main.py`](../blob/main/main.py) | Creates and updates the defender and HUD; handles game over and persistent stats. |
| `assests/images/defender.png` | Defender sprite. |
| `assests/ATROX.TTF` | HUD font. |
| [`tests/test_defender.py`](../blob/main/tests/test_defender.py) | Defender unit tests. |
| [`tests/test_stats.py`](../blob/main/tests/test_stats.py) | HUD unit tests. |
| [`.github/workflows/tests.yml`](../blob/main/.github/workflows/tests.yml) | Workflow that runs the tests. |
