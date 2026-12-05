FUZZY LOVE - LOCAL USE

FINAL DEMO: Double-click DEMO.cmd. It runs at http://localhost:8502.
12 fictional profiles with original brick-toy avatars.
1. Set preferences and importance in the sidebar; matches update live.
2. Compare Fuzzy logic and Simple average.
3. Open Why you see them, or save a profile.
4. Revisit preferences -> Simulate three dates -> Keep or soften a dial.
5. Open Adjust fuzzy engine in the sidebar to tick rules and set penalties.
   Rules affect only fuzzy scoring. Age and distance penalties affect both methods.
Reset example restores all seven rules, 2 points per extra year, 0.2 points per
extra km, and Lea's defaults. Demo choices stay in this session.

ORIGINAL SURVEY APP:
1. Double-click START.cmd. Keep the terminal open.
2. Read Lea's preferences and the four profiles. Adjust fit ratings if needed.
3. Calculate rankings to compare the fuzzy engine with a simple average.
4. Use this example in survey -> answer -> Save response -> Next participant.
5. Results shows counts, percentages and averages. Download the summary or CSV.

Everything in this app runs locally. No hosted survey or paid API is used.
Answers are saved in results.csv on this computer. Back up that file.
Keep the same example for all participants and exclude practice answers.

HOW TO READ THE CODE
1. demo_profiles.py defines Lea and Noah. Look for DEFAULT_PREFERENCES and PROFILES.
2. demo_matching.py compares them. WEEKENDS gets 7 for Lea's SPECIAL_OCCASIONS
   preference. Nice-to-have importance brings that drinking fit up to 8.95.
3. fuzzy_engine.py scores the five fits. Start at explain_score(), follow
   apply_rules() for the seven rules, then centroid_score() for the final number.
4. average_engine.py contains the simple average used for comparison.
5. demo.py displays the website. advanced_settings.py contains the rule switches
   and penalty controls.

Try Noah's inputs in a Python prompt in this folder:
  from fuzzy_engine import explain_score
  noah = dict(children=10, drinking=8.95, age=8, distance=10, activity=10)
  result = explain_score(noah)
  print(result["output_levels"])       # poor 0, fair 0, good 0.4, strong 0.6
  print(round(result["score"], 2))     # 7.25

Another computer needs Python 3.12 and this one-time command:
python -m pip install -r requirements.txt
