import pygame
from pygame.sprite import Sprite


class AlienExplosion(Sprite):
    """
    Creating a smaller, faster explosion sprite for destroyed aliens.
    Inherits from Pygame's Sprite class so multiple explosions can be
    updated and drawn together inside a sprite.Group().
    """

    # allows loading animation once instead of multiple times
    _cached_frames = None

    def __init__(self, settings, center_pos):
        """
        Lets the parent Sprite class track the object and self.kill() it later.
        """
        super().__init__()
        self.settings = settings
        # make sure I have the frames
        if AlienExplosion._cached_frames is None:
            AlienExplosion._cached_frames = self._load_frames()

        self.frames = AlienExplosion._cached_frames
        self.frame_index = 0

        # Sprite class looks for this stuff and draws the sprite
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center=center_pos)

        # tracking the time on the explosion
        self.last_update = pygame.time.get_ticks()

    def _load_frames(self):
        """
        Slice the 4x4 explosion sprite sheet into individual resized frames.
        """
        # load the sprite sheet image and attempt to optimize
        sheet = pygame.image.load(self.settings.explosion_file).convert()
        sheet_w, sheet_h = sheet.get_size()

        # divide up the sheet (there's 4 rows of 4)
        frame_w = sheet_w // 4
        frame_h = sheet_h // 4

        frames = []
        for row in range(4):
            for col in range(4):
                # define the box
                rect = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
                frame = sheet.subsurface(rect).copy()

                # transparency for the black part of the sprite sheet
                frame.set_colorkey((0, 0, 0))

                # resizing to make the images smaller for the alien ships - from settings.py
                frame = pygame.transform.scale(
                    frame,
                    (
                        self.settings.alien_explosion_size,
                        self.settings.alien_explosion_size,
                    ),
                )
                frames.append(frame)
        return frames

    def update(self):
        """
        Advance frames and remove the sprite once the animation finishes.
        """
        now = pygame.time.get_ticks()

        # timing control
        if now - self.last_update >= self.settings.alien_explosion_frame_delay:
            self.last_update = now
            self.frame_index += 1

            # once last frame is hit, remove it
            if self.frame_index >= len(self.frames):
                self.kill()
            else:
                # otherwise, do the next frame
                self.image = self.frames[self.frame_index]
