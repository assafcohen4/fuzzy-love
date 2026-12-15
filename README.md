# Mixed Signals

Run `python -B -m streamlit run demo.py --server.runOnSave true` from this folder.

[demo.py](demo.py) shows Lea’s fixed preferences and one ranked list. Switch the engine to compare the results.

## Follow Noah

1. [profiles.py](matching/profiles.py) — Noah is 31, lives 8 km away and drinks on weekends.
2. [ratings.py](matching/ratings.py) — His fits for family plans, drinking, age, distance and activity are **10, 8.95, 8, 10, 10**.
3. [average.py](engines/average.py) gives **9.39**. [fuzzy.py](engines/fuzzy.py) gives **7.25**. Start at `fuzzy_score()`.
4. [ranking.py](matching/ranking.py) skips smokers and sorts by the selected score. Noah is second by average and third by Mamdani.

[View the profile layout](ui/cards.py) · [Open the online demo](https://fuzzy-love-cqucuowvuwt3uisf684zqg.streamlit.app/)
