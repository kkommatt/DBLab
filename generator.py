import random, datetime, os, json

OUT = "/mnt/data/commands.txt"
random.seed(12345)

# Параметри
NUM_INSERTS = 1000
NUM_SELECTS = 300
NUM_DELETES = 200

KEY_SPACE = 100_000  # ключі 0..99999

# Гарячі зони (ranges): дають більше шансів потрапити туди
hotspots = [
    (1000, 1999),  # hotspot 1
    (50000, 50200),  # hotspot 2
    (90000, 90200),  # hotspot 3
]
hotspot_prob = 0.5  # частка вставок, що потрапить у hotpots

# Прості генератори даних
surnames = [
    "Петренко",
    "Іваненко",
    "Коваленко",
    "Сидоренко",
    "Шевченко",
    "Ткаченко",
    "Бондаренко",
    "Мельник",
    "Олійник",
    "Кравець",
]
names = [
    "Іван",
    "Петро",
    "Олена",
    "Марія",
    "Олексій",
    "Назар",
    "Софія",
    "Анастасія",
    "Дмитро",
    "Віктор",
]
patr = [
    "Іванович",
    "Петрович",
    "Сергійович",
    "Олексійович",
    "Миколайович",
    "Олексіївна",
    "Петрівна",
    "Василівна",
    "Іванівна",
    "Павлівна",
]
streets = [
    "Вул. Шевченка",
    "Вул. Садова",
    "Вул. Лесі Українки",
    "Пр. Миру",
    "Вул. Центральна",
    "Вул. Сонячна",
    "Вул. Грушевського",
]


def rand_name():
    return f"{random.choice(surnames)} {random.choice(names)} {random.choice(patr)}"


def rand_dob():
    start = datetime.date(1940, 1, 1).toordinal()
    end = datetime.date(2010, 12, 31).toordinal()
    d = datetime.date.fromordinal(random.randint(start, end))
    return d.isoformat()


def rand_address():
    return f"{random.choice(streets)}, {random.randint(1, 200)}"


def rand_insurance():
    # 60% chance no insurance, else provider code
    if random.random() < 0.6:
        return ""
    else:
        return f"INS-{random.randint(100, 999)}"


# helper to sample key from hotspots or uniform
def sample_key():
    if random.random() < hotspot_prob:
        rng = random.choice(hotspots)
        return random.randint(rng[0], rng[1])
    else:
        return random.randint(0, KEY_SPACE - 1)


# Build inserts ensuring some unique keys (but allow duplicates to test collisions)
insert_keys = []
commands = []

for i in range(NUM_INSERTS):
    # try to create some duplicates sometimes
    k = sample_key()
    # occasionally produce duplicate of earlier to model real world duplicates (5% chance)
    if random.random() < 0.05 and insert_keys:
        k = random.choice(insert_keys)
    insert_keys.append(k)
    full_name = rand_name()
    dob = rand_dob()
    addr = rand_address()
    ins = rand_insurance()
    # Use '|' as internal separator for fields of the value
    data = f"{full_name}|{dob}|{addr}|{ins}"
    commands.append(f"insert/{k}/{data}")

# Generate selects - mostly querying inserted keys, with some random misses
for i in range(NUM_SELECTS):
    if random.random() < 0.85 and insert_keys:
        k = random.choice(insert_keys)
    else:
        k = random.randint(KEY_SPACE, KEY_SPACE * 2) % KEY_SPACE  # possibly absent
    commands.append(f"select/{k}")

# Generate deletes - mostly deleting some of the inserted keys, some random
deleted = set()
for i in range(NUM_DELETES):
    if random.random() < 0.9 and insert_keys:
        # pick a key not yet deleted if possible
        tries = 0
        while tries < 10:
            k = random.choice(insert_keys)
            if k not in deleted:
                break
            tries += 1
    else:
        k = random.randint(0, KEY_SPACE - 1)
    deleted.add(k)
    commands.append(f"delete/{k}")

# Shuffle commands a bit but keep majority inserts earlier to simulate initial load
# We'll keep first 700 inserts, then interleave rest with selects/deletes to simulate activity.
initial_inserts = commands[:700] if len(commands) >= 700 else commands
rest = commands[700:]
random.shuffle(rest)
final_commands = initial_inserts + rest

# Write to file
with open(OUT, "w", encoding="utf-8") as f:
    for line in final_commands:
        f.write(line + "\n")

len_inserts = NUM_INSERTS
len_selects = NUM_SELECTS
len_deletes = NUM_DELETES
total = len(final_commands)

print(
    f"Wrote {total} commands to {OUT} ({len_inserts} inserts, {len_selects} selects, {len_deletes} deletes)."
)
print("Sample (first 20 lines):")
with open(OUT, "r", encoding="utf-8") as f:
    for _ in range(20):
        print(f.readline().rstrip())
