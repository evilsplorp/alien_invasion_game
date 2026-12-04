import pygame.font


class HUD:
    """A class to manage the heads-up display (HUD) for the game."""

    def __init__(self, game):
        """Initialize the HUD with references to the game and its settings."""
        self.game = game
        self.settings = game.settings
        self.screen = game.screen
        self.boundaries = game.screen.get_rect()
        self.game_stats = game.game_stats
        self.font = pygame.font.Font(
            self.settings.font_file, self.settings.HUD_font_size
        )
        # larger font size for the leaderboard header
        self.header_font = pygame.font.Font(self.settings.font_file, 34)

        # larger font size for the current score
        self.score_font = pygame.font.Font(self.settings.font_file, 34)

        self.padding = 10
        self.update_scores()
        self.update_hit_percent()
        self.update_hi_score_level()
        self._setup_life_image()
        self.update_level()

    def _setup_life_image(self):
        """Load and scale the life image for display in the HUD."""
        self.life_image = pygame.image.load(self.settings.ship_file)
        self.life_image = pygame.transform.scale(
            self.life_image, (self.settings.ship_w, self.settings.ship_h)
        )
        self.life_rect = self.life_image.get_rect()

    def update_scores(self):
        """Update the score, max score, and hi score images for the HUD."""
        # hiding max score
        # self._update_max_score()
        self._update_score()
        # adding hit percent
        self._update_current_hit_percent()
        self._update_hi_score()

    def _update_score(self):
        """Render the current score as an image."""
        score_str = f"Score: {self.game_stats.score: ,.0f}"
        self.score_image = self.score_font.render(
            score_str, True, self.settings.text_color, None
        )
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.boundaries.right - self.padding
        # removing reference to max score
        # self.score_rect.top = self.max_score_rect.bottom + self.padding
        self.score_rect.top = self.padding - 5

    def _update_max_score(self):
        """Render the current max score as an image."""
        max_score_str = f"Max Score: {self.game_stats.max_score: ,.0f}"
        self.max_score_image = self.font.render(
            max_score_str, True, self.settings.text_color, None
        )
        self.max_score_rect = self.max_score_image.get_rect()
        self.max_score_rect.right = self.boundaries.right - self.padding
        self.max_score_rect.top = self.padding

    def _update_hi_score(self):
        """Render the current hi score as an image."""
        hi_score_str = f"High Score: {self.game_stats.hi_score: ,.0f}"
        self.hi_score_image = self.font.render(
            hi_score_str, True, self.settings.text_color, None
        )
        self.hi_score_rect = self.hi_score_image.get_rect()
        self.hi_score_rect.midtop = (self.boundaries.centerx, self.padding)

    def update_level(self):
        """Render the current level as an image."""
        level_str = f"Current Level: {self.game_stats.level: ,.0f}"
        self.level_image = self.font.render(
            level_str, True, self.settings.text_color, None
        )
        self.level_rect = self.level_image.get_rect()
        self.level_rect.left = self.padding
        self.level_rect.top = self.life_rect.bottom + self.padding

    def update_hit_percent(self):
        """
        Render the hit percentage positioned below the high score.
        """
        hit_pct = self.game_stats.hi_score_hit_percent
        hit_str = f"Hit: {hit_pct:.1f}%"
        self.hit_image = self.font.render(hit_str, True, self.settings.text_color, None)

        # Aligning it properly
        self.hit_rect = self.hit_image.get_rect()
        self.hit_rect.left = self.hi_score_rect.centerx + 10
        self.hit_rect.top = self.hi_score_rect.bottom + 10

    # added new function for current hit percent
    def _update_current_hit_percent(self):
        """
        Render the current hit percent below the current score.
        """
        current_hit_str = f"Current Hit: {self.game_stats.get_hit_percent():.1f}%"
        self.current_hit_image = self.font.render(
            current_hit_str, True, self.settings.text_color
        )
        self.current_hit_rect = self.current_hit_image.get_rect()
        self.current_hit_rect.right = self.score_rect.right
        self.current_hit_rect.top = self.score_rect.bottom + 10

    def update_hi_score_level(self):
        """
        Render the hi level positioned to the left of the hit percentage.
        """
        hi_level_str = f"Level: {self.game_stats.hi_score_level:,.0f}"
        self.hi_level_image = self.font.render(
            hi_level_str, True, self.settings.text_color, None
        )
        self.hi_level_rect = self.hi_level_image.get_rect()
        self.hi_level_rect.top = self.hit_rect.top
        self.hi_level_rect.right = self.hi_score_rect.centerx - 20

    def _draw_lives(self):
        """Draw the remaining lives as ship images in the HUD."""
        current_x = self.padding
        current_y = self.padding
        for life_number in range(self.game_stats.ships_left):
            self.screen.blit(self.life_image, (current_x, current_y))
            current_x += self.life_rect.width + self.padding

    def draw(self):
        """Draw the HUD elements onto the screen."""
        self.screen.blit(self.hi_score_image, self.hi_score_rect)
        # hiding max score
        # self.screen.blit(self.max_score_image, self.max_score_rect)
        self.screen.blit(self.score_image, self.score_rect)
        # added hit percent
        self.screen.blit(self.current_hit_image, self.current_hit_rect)
        self.screen.blit(self.level_image, self.level_rect)
        self.screen.blit(self.hit_image, self.hit_rect)
        self.screen.blit(self.hi_level_image, self.hi_level_rect)
        self._draw_lives()

    def leaderboard(self):
        """
        Draw a leaderboard box under the 'PLAY' button showing the
        top 5 recorded scores.
        """
        # box size for leaderboard
        box_w = 500
        box_h = 310
        play_rect = self.game.play_button.rect

        # position leaderboard below PLAY button
        box_rect = pygame.Rect(0, 0, box_w, box_h)
        box_rect.centerx = play_rect.centerx
        box_rect.top = play_rect.bottom + 30

        # Semi-transparent background with a white border
        box_surface = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        # purple!
        box_surface.fill((20, 10, 40, 210))
        self.screen.blit(box_surface, box_rect)
        pygame.draw.rect(
            self.screen, self.settings.text_color, box_rect, width=2, border_radius=10
        )

        # adding a title line
        top_line_img = self.header_font.render(
            "Alien Invasion: Purple Edition", True, self.settings.text_color
        )
        top_line_rect = top_line_img.get_rect(
            centerx=box_rect.centerx, top=box_rect.top + 15
        )
        self.screen.blit(top_line_img, top_line_rect)

        # header for leaderboard; updated to have larger font size
        header_img = self.header_font.render(
            "Top 5 Scores",
            True,
            self.settings.text_color,
        )
        header_rect = header_img.get_rect(
            centerx=box_rect.centerx, top=top_line_rect.bottom + 10
        )
        self.screen.blit(header_img, header_rect)

        # Display up to 5 scores
        y_offset = header_rect.bottom + 15
        for idx in range(5):
            if idx < len(self.game_stats.top5):
                entry = self.game_stats.top5[idx]
                row_text = f"{idx + 1}. {entry['score']:,} (Level: {entry['level']} and {entry['hit_percent']}% accuracy)"
            else:
                row_text = f"{idx + 1}. ---"

            row_img = self.font.render(row_text, True, self.settings.text_color)
            row_rect = row_img.get_rect(centerx=box_rect.centerx, top=y_offset)
            self.screen.blit(row_img, row_rect)
            y_offset += 34

        # adding a dev studio name and year
        bottom_line_img = self.font.render(
            "Evil Bastard Productions 2026", True, self.settings.text_color
        )
        bottom_line_rect = bottom_line_img.get_rect(
            centerx=box_rect.centerx, bottom=header_rect.bottom + 250
        )
        self.screen.blit(bottom_line_img, bottom_line_rect)
