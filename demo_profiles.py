"""Lea's starting preferences and the twelve fictional people in the dating demo."""

# Options on Lea's preference form. The 0/5/10 choices are five points apart.
NO_CHILDREN, UNDECIDED, WANTS_CHILDREN = 0, 5, 10
CHILDREN = {
    NO_CHILDREN: "Don't want children",
    UNDECIDED: "Not sure yet",
    WANTS_CHILDREN: "Want children someday",
}

RELAXED, MODERATE, VERY_ACTIVE = 0, 5, 10
ACTIVITY = {
    RELAXED: "Mostly relaxed",
    MODERATE: "Active 2-3 times a week",
    VERY_ACTIVE: "Active most days",
}

# Drinking numbers identify choices on the form. Their fit for Lea is calculated later.
NO_ALCOHOL, NEWLY_TEETOTAL, SOBER_CURIOUS = 0, 1, 2
SPECIAL_OCCASIONS, WEEKENDS, MOST_NIGHTS = 3, 4, 5
DRINKING = {
    NO_ALCOHOL: "Not for me",
    NEWLY_TEETOTAL: "Newly teetotal",
    SOBER_CURIOUS: "Sober curious",
    SPECIAL_OCCASIONS: "Special occasions",
    WEEKENDS: "Socially, at the weekend",
    MOST_NIGHTS: "Most nights",
}

IGNORE, NICE_TO_HAVE, IMPORTANT, DEAL_BREAKER = 0, 1, 2, 3
LEVELS = ["Doesn't matter", "Nice to have", "Important", "Deal-breaker"]
LABELS = {
    "children": "Family plans", "drinking": "Drinking", "age": "Age",
    "distance": "Distance", "activity": "Activity", "smoking": "Smoking",
}

DEFAULT_PREFERENCES = {
    "children": WANTS_CHILDREN,
    "drinking": SPECIAL_OCCASIONS,
    "age": (25, 30),
    "distance": 15,
    "activity": MODERATE,
}
DEFAULT_IMPORTANCE = {
    "children": IMPORTANT,
    "drinking": NICE_TO_HAVE,
    "age": IMPORTANT,
    "distance": IMPORTANT,
    "activity": NICE_TO_HAVE,
    "smoking": DEAL_BREAKER,  # Lea prefers a non-smoker.
}

# These are profile facts. For example, Noah lives 8 km away and drinks on weekends.
PROFILES = [
    dict(name="Noah", age=31, distance=8, children=WANTS_CHILDREN, drinking=WEEKENDS,
         activity=MODERATE, smoker=False, avatar=0,
         bio="Architect. Builds excellent plans and questionable pancakes."),
    dict(name="Alex", age=29, distance=6, children=WANTS_CHILDREN, drinking=SPECIAL_OCCASIONS,
         activity=MODERATE, smoker=False, avatar=1,
         bio="Teacher. A good walk should always end with cake."),
    dict(name="Sam", age=28, distance=12, children=WANTS_CHILDREN, drinking=NEWLY_TEETOTAL,
         activity=RELAXED, smoker=False, avatar=2,
         bio="Designer. Collects records and very specific coffee opinions."),
    dict(name="Nora", age=26, distance=4, children=UNDECIDED, drinking=SPECIAL_OCCASIONS,
         activity=MODERATE, smoker=False, avatar=3,
         bio="Illustrator. Will draw your dog before learning your surname."),
    dict(name="Milo", age=30, distance=22, children=WANTS_CHILDREN, drinking=SOBER_CURIOUS,
         activity=VERY_ACTIVE, smoker=False, avatar=4,
         bio="Engineer. Weekend hikes, weekday pasta experiments."),
    dict(name="Theo", age=29, distance=7, children=WANTS_CHILDREN, drinking=SPECIAL_OCCASIONS,
         activity=MODERATE, smoker=True, avatar=5,
         bio="Chef. Dinner is sorted. Washing up is negotiable."),
    dict(name="Luca", age=31, distance=8, children=WANTS_CHILDREN, drinking=MOST_NIGHTS,
         activity=MODERATE, smoker=False, avatar=6,
         bio="Musician. Knows a tiny venue for every occasion."),
    dict(name="Kai", age=24, distance=10, children=NO_CHILDREN, drinking=WEEKENDS,
         activity=VERY_ACTIVE, smoker=False, avatar=7,
         bio="Photographer. Usually outside, occasionally upside down."),
    dict(name="Arun", age=28, distance=11, children=WANTS_CHILDREN, drinking=WEEKENDS,
         activity=MODERATE, smoker=True, avatar=8,
         bio="Researcher. Enjoys museums, board games and terrible puns."),
    dict(name="Jules", age=32, distance=35, children=UNDECIDED, drinking=MOST_NIGHTS,
         activity=RELAXED, smoker=True, avatar=9,
         bio="Writer. Can recommend a book for absolutely anything."),
    dict(name="Robin", age=35, distance=48, children=NO_CHILDREN, drinking=NO_ALCOHOL,
         activity=VERY_ACTIVE, smoker=False, avatar=10,
         bio="Gardener. Has more houseplants than matching socks."),
    dict(name="Eli", age=27, distance=65, children=WANTS_CHILDREN, drinking=SPECIAL_OCCASIONS,
         activity=MODERATE, smoker=False, avatar=11,
         bio="Nurse. Loves the sea and always packs too many snacks."),
]
