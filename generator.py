import random
from datetime import date, timedelta

def orders(n=10000, seed=42):
    rng = random.Random(seed)
    for i in range(n):
        yield (i, rng.randrange(1,1001), (date(2026,1,1)+timedelta(days=rng.randrange(330))).isoformat(), rng.choice(['India','UK','US']), rng.randrange(100,100000), 'PAID' if i%7 else 'PENDING')
