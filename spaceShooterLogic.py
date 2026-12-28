import random
from dataclasses import dataclass

WIDTH, HEIGHT = 480, 640
SHIP, ENEMY = 36, 32     # sizes in pixels
SHIP_SPEED = 320         # pixels per second
RELOAD = 0.22            # seconds between shots
KILLS_PER_LEVEL = 10


@dataclass
class Thing:
    x: float
    y: float
    speed: float = 0


def touching(a, b, distance):
    return abs(a.x - b.x) < distance and abs(a.y - b.y) < distance


class Game:
    """The whole game without any drawing. Call update() once per frame."""

    def __init__(self, height=HEIGHT):
        self.height = height
        self.ship = Thing(WIDTH / 2, height - 60)
        self.bullets, self.enemies = [], []
        self.score, self.kills, self.lives = 0, 0, 3
        self.reload = self.next_enemy = self.safe = 0
        self.over = False

    @property
    def level(self):
        return 1 + self.kills // KILLS_PER_LEVEL

    def update(self, seconds, direction=0, shooting=False):
        if self.over:
            return
        seconds = min(seconds, 0.04)  # a slow frame must not let things jump through each other
        self.reload -= seconds
        self.next_enemy -= seconds
        self.safe -= seconds

        self.ship.x = max(SHIP / 2, min(WIDTH - SHIP / 2, self.ship.x + direction * SHIP_SPEED * seconds))
        if shooting and self.reload <= 0:
            self.bullets.append(Thing(self.ship.x, self.ship.y - SHIP / 2, -520))
            self.reload = RELOAD
        if self.next_enemy <= 0:
            speed = random.uniform(70, 110) + 18 * min(self.level, 15)
            self.enemies.append(Thing(random.uniform(ENEMY, WIDTH - ENEMY), -ENEMY, speed))
            self.next_enemy = max(0.25, 1.1 - 0.08 * self.level)

        for thing in self.bullets + self.enemies:
            thing.y += thing.speed * seconds
        self.bullets = [b for b in self.bullets if b.y > -10]

        for bullet in self.bullets[:]:
            for enemy in self.enemies:
                if touching(bullet, enemy, ENEMY / 2 + 3):
                    self.score += 10 * self.level
                    self.kills += 1
                    self.enemies.remove(enemy)
                    self.bullets.remove(bullet)
                    break

        for enemy in self.enemies[:]:
            hit = touching(enemy, self.ship, (SHIP + ENEMY) / 2 - 6)
            if hit or enemy.y > self.height + ENEMY:
                self.enemies.remove(enemy)
                if self.safe <= 0:
                    self.lives -= 1
                    self.safe = 1  # one second to recover
        self.over = self.lives <= 0
