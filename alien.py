import pygame
from pygame.sprite import Sprite
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_fleet import AlienFleet


class Alien(Sprite):
    """A class to manage individual bullets fired from the player's ship."""

    # adding a new aspect of the function to allow a new fleet movement: direction
    def __init__(
        self,
        fleet: "AlienFleet",
        x: float,
        y: float,
        image_index: int = 0,
        direction: int = 1,
    ):
        """Initialize the bullet sprite, load it, and make sure it launches from the ship's midtop."""
        super().__init__()
        self.fleet = fleet
        self.screen = fleet.game.screen
        self.boundaries = fleet.game.screen.get_rect()
        self.settings = fleet.game.settings

        # # original image control - removed as unneeded
        # self.image = pygame.image.load(self.settings.alien_file)
        # self.image = pygame.transform.scale(
        #     self.image, (self.settings.alien_w, self.settings.alien_h)
        # )

        # new alien images control
        image_1 = pygame.image.load(self.settings.alien_file)
        image_1 = pygame.transform.scale(
            image_1, (self.settings.alien_w, self.settings.alien_h)
        )

        image_2 = pygame.image.load(self.settings.alien_file_2)
        image_2 = pygame.transform.scale(
            image_2, (self.settings.alien_w, self.settings.alien_h)
        )

        self.images = list((image_1, image_2))
        # removed
        # self.image_index = 0
        # new image index
        self.image_index = image_index % len(self.images)
        self.image = self.images[self.image_index]

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.y = float(self.rect.y)
        self.x = float(self.rect.x)

        # adding direction stuff
        self.direction = direction

    def swap_image(self):
        """Toggles between the two images"""
        self.image_index = (self.image_index + 1) % len(self.images)
        self.image = self.images[self.image_index]

    def update(self):
        """Move the bullet up and update its exact position."""

        temp_speed = self.settings.fleet_speed

        # commenting out for fleet movement change
        # self.x += temp_speed * self.fleet.fleet_direction

        # changing for alternating fleet direction
        self.x += temp_speed * self.direction

        self.rect.x = self.x
        self.rect.y = self.y

    def check_edges(self):
        """
        Locate the edges of the screen.
        """
        # same modification as above. this is commented out in favor of below
        # next_step = self.settings.fleet_speed * self.fleet.fleet_direction

        # changing for alternating fleet direction
        next_step = self.settings.fleet_speed * self.direction

        # commenting this
        # if self.fleet.fleet_direction > 0:
        # in favor of this
        if self.direction > 0:
            return (
                self.rect.right >= self.boundaries.right
                or self.rect.left <= self.boundaries.left
            )
        else:
            return self.rect.left + next_step <= self.boundaries.left

    def draw_alien(self):
        """Generate the alien image onto the screen surface at its updated position."""

        self.screen.blit(self.image, self.rect)
