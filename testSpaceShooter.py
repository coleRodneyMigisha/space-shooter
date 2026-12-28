import random
import unittest

from spaceShooterUI import follow
from spaceShooterLogic import KILLS_PER_LEVEL, SHIP, SHIP_Y, WIDTH, Game, Thing

FRAME = 1 / 60


class TestSpaceShooter(unittest.TestCase):
    def quiet_game(self):
        game = Game()
        game.next_enemy = 1e9
        return game

    def test_ship_stays_on_screen(self):
        game = self.quiet_game()
        for direction, edge in ((-1, SHIP / 2), (1, WIDTH - SHIP / 2)):
            for _ in range(300):
                game.update(FRAME, direction)
            self.assertEqual(game.ship.x, edge)

    def test_shooting_an_enemy(self):
        game = self.quiet_game()
        game.enemies = [Thing(game.ship.x, 300, 0)]
        for _ in range(60):
            game.update(FRAME, shooting=True)
        self.assertEqual((game.enemies, game.score, game.kills), ([], 10, 1))

    def test_no_bullet_slips_through_on_a_slow_phone(self):
        for gap in range(20, 300):
            game = self.quiet_game()
            game.kills = 14 * KILLS_PER_LEVEL  # the fastest enemies
            enemy = Thing(100, 100, 110 + 18 * 15)
            game.enemies, game.bullets = [enemy], [Thing(100, 100 + gap, -520)]
            while game.bullets and enemy in game.enemies:
                game.update(0.1)
            self.assertNotIn(enemy, game.enemies, f'missed from {gap} pixels')

    def test_level_goes_up(self):
        game = Game()
        game.kills = KILLS_PER_LEVEL
        self.assertEqual(game.level, 2)

    def test_three_hits_end_the_game(self):
        game = self.quiet_game()
        for lives in (2, 1, 0):
            game.safe = 0
            game.enemies = [Thing(game.ship.x, SHIP_Y, 0)]
            game.update(FRAME)
            self.assertEqual(game.lives, lives)
        self.assertTrue(game.over)

    def test_random_play_never_breaks(self):
        random.seed(1)
        for _ in range(20):
            game = Game()
            for _ in range(5000):
                game.update(random.choice([0, FRAME, 5]), random.choice([-1, 0, 1]), random.random() < 0.7)
                self.assertLess(len(game.enemies) + len(game.bullets), 200)

    def test_ship_follows_a_finger_without_shaking(self):
        game = self.quiet_game()
        for target in (100, 400):
            for _ in range(120):
                game.update(FRAME, follow(target, game.ship.x, FRAME))
            self.assertAlmostEqual(game.ship.x, target)


if __name__ == '__main__':
    unittest.main()
