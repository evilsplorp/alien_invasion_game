import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class GameStats:
    """
    Class to handles game status, including number of ships left.
    """

    def __init__(self, game: "AlienInvasion"):
        self.game = game
        self.settings = game.settings
        self.max_score = 0

        # added defaults
        self.hi_score = 0
        self.hi_score_level = 0
        self.hi_score_hit_percent = 0.0
        self.top5 = []

        self.init_saved_scores()
        self.reset_stats()

    def init_saved_scores(self):
        """Initialize the high score from a saved file."""
        self.path = self.settings.scores_file
        if self.path.exists() and self.path.stat().__sizeof__() > 20:
            contents = self.path.read_text()
            if not contents:
                print("file empty")
                # removing as test
                # self.hi_score = 0
                # self.hi_score_hit_percent = 0.0
                # self.hi_score_level = 1
                # updating to store top 5 scores
                self.top5 = []
            else:
                scores = json.loads(contents)
                # removed as test
                # self.hi_score = scores.get("hi_score", 0)
                # self.hi_score_hit_percent = scores.get("hi_score_hit_percent", 0.0)
                # self.hi_score_level = scores.get("hi_score_level", 1)
                # updating for top 5 scores
                self.top5 = scores.get("top5", [])
            # making sure scores are synced
            self._sync_scores()
        else:
            # removed as test
            # self.hi_score = 0
            # self.hi_score_hit_percent = 0.0
            # self.hi_score_level = 1
            # updating for top 5 scores
            self.top5 = []
            self.save_scores()

    def _sync_scores(self):
        """
        Make sure the overall high score and leader #1 are matched.
        """
        if self.top5:
            best = self.top5[0]
            self.hi_score = best["score"]
            self.hi_score_level = best["level"]
            self.hi_score_hit_percent = best["hit_percent"]
        else:
            self.hi_score = 0
            self.hi_score_level = 1
            self.hi_score_hit_percent = 0.0

    # adding new function for top 5 score handling
    def record_top5(self):
        """
        Add the game scores to top5, sort it descending, and keep only the top 5.
        """
        if self.score > 0:
            self.top5.append(
                {
                    "score": self.score,
                    "level": self.level,
                    "hit_percent": round(self.get_hit_percent(), 1),
                }
            )
            self.top5.sort(key=lambda entry: entry["score"], reverse=True)
            self.top5 = self.top5[:5]
            self._sync_scores()
            self.save_scores()

    def save_scores(self):
        """Save the current high score to a file."""
        scores = {
            "hi_score": self.hi_score,
            "hi_score_hit_percent": round(self.hi_score_hit_percent, 1),
            "hi_score_level": self.hi_score_level,
            "top5": self.top5,
        }
        contents = json.dumps(scores, indent=4)
        try:
            self.path.write_text(contents)
        except FileNotFoundError as e:
            print(f"File Not Found: {e}")

    def reset_stats(self):
        """Reset the game statistics to their initial values."""
        self.ships_left = self.settings.starting_ship_count
        self.score = 0
        self.level = 1
        self.shots_fired = 0
        self.shots_hit = 0

    def get_hit_percent(self):
        """
        Calculate accuracy percentage for player shots.
        """
        if self.shots_fired == 0:
            return 0.0
        return (self.shots_hit / self.shots_fired) * 100

    def update(self, collisions):
        """
        Update the game stats based on collisions and other events.
        """
        self._update_score(collisions)
        self._update_max_score()
        self._update_hi_score()

    def _update_max_score(self):
        """Update the maximum score if the current score exceeds it."""
        if self.score > self.max_score:
            self.max_score = self.score

    def _update_hi_score(self):
        """Update the high score if the current score exceeds it."""
        if self.score > self.hi_score:
            self.hi_score = self.score
            self.hi_score_hit_percent = self.get_hit_percent()
            self.hi_score_level = self.level

    def _update_score(self, collisions):
        """Update the score based on the number of aliens hit."""
        for alien in collisions.values():
            self.score += self.settings.alien_points

    def update_level(self):
        self.level += 1
