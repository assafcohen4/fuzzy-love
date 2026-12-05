# Fuzzy Love

[Open the dating demo](https://fuzzy-love-cqucuowvuwt3uisf684zqg.streamlit.app/)

Fuzzy Love ranks 12 fictional profiles for Lea. Change her preferences, compare fuzzy logic with a simple average, or adjust which fuzzy rules apply.

## Follow the calculation

1. [Profiles and preferences](demo_profiles.py) defines Lea's defaults and each person's age, distance, family plans, drinking habits and activity level.
2. [Matching logic](demo_matching.py) checks deal-breakers and converts profile facts into five fit ratings. Both engines receive those same ratings.
3. The [fuzzy engine](fuzzy_engine.py) evaluates the enabled IF–THEN rules and finds the centroid of their combined output. The [average engine](average_engine.py) adds the five ratings and divides by five.
4. [Ranking](ranking.py) orders profiles by the selected score and gives tied profiles the same rank.

[Website](demo.py) is the Streamlit entry point. [Advanced settings](advanced_settings.py) contains the rule switches and penalty controls. [Avatars](avatars.py) draws the profile illustrations.
