import random
import sys
from pathlib import Path

import pygame

from spaceShooterLogic import ENEMY, HEIGHT, SHIP, SHIP_SPEED, WIDTH, Game

BLACK, WHITE, GREY = (15, 15, 15), (240, 240, 240), (120, 120, 120)
GREEN, RED, YELLOW = (106, 191, 105), (224, 112, 112), (200, 184, 64)
ON_PHONE = hasattr(sys, 'getandroidapilevel')
PAUSE_BUTTON = pygame.Rect(WIDTH - 60, 0, 60, 50)


def phone_height(display):
    """Make the game as tall as the phone, so it fills the screen without stretching."""
    long, short = max(display.current_w, display.current_h), min(display.current_w, display.current_h)
    return max(HEIGHT, min(1200, WIDTH * long // max(short, 1)))


def follow(finger_x, ship_x, seconds):
    """The direction, from -1 to 1, that takes the ship to the finger without overshooting."""
    return max(-1, min(1, (finger_x - ship_x) / (SHIP_SPEED * max(seconds, 0.001))))


def draw(screen, fonts, game, stars, paused):
    big, small = fonts
    screen.fill(BLACK)
    for x, y in stars:
        screen.set_at((x, y), GREY)
    x, y, half = game.ship.x, game.ship.y, SHIP / 2
    if game.safe <= 0 or int(game.safe * 10) % 2:  # blink after a hit
        pygame.draw.polygon(screen, GREEN, [(x, y - half), (x + half, y + half), (x, y + half / 2), (x - half, y + half)])
    for bullet in game.bullets:
        pygame.draw.rect(screen, YELLOW, (bullet.x - 2, bullet.y - 8, 4, 12))
    for enemy in game.enemies:
        body = pygame.Rect(0, 0, ENEMY, ENEMY * 0.7)
        body.center = enemy.x, enemy.y
        pygame.draw.rect(screen, RED, body, border_radius=8)
        pygame.draw.circle(screen, BLACK, (enemy.x - 7, enemy.y), 3)
        pygame.draw.circle(screen, BLACK, (enemy.x + 7, enemy.y), 3)

    screen.blit(small.render(f'score {game.score}   level {game.level}   lives {game.lives}', True, WHITE), (12, 10))
    for x in (WIDTH - 34, WIDTH - 22):
        pygame.draw.rect(screen, GREY, (x, 12, 6, 18))
    if game.over or paused:
        title = 'GAME OVER' if game.over else 'PAUSED'
        hint = 'tap to ' if ON_PHONE else 'R to ' if game.over else 'P to '
        hint += 'play again' if game.over else 'carry on'
        for font, text, place in ((big, title, game.height / 2 - 20), (small, hint, game.height / 2 + 25)):
            image = font.render(text, True, WHITE)
            screen.blit(image, image.get_rect(center=(WIDTH / 2, place)))


def main():
    pygame.init()
    pygame.display.set_icon(pygame.image.load(Path(__file__).with_name('space_shooter_logo.png')))
    pygame.display.set_caption('space shooter: arrows move, space shoots, P pauses, R restarts')
    height = phone_height(pygame.display.Info()) if ON_PHONE else HEIGHT
    screen = pygame.display.set_mode((WIDTH, height), pygame.SCALED | pygame.RESIZABLE)
    fonts = pygame.font.Font(None, 56), pygame.font.Font(None, 26)
    stars = [(random.randrange(WIDTH), random.randrange(height)) for _ in range(80)]
    clock, game, paused = pygame.time.Clock(), Game(height), False
    finger = None  # where the finger (or the mouse) is held down

    while True:
        seconds = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.WINDOWFOCUSLOST:
                paused, finger = True, None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.over:
                    game, paused = Game(height), False
                elif paused or PAUSE_BUTTON.collidepoint(event.pos):
                    paused = not paused
                else:
                    finger = event.pos[0]
            if event.type == pygame.MOUSEMOTION and finger is not None:
                finger = event.pos[0]
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                finger = None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_AC_BACK:  # the phone's back button
                    pygame.quit()
                    return
                if event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_r:
                    game, paused = Game(height), False
        if not paused:
            keys = pygame.key.get_pressed()
            direction = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
            if finger is not None:
                direction = follow(finger, game.ship.x, seconds)
            game.update(seconds, direction, keys[pygame.K_SPACE] or finger is not None)
        draw(screen, fonts, game, stars, paused)
        pygame.display.flip()


if __name__ == '__main__':
    main()
