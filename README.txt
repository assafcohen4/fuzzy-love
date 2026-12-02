FUZZY LOVE - LOCAL USE

FINAL DEMO: Double-click DEMO.cmd. It runs at http://localhost:8502.
12 fictional profiles with original brick-toy avatars.
1. Set preferences and importance in the sidebar; matches update live.
2. Compare Fuzzy logic and Simple average.
3. Open Why you see them, or save a profile.
4. Revisit preferences -> Simulate three dates -> Keep or soften a dial.
Reset example restores Lea's defaults. Demo choices stay in this session.

ORIGINAL SURVEY APP:
1. Double-click START.cmd. Keep the terminal open.
2. Read Lea's preferences and the four profiles. Adjust fit ratings if needed.
3. Calculate rankings to compare the fuzzy engine with a simple average.
4. Use this example in survey -> answer -> Save response -> Next participant.
5. Results shows counts, percentages and averages. Download the summary or CSV.

Everything in this app runs locally. No hosted survey or paid API is used.
Answers are saved in results.csv on this computer. Back up that file.
Keep the same example for all participants and exclude practice answers.

Python: demo.py = interface; demo_matching.py = demo profiles and preference mapping;
avatars.py = toy drawings; fuzzy_engine.py = unchanged original rankers.
main.py, profiles.py, survey_results.py = original four-profile survey app.
Research findings and proposed changes: RESEARCH.txt.

Another computer needs Python 3.12 and this one-time command:
python -m pip install -r requirements.txt
