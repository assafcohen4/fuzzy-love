"""Me and the fifteen fictional people I could meet. These are profile facts."""

# In this demo I am Lea, 27. The age range below is what I want in a partner.
ME = {
    "name": "Lea",
    "age": 27,
    "children": "Wants children",
    "drinking": "Special occasions",
    "age_range": (25, 30),
    "max_km": 15,
    "activity": "2–3 times a week",
}

# Each dict describes one person. Noah is 31 and lives 8 km away.
PEOPLE = [
    dict(name="Noah", age=31, km=8, smoker=False,
         children="Wants children", drinking="Weekends", activity="2–3 times a week"),
    dict(name="Alex", age=29, km=6, smoker=False,
         children="Wants children", drinking="Special occasions", activity="2–3 times a week"),
    dict(name="Luca", age=28, km=12, smoker=False,
         children="Wants children", drinking="Recently stopped", activity="Mostly relaxed"),
    dict(name="Nora", age=26, km=4, smoker=False,
         children="Unsure about children", drinking="Special occasions", activity="2–3 times a week"),
    dict(name="Eitan", age=30, km=22, smoker=False,
         children="Wants children", drinking="Trying to drink less", activity="Most days"),
    dict(name="Theo", age=29, km=7, smoker=True,
         children="Wants children", drinking="Special occasions", activity="2–3 times a week"),
    dict(name="Omar", age=31, km=8, smoker=False,
         children="Wants children", drinking="Most nights", activity="2–3 times a week"),
    dict(name="Max", age=32, km=9, smoker=False,
         children="Unsure about children", drinking="Special occasions", activity="Mostly relaxed"),
    dict(name="Ben", age=25, km=17, smoker=False,
         children="Unsure about children", drinking="Trying to drink less", activity="2–3 times a week"),
    dict(name="Finn", age=28, km=43, smoker=False,
         children="Unsure about children", drinking="Special occasions", activity="2–3 times a week"),
    dict(name="Kai", age=24, km=10, smoker=False,
         children="Doesn't want children", drinking="Weekends", activity="Most days"),
    dict(name="Arun", age=28, km=11, smoker=True,
         children="Wants children", drinking="Weekends", activity="2–3 times a week"),
    dict(name="Jules", age=32, km=35, smoker=True,
         children="Unsure about children", drinking="Most nights", activity="Mostly relaxed"),
    dict(name="Robin", age=35, km=48, smoker=False,
         children="Doesn't want children", drinking="Not at all", activity="Most days"),
    dict(name="Eli", age=27, km=65, smoker=False,
         children="Wants children", drinking="Special occasions", activity="2–3 times a week"),
]
