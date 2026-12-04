# ---Imports--------------------------------------------------------------------
import datetime
import json
import pygame
import random
import os

pygame.mixer.pre_init(44100, -16, 2, 1024)
pygame.mixer.init()

from defender import Defender
from invader import Invader
import bullet
import barrier
import stats

# ---Defanitions---------------------------------------------------------------------
# changable
START_LIVES = 3
PLAYER_SPEED = 5
INVADER_SPEED = 1
INVADER_ROW_COUNT = 5
INVADER_COL_COUNT = 12
NUMBER_OF_BARRIERS = 4

# non changable
DISPLAY_X, DISPLAY_Y = 1000, 750
pygame.display.set_caption("Space Invaders")
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assests")

game_over_text = None
running = True
game_state = "menu"
game_recorded = False
start_time = datetime.datetime.now()
stats_path = "./stats.json"

# ---pygame setup------------------------------------------------------------------
pygame.init()
pygame.mixer.set_num_channels(16)

MUSIC_VOLUME = 0.20
pygame.mixer.music.load(ASSETS + "/sounds/bg.mpeg")
pygame.mixer.music.set_volume(MUSIC_VOLUME)
pygame.mixer.music.play(loops=-1)

screen = pygame.display.set_mode((DISPLAY_X, DISPLAY_Y))
clock = pygame.time.Clock()
FONT_PATH = os.path.join(ASSETS, "ATROX.TTF")
font = pygame.font.Font(FONT_PATH, 36)
big_font = pygame.font.Font(FONT_PATH, 80)

# ---Background-----------------------------------------------------------------
bg = pygame.image.load(ASSETS + "/images/space.png")
bg = pygame.transform.scale(bg, (DISPLAY_X, DISPLAY_Y))

# ---define objects-----------------------------------------------------------------
defender = Defender(DISPLAY_X, DISPLAY_Y, PLAYER_SPEED, START_LIVES)
bullet.Bullet.defender = defender
bullet.Bullet.DISPLAY_X = DISPLAY_X
Invader.speed = INVADER_SPEED
Invader.DISPLAY_X = DISPLAY_X
Invader.DISPLAY_Y = DISPLAY_Y
for x in range(INVADER_ROW_COUNT):
    for y in range(INVADER_COL_COUNT):
        Invader(x, y, INVADER_COL_COUNT)
for b in range(NUMBER_OF_BARRIERS):
    barrier.Barrier(b * 200 + 170, DISPLAY_Y - 200, 6)


# ---Functions-------------------------------------------------------------------
def main_menu():
    screen.fill((0, 0, 0))
    stats = get_stats()

    title_text = big_font.render("Space Invaders", True, (255, 255, 255))
    title_rect = title_text.get_rect(center=(DISPLAY_X // 2, DISPLAY_Y // 2 - 50))
    screen.blit(title_text, title_rect)

    highScore = font.render(
        f"highScore: {stats['highest_score']}    |   Total playtime {stats['total_play_time']} minutes",
        True,
        (255, 255, 255),
    )
    instruction_rect = highScore.get_rect(center=(DISPLAY_X // 2, DISPLAY_Y // 2 + 100))
    screen.blit(highScore, instruction_rect)

    instruction_text = font.render("Press Enter to Start", True, (255, 255, 255))
    instruction_rect = instruction_text.get_rect(
        center=(DISPLAY_X // 2, DISPLAY_Y // 2 + 50)
    )
    screen.blit(instruction_text, instruction_rect)


def game_over():
    stats = get_stats()
    screen.fill((0, 0, 0))

    title_text = big_font.render("GAME OVER", True, (255, 255, 255))
    title_rect = title_text.get_rect(center=(DISPLAY_X // 2, 150))
    screen.blit(title_text, title_rect)

    score = font.render(f"Score: {stats['latest_score']}", True, (255, 255, 255))
    instruction_rect = score.get_rect(center=(DISPLAY_X // 2, 230))
    screen.blit(score, instruction_rect)

    highScore = font.render(
        f"highScore: {stats['highest_score']}", True, (255, 255, 255)
    )
    instruction_rect = highScore.get_rect(center=(DISPLAY_X // 2, 280))
    screen.blit(highScore, instruction_rect)

    bullets_shot = font.render(
        f"Bullets shot: {stats['latest_bullets_shot']}", True, (255, 255, 255)
    )
    instruction_rect = bullets_shot.get_rect(center=(DISPLAY_X // 2, 340))
    screen.blit(bullets_shot, instruction_rect)

    duration = font.render(
        f"Game duration: {stats['latest_duration']}", True, (255, 255, 255)
    )
    instruction_rect = duration.get_rect(center=(DISPLAY_X // 2, 390))
    screen.blit(duration, instruction_rect)

    invaders = font.render(
        f"Invaders remaining: {stats['latest_invaders_remaining']}",
        True,
        (255, 255, 255),
    )
    instruction_rect = invaders.get_rect(center=(DISPLAY_X // 2, 440))
    screen.blit(invaders, instruction_rect)

    instruction_text = font.render("Press Enter to Re-Start", True, (255, 255, 255))
    instruction_rect = instruction_text.get_rect(
        center=(DISPLAY_X // 2, 550)
    )
    screen.blit(instruction_text, instruction_rect)


def save_stats():
    # Add stat object to ./stats.json based on state of stats.py global variables
    end_time = datetime.datetime.now()
    barrier_health = (
        sum(barrier.get_health() for barrier in barrier.Barrier.barriers)
        / len(barrier.Barrier.barriers)
        if barrier.Barrier.barriers
        else 0
    )

    if os.path.isfile(stats_path):
        with open(stats_path, "r") as file:
            history = json.load(file)
    else:
        history = []

    history.append(
        {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "score": defender.getScore(),
            "bullets_shot": bullet.Bullet.getBulletCount(bullet.Bullet),
            "invaders_remaining": len(Invader.invaders),
            "barrier_health": barrier_health,
            "lives_remaining": defender.getLives(),
        }
    )

    with open(stats_path, "w") as file:
        json.dump(history, file)


def get_stats():
    with open("./stats.json", "r") as file:
        history = json.load(file)

    highest_score = max((game["score"] for game in history), default=0)
    total_bullets = sum(game["bullets_shot"] for game in history)
    total_play_time = (
        sum(
            (
                datetime.datetime.fromisoformat(game["end_time"])
                - datetime.datetime.fromisoformat(game["start_time"])
            ).total_seconds()
            for game in history
        )
        // 60
    )
    latest_score = history[-1]["score"] if history else 0
    latest_game = history[-1] if history else {}
    latest_duration = "0:00"
    if latest_game:
        duration_seconds = int(
            (
                datetime.datetime.fromisoformat(latest_game["end_time"])
                - datetime.datetime.fromisoformat(latest_game["start_time"])
            ).total_seconds()
        )
        minutes, seconds = divmod(max(duration_seconds, 0), 60)
        latest_duration = f"{minutes}:{seconds:02d}"

    return {
        "highest_score": highest_score,
        "total_bullets": total_bullets,
        "total_play_time": total_play_time,
        "latest_score": latest_score,
        "latest_bullets_shot": latest_game.get("bullets_shot", 0),
        "latest_invaders_remaining": latest_game.get("invaders_remaining", 0),
        "latest_duration": latest_duration,
    }


def check_game_over():
    if defender.getLives() <= 0:
        return True
    if Invader.bellowBarriers():
        return True
    return False


def reset_game():
    global defender, start_time, game_recorded

    Invader.invaders.clear()
    Invader.total_num_invaders = 0
    Invader.direction = 1
    Invader.animation_frame = 0
    Invader.last_animation_update = pygame.time.get_ticks()
    bullet.Bullet.bullets.clear()
    bullet.Bullet.bullet_count = 0
    barrier.Barrier.barriers.clear()

    defender = Defender(DISPLAY_X, DISPLAY_Y, PLAYER_SPEED, START_LIVES)
    bullet.Bullet.defender = defender
    for row in range(INVADER_ROW_COUNT):
        for column in range(INVADER_COL_COUNT):
            Invader(row, column, INVADER_COL_COUNT)
    for index in range(NUMBER_OF_BARRIERS):
        barrier.Barrier(index * 200 + 170, DISPLAY_Y - 200, 6)

    start_time = datetime.datetime.now()
    game_recorded = False


def finish_game():
    global game_state, game_recorded

    if game_state != "playing":
        return
    if not game_recorded:
        save_stats()
        game_recorded = True
    game_state = "game_over"


if not os.path.isfile(stats_path):
    with open(stats_path, "w") as file:
        json.dump([], file)

# ---main loop--------------------------------------------------------------------
while running:
    # event handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            finish_game()
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                finish_game()
                running = False
            if event.key == pygame.K_RETURN and game_state in ["menu", "game_over"]:
                reset_game()
                game_state = "playing"

    if game_state == "menu":
        main_menu()

    elif game_state == "game_over":
        game_over()

    elif game_state == "playing":
        # draw background
        screen.blit(bg, (0, 0))

        # update objects
        defender.update(screen)
        Invader.updateAll(screen)
        bullet.Bullet.updateAll(screen)
        for b in barrier.Barrier.barriers:
            b.update(screen)
        stats.update(screen, defender)

        # game over
        if check_game_over():
            finish_game()

    pygame.display.flip()  # load display

    clock.tick(60)  # limits FPS to 60

pygame.mixer.music.stop()
pygame.mixer.quit()
pygame.quit()
