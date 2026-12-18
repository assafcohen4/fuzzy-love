# Mixed Signals

Run `python -B -m streamlit run demo.py --server.runOnSave true` from this folder.

[demo.py](demo.py) shows Lea’s preferences and one ranked list. Edit fit scores or switch engines to compare results.

## Follow Noah

1. [profiles.py](matching/profiles.py) — Noah is 31, lives 8 km away and drinks on weekends.
2. [ratings.py](matching/ratings.py) — His default fits for family plans, drinking, age, distance and activity are **10, 7, 8, 10, 10**.
3. [average.py](engines/average.py) gives **9.00**. [fuzzy.py](engines/fuzzy.py) gives **6.92**. Start at `fuzzy_score()`.
4. [sugeno.py](engines/sugeno.py) is Engine 2. Noah’s weakest top-three fit is **7** and his weighted average is **8.8**. The nine rules give **7.72**.
5. [ranking.py](matching/ranking.py) skips smokers and sorts by the selected score.

[View the profile layout](ui/cards.py) · [Open the online demo](https://fuzzy-love-cqucuowvuwt3uisf684zqg.streamlit.app/)
