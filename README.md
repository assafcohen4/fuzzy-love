# Fuzzy Love

[Open the dating demo](https://fuzzy-love-cqucuowvuwt3uisf684zqg.streamlit.app/)

Fuzzy Love ranks 12 fictional profiles for Lea. Change her preferences, compare fuzzy logic with a simple average, or adjust which fuzzy rules apply.

## Where to look

| Folder | Job | Start here |
| --- | --- | --- |
| [engines/](engines/) | Score one profile from five fit ratings. | [Fuzzy rules and centroid](engines/fuzzy.py) or [simple average](engines/average.py) |
| [matching/](matching/) | Compare profiles with Lea’s preferences, apply deal-breakers, call both engines, then rank eligible profiles. | [Matching calculation](matching/matches.py), [rank and tie handling](matching/ranking.py), [profile data](matching/profiles.py) |
| [website/](website/) | Read the user’s choices and display the results. | [App screens](website/app.py) and [advanced settings](website/advanced_settings.py) |

To follow one match, start with Noah in `matching/profiles.py`. Follow `match_profiles()` to see where his five fit ratings come from, then `fuzzy_score()` or `simple_score()` to see how they produce one number. Finally, `ranked()` puts his score in order alongside everyone else’s.

[demo.py](demo.py) launches the website on Streamlit.
