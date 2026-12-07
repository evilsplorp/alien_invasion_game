import pygame


class ShipExplosion:
    """
    Creating an explosion for the player ship using a sprite sheet.
    """

    def __init__(self, settings):
        self.settings = settings
        self.frames = self._load_frames()
        self.frame_index = 0
        self.last_update = 0
        self.active = False
        self.rect = self.frames[0].get_rect()

    def _load_frames(self):
        sheet = pygame.image.load(self.settings.explosion_file).convert()
        sheet_w, sheet_h = sheet.get_size()
        frame_w = sheet_w // 4
        frame_h = sheet_h // 4

        frames = list()
        for row in range(4):
            for col in range(4):
                rect = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
                frame = sheet.subsurface(rect).copy()
                frame.set_colorkey((0, 0, 0))
                frame = pygame.transform.scale(
                    frame,
                    (self.settings.explosion_size, self.settings.explosion_size),
                )
                frames.append(frame)
        return frames

    def start(self, center_pos):
        """
        Trigger the explosion where the ship was located.
        """
        self.rect.center = center_pos
        self.frame_index = 0
        self.last_update = pygame.time.get_ticks()
        self.active = True

    def update(self):
        """
        Display all the images in the explosion and turns it off when it finishes.
        """
        if not self.active:
            return
        now = pygame.time.get_ticks()
        if (
            now - self.last_update >= self.settings.explosion_frame_delay
        ):  # timing check
            self.last_update = now
            self.frame_index += 1
            if self.frame_index >= len(self.frames):
                self.active = False

    def draw(self, screen):
        """
        Draw the explosion frame if active.
        """
        if self.active:
            screen.blit(self.frames[self.frame_index], self.rect)
