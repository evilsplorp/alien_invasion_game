import pygame
from pygame.sprite import Sprite


class AlienExplosion(Sprite):
    """
    Creating a smaller, faster explosion sprite for destroyed aliens.
    Inherits from Pygame's Sprite class so multiple explosions can be
    updated and drawn together inside a sprite.Group().
    """

    _cached_frames = None

    def __init__(self, settings, center_pos):
        """
        Lets the parent Sprite class track the object and self.kill() it later.
        """
        super().__init__()
        self.settings = settings
        if AlienExplosion._cached_frames is None:
            AlienExplosion._cached_frames = self._load_frames()

        self.frames = AlienExplosion._cached_frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center=center_pos)
        self.last_update = pygame.time.get_ticks()

    def _load_frames(self):
        """
        Slice the 4x4 explosion sprite sheet into individual resized frames.
        """
        sheet = pygame.image.load(self.settings.explosion_file).convert()
        sheet_w, sheet_h = sheet.get_size()
        frame_w = sheet_w // 4
        frame_h = sheet_h // 4
        frames = []
        for row in range(4):
            for col in range(4):
                rect = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
                frame = sheet.subsurface(rect).copy()
                frame.set_colorkey((0, 0, 0))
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
        if now - self.last_update >= self.settings.alien_explosion_frame_delay:
            self.last_update = now
            self.frame_index += 1
            if self.frame_index >= len(self.frames):
                self.kill()
            else:
                self.image = self.frames[self.frame_index]
