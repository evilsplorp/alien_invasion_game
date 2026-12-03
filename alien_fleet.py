import pygame
from alien import Alien
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class AlienFleet:
    """
    A class to manage the alien fleet made up of individual alien sprites.
    """

    def __init__(self, game: "AlienInvasion"):
        """
        Initialize the alien fleet sprite.
        """
        self.game = game
        self.settings = game.settings
        self.fleet = pygame.sprite.Group()
        self.fleet_direction = self.settings.fleet_direction
        self.fleet_drop_speed = self.settings.fleet_drop_speed
        self.last_move_time = pygame.time.get_ticks()

        self.create_fleet()

    def create_fleet(self):
        """
        Create the alien fleet and space it appropriately.
        """
        alien_w = self.settings.alien_w
        alien_h = self.settings.alien_h
        screen_w = self.settings.screen_w
        screen_h = self.settings.screen_h

        fleet_w, fleet_h = self.calulate_fleet_size(
            alien_w, screen_w, alien_h, screen_h
        )
        x_offset, y_offset = self.calculate_offsets(
            alien_w, alien_h, screen_w, fleet_w, fleet_h
        )

        self._create_rectangle_fleet(
            alien_w, alien_h, fleet_w, fleet_h, x_offset, y_offset
        )

    def _create_rectangle_fleet(
        self, alien_w, alien_h, fleet_w, fleet_h, x_offset, y_offset
    ):
        """
        Helper for sizing the alien fleet.
        """
        for row in range(fleet_h):
            for col in range(fleet_w):
                current_x = alien_w * col + x_offset
                current_y = alien_h * row + y_offset
                if col % 2 == 0 or row % 2 == 0:
                    continue
                image_index = ((row // 2) + (col // 2)) % 2

                # adding direction function
                direction = -1 if (row // 2) % 2 == 0 else 1

                # added direction option
                self._create_alien(current_x, current_y, image_index, direction)

    def calculate_offsets(self, alien_w, alien_h, screen_w, fleet_w, fleet_h):
        """
        Helper for placing the alien fleet in the correct location.
        """
        half_screen = self.settings.screen_h // 2
        fleet_horizontal_space = fleet_w * alien_w
        fleet_vertical_space = fleet_h * alien_h
        x_offset = int((screen_w - fleet_horizontal_space) // 2)
        y_offset = int((half_screen - fleet_vertical_space) // 2) + 25
        return x_offset, y_offset

    def calulate_fleet_size(self, alien_w, screen_w, alien_h, screen_h):
        """
        Determine the size of the alien fleet.
        """
        fleet_w = screen_w // alien_w
        fleet_h = (screen_h / 2) // alien_h

        if fleet_w % 2 == 0:
            fleet_w -= 1
        else:
            fleet_w -= 2

        if fleet_h % 2 == 0:
            fleet_h -= 1
        else:
            fleet_h -= 2

        return int(fleet_w), int(fleet_h)

    # added direction
    def _create_alien(
        self, current_x: int, current_y: int, image_index: int = 0, direction: int = 1
    ):
        """
        Creating the individual aliens in the fleet.
        """
        new_alien = Alien(self, current_x, current_y, image_index, direction)
        self.fleet.add(new_alien)

    def _check_fleet_edges(self):
        """
        Determine the boundary for the alien fleet.
        """
        alien: Alien
        for alien in self.fleet:
            if alien.check_edges():
                self._drop_alien_fleet()
                for a in self.fleet:
                    a.direction *= -1
                return True
        return False

    def _drop_alien_fleet(self):
        """
        Controls the vertical movement of the alien fleet.
        """
        for alien in self.fleet:
            alien.y += self.fleet_drop_speed
            # adjusting drop
            alien.rect.y = alien.y

    def update_fleet(self):
        """
        Monitor the edges of the screen for the alien fleet.
        """
        # self._check_fleet_edges()
        current_time = pygame.time.get_ticks()
        if current_time - self.last_move_time >= self.settings.fleet_step_delay:
            self.last_move_time = current_time
            if not self._check_fleet_edges():
                self.fleet.update()

    def draw(self):
        """
        Draw the individual aliens in the fleet.
        """
        alien: "Alien"
        for alien in self.fleet:
            alien.draw_alien()

    def check_collisions(self, other_group):
        """
        Check for collisions between sprites.
        """
        collisions = pygame.sprite.groupcollide(self.fleet, other_group, True, True)

        if collisions:
            for alien in self.fleet:
                alien.swap_image()
            return collisions

    def check_fleet_bottom(self):
        """
        Check for location of the alien fleet with respect to the bottom of the screen.
        """
        alien: Alien
        for alien in self.fleet:
            # if alien.rect.bottom >= self.settings.screen_h:
            if (
                alien.rect.bottom >= self.game.ship.rect.top
            ):  # explosion happened at wrong time
                return True
        return False

    def check_destroyed_status(self):
        """
        Check to confirm the fleet is not completely destroyed.
        """
        return not self.fleet
