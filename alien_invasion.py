"""
Alien Invasion: Purple Edition
Track 2 Assets, Final
Raymond Black
Creating a basic 'Space Invader'-type game in pieces
Resources: Copied from tutorial videos
2026-12-03
"""

import sys
import pygame
from settings import Settings
from game_stats import GameStats
from ship import Ship
from arsenal import Arsenal
from alien_fleet import AlienFleet
from time import sleep
from button import Button
from hud import HUD
from shipboom import ShipExplosion
from alienboom import AlienExplosion


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, create resources, and set up audio/visual configurations."""
        pygame.init()
        self.settings = Settings()
        self.settings.initialize_dynamic_settings()

        self.screen = pygame.display.set_mode(
            (self.settings.screen_w, self.settings.screen_h)
        )
        pygame.display.set_caption(self.settings.name)

        self.bg = pygame.image.load(self.settings.bg_file)
        self.bg = pygame.transform.scale(
            self.bg, (self.settings.screen_w, self.settings.screen_h)
        )

        self.game_stats = GameStats(self)
        self.HUD = HUD(self)
        self.running = True
        self.clock = pygame.time.Clock()

        pygame.mixer.init()
        pygame.mixer.music.load(self.settings.bg_music)
        pygame.mixer.music.set_volume(0.2)
        self.laser_sound = pygame.mixer.Sound(self.settings.laser_sound)
        self.laser_sound.set_volume(0.2)
        self.impact_sound = pygame.mixer.Sound(self.settings.impact_sound)
        self.impact_sound.set_volume(0.2)

        self.ship = Ship(self, Arsenal(self))
        self.alien_fleet = AlienFleet(self)
        self.alien_fleet.create_fleet()

        self.play_button = Button(self, "PLAY")
        self.game_active = False

        # ship explosion
        self.ship_explosion = pygame.mixer.Sound(self.settings.ship_explosion_sound)
        self.ship_explosion.set_volume(0.2)
        self.ship_explosion_animation = ShipExplosion(self.settings)

        # calling sound file that plays when clicking PLAY
        self.play_sound = pygame.mixer.Sound(self.settings.play_button_sound)
        self.play_sound.set_volume(0.5)

        # calling sound file that plays when game ends
        self.game_over = pygame.mixer.Sound(self.settings.game_over)
        self.game_over.set_volume(0.5)

        # alien explosion
        self.alien_explosions = pygame.sprite.Group()

    def run_game(self):
        """Start the main loop for the game, process updates and render frames."""

        while self.running:
            self._check_events()
            if self.game_active:
                # adding ship explosion stuff
                if self.ship_explosion_animation.active:
                    self.ship_explosion_animation.update()
                    if not self.ship_explosion_animation.active:
                        self._finish_ship_hit()
                else:
                    self.ship.update()
                    self.alien_fleet.update_fleet()
                    # alien explosion code reference
                    self.alien_explosions.update()
                    self._check_collisions()
            self._update_screen()
            self.clock.tick(self.settings.FPS)

    def _check_collisions(self):
        """
        Check for ship collisioons, aliens/bottom of the screen collisions,
        and projectiles/alien collisions.
        """
        if self.ship.check_collisions(self.alien_fleet.fleet):
            self._check_game_status()

        if self.alien_fleet.check_fleet_bottom():
            self._check_game_status()
        collisions = self.alien_fleet.check_collisions(self.ship.arsenal.arsenal)
        if collisions:
            # alien explosions
            for alien in collisions:
                self.alien_explosions.add(
                    AlienExplosion(self.settings, alien.rect.center)
                )
            self.game_stats.shots_hit += len(collisions)
            self.impact_sound.play()
            self.impact_sound.fadeout(1000)
            self.game_stats.update(collisions)
            self.HUD.update_hit_percent()
            self.HUD.update_hi_score_level()
            self.HUD.update_scores()

        if self.alien_fleet.check_destroyed_status():
            self._reset_level()
            self.settings.increase_difficulty()
            self.game_stats.update_level()
            self.HUD.update_level()

    def _check_game_status(self):
        """ """
        # added ship explosion sound and explosion animation
        self.ship_explosion.play()
        self.ship_explosion_animation.start(self.ship.rect.center)

    def _finish_ship_hit(self):
        """
        Confirm the player still has ships left after animation ends.
        """
        if self.game_stats.ships_left > 0:
            self.game_stats.ships_left -= 1
            self._reset_level()
            self.ship._center_ship()
            # sleep(0.5) removed
        else:
            self.game_over.play()  # sound when last ship is destroyed
            # added game over music call
            pygame.mixer.music.load(self.settings.game_over_music)
            # adjusted volume
            pygame.mixer.music.set_volume(0.2)
            # infinite loop
            pygame.mixer.music.play(-1)
            # added line for top 5 score
            self.game_stats.record_top5()

            # added HUD updates
            self.HUD.update_scores()
            self.HUD.update_hit_percent()
            self.HUD.update_hi_score_level()

            # commented out
            # pygame.mixer.music.stop()
            self.game_active = False

    def _reset_level(self):
        """Resets the level when necessary."""
        self.ship.arsenal.arsenal.empty()
        self.alien_fleet.fleet.empty()
        self.alien_fleet.create_fleet()
        self.alien_explosions.empty()

    def restart_game(self):
        """Reset the game state to allow for a new game session."""
        self.settings.initialize_dynamic_settings()
        self.game_stats.reset_stats()
        self.HUD.update_scores()
        self.HUD.update_hit_percent()
        self._reset_level()
        self.ship._center_ship()
        self.game_active = True
        pygame.mouse.set_visible(False)
        # next two lines were added to make sure in-game music
        # plays (with lowered volume) when player loses and starts over
        pygame.mixer.music.load(self.settings.bg_music)
        pygame.mixer.music.set_volume(0.2)
        pygame.mixer.music.play(-1)  # the -1 makes it loop

    def _update_screen(self):
        """Update images on the screen and flip to the new screen."""
        self.screen.blit(self.bg, (0, 0))
        if self.ship_explosion_animation.active:
            self.ship_explosion_animation.draw(self.screen)
        else:
            self.ship.draw()
        self.alien_fleet.draw()
        # alien explosion
        self.alien_explosions.draw(self.screen)
        self.HUD.draw()

        if not self.game_active:
            self.play_button.draw()
            # added call for leaderboard
            self.HUD.leaderboard()
            pygame.mouse.set_visible(True)

        pygame.display.flip()

    def _check_events(self):
        """Respond to keypresses and mouse events captured by Pygame."""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                # don't want scores saved unless it's a complete game (all player ships destroyed)
                # self.game_stats.save_scores()
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and self.game_active == True:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._check_button_clicked()

    def _check_button_clicked(self):
        if not self.game_active:
            mouse_pos = pygame.mouse.get_pos()
            if self.play_button.check_clicked(mouse_pos):
                self.play_sound.play()
                self.restart_game()

    def _check_keyup_events(self, event):
        """Respond to key releases."""

        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _check_keydown_events(self, event):
        """Respond to keypresses, handling movements, firing mechanics, and quitting."""

        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_SPACE:
            if self.ship.fire():
                self.game_stats.shots_fired += 1
                # updated from hit percent to current hit percent
                self.HUD._update_current_hit_percent()
                self.laser_sound.play()
                # self.laser_sound.fadeout(250)
                self.laser_sound.fadeout(750)
        elif event.key == pygame.K_ESCAPE:
            pygame.mixer.music.stop()
            # don't want scores saved unless it's a complete game (all player ships destroyed)
            # self.game_stats.save_scores()
            self.game_active = False
        elif event.key == pygame.K_q:
            self.running = False
            # don't want scores saved unless it's a complete game (all player ships destroyed)
            # self.game_stats.save_scores()
            pygame.mixer.music.stop()
            pygame.quit()
            sys.exit()


if __name__ == "__main__":
    ai = AlienInvasion()
    ai.run_game()
