"""Example configuration file, written by ``create_example``."""

CONFIG_EXAMPLE = """# Example configuration for pac-man.py
#
# Lines starting with '#' are comments and are ignored.
# Missing or invalid values are replaced by safe defaults.
# Unknown keys are ignored.
{
# File where the top 10 highscores are stored (file name only)
    "highscore_filename": "highscore.json",

# Total number of levels in the game (at least 10)
    "levels": 10,

# Lives the player starts with
    "lives": 3,

# Score for each item (non-negative integers)
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,

# Settings used by every level that has no entry in "level_conf"
    "level_conf_defaults": {
        "width": 20,
        "height": 20,
        "pacgums": 42,
        "max_time": 90,
        "seed": 42
    },

# Settings for specific levels, keyed by level number
# Level 1 seed is always going to maintain as 42
    "level_conf": {
        "1": {
            "width": 15,
            "height": 15,
            "pacgums": 42,
            "max_time": 90,
            "seed": 42
        },
        "5": {
            "width": 25,
            "height": 20,
            "pacgums": 60,
            "max_time": 120,
            "seed": 1337
        },
        "10": {
            "width": 30,
            "height": 25,
            "pacgums": 80,
            "max_time": 150,
            "seed": 2024
        }
    }
}
"""
