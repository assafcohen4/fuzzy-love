# Mixed Signals

Run `python -B -m streamlit run demo.py --server.runOnSave true` from this folder.
[Online demo](https://fuzzy-love-cqucuowvuwt3uisf684zqg.streamlit.app/) · Local edits appear only in the local preview.

## Follow one match

1. [demo.py](demo.py) reads the sidebar and opens the three tabs. Start here.
2. [matching/profiles.py](matching/profiles.py) defines Lea’s preferences and the 12 people. Noah is 31 and drinks on weekends.
3. [matching/ratings.py](matching/ratings.py) compares him with Lea. His age fit is 8. His drinking fit goes from 7 to 8.95 because it’s a nice-to-have.
4. [matching/ranking.py](matching/ranking.py) checks deal-breakers, calls both engines and sorts the results.
5. [engines/average.py](engines/average.py) averages the five fits. [engines/fuzzy.py](engines/fuzzy.py) applies seven rules and finds the centroid. Start at `fuzzy_score()`.

Noah’s five fits are **10, 8.95, 8, 10, 10**. He scores **9.39** by averaging and **7.25** with Mamdani.

## Edit the website

In [ui/](ui/), change the controls in [sidebar.py](ui/sidebar.py), the profile display in [cards.py](ui/cards.py) and the preference check-in in [revisit.py](ui/revisit.py).
