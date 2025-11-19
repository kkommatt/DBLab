import matplotlib.pyplot as plt

MAIN_SIZE = 5000  # Розмір основної області
OVERFLOW_SIZE = 1000  # Розмір області переповнення
TOTAL_SIZE = MAIN_SIZE + OVERFLOW_SIZE
PRIME_DIVISOR = 4999  # дільник для хешування

file_storage = [None] * TOTAL_SIZE

# Курсор, який вказує на перше вільне місце в зоні переповнення
next_overflow_index = MAIN_SIZE


# Хеш-функція (метод ділення)
def hash_func(key: int) -> int:
    return key % PRIME_DIVISOR


# INSERT: Вставка запису
def insert_record(key: int, data: str):
    global next_overflow_index
    home_addr = hash_func(key)
    if file_storage[home_addr] is None:
        file_storage[home_addr] = (key, data)
    else:
        # 3. Колізія! Пишемо в зону переповнення (в кінець файлу)
        if next_overflow_index < TOTAL_SIZE:
            file_storage[next_overflow_index] = (key, data)
            next_overflow_index += 1
        else:
            print(f"Файл переповнений повністю! Немає місця для {key}")


# SELECT: пошук запису
def select_record(key: int):
    home_addr = hash_func(key)

    record = file_storage[home_addr]
    if record and record[0] == key:
        return record[1]

    # Шукаємо від початку зони переповнення до поточного заповнення
    for i in range(MAIN_SIZE, next_overflow_index):
        record = file_storage[i]
        if record and record[0] == key:
            return record[1]

    return None


# DELETE: логічне видалення
def delete_record(key: int):
    home_addr = hash_func(key)

    if file_storage[home_addr] and file_storage[home_addr][0] == key:
        file_storage[home_addr] = None
        return True

    # Етап 2: Пошук у зоні переповнення
    for i in range(MAIN_SIZE, next_overflow_index):
        if file_storage[i] and file_storage[i][0] == key:
            file_storage[i] = None  # Логічне видалення (slot стає пустим)
            return True
    return False


# Аналіз щільності
def analyze_density(window=100, threshold=0.55):
    # Беремо тільки основну область для аналізу "гарячих зон" хешування
    main_part = file_storage[:MAIN_SIZE]
    filled = [1 if rec is not None else 0 for rec in main_part]

    density = []
    for i in range(0, len(filled), window):
        block = filled[i:i + window]
        if not block: continue
        block_density = sum(block) / len(block)
        density.append(block_density)

    zones = []
    start = None
    for i, d in enumerate(density):
        if d > threshold and start is None:
            start = i * window
        elif (d <= threshold or i == len(density) - 1) and start is not None:
            end = (i + 1) * window
            zones.append((start, min(end, MAIN_SIZE)))
            start = None

    print("\nЗони щільного заповнення (Main Area):")
    if zones:
        for z in zones:
            print(f"  від {z[0]} до {z[1]} (щільність ≥ {threshold})")
    else:
        print("  Не виявлено")

    # Візуалізація
    plt.figure(figsize=(10, 4))
    plt.plot(density, marker='o', label="Щільність (0-1)")
    plt.axhline(threshold, color='r', linestyle='--', label=f'Поріг {threshold}')
    plt.title("Щільність заповнення основної області файлу")
    plt.xlabel(f"Номер блоку (по {window} записів)")
    plt.ylabel("Щільність")
    plt.grid(True)
    plt.legend()
    plt.show()


# Основний цикл: обробка команд з файлу
def process_commands(filename="commands.txt"):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line: continue

                parts = line.split('/')
                cmd = parts[0].lower()

                if len(parts) < 2: continue
                key = int(parts[1])

                if cmd == 'insert' and len(parts) > 2:
                    insert_record(key, parts[2])
                elif cmd == 'select':
                    res = select_record(key)
                    if res: print(f"SELECT {key} → {res}")
                elif cmd == 'delete':
                    if delete_record(key):
                        print(f"DELETE {key} → успішно")
    except FileNotFoundError:
        print("Файл commands.txt не знайдено!")


if __name__ == "__main__":
    print("=== МОДЕЛЬ BERKELEY DB: HospitalDB ===")
    process_commands("commands.txt")

    main_cnt = sum(1 for x in file_storage[:MAIN_SIZE] if x is not None)
    overflow_cnt = sum(1 for x in file_storage[MAIN_SIZE:] if x is not None)

    print(f"\n📊 Статистика файлу:")
    print(f"   Основна область (0-{MAIN_SIZE - 1}): {main_cnt} записів")
    print(f"   Область переповнення ({MAIN_SIZE}-{TOTAL_SIZE - 1}): {overflow_cnt} записів")

    analyze_density()
