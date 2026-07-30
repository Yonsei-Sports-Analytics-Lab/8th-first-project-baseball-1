from pybaseball import statcast_batter_pitch_arsenal
# Note: statcast_batter_pitch_arsenal is usually for pitchers, but named statcast_pitcher_arsenal?
# Let's import pybaseball and check
import pybaseball
print(pybaseball.statcast_batter_expected_stats(2023, 50).columns)
