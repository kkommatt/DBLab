import matplotlib.pyplot as plt

# Налаштування хеш-файлу
SPACE_SIZE = 100000  # простір ключів
FILE_SIZE = 5000  # кількість слотів у "файлі зберігання"
REAL_RECORDS = 1000  # реальні записи (очікувано)
PRIME_DIVISOR = 4999  # дільник для хешування
OVERFLOW_LIMIT = 500  # обсяг області переповнення

# Основна таблиця та зона переповнення
main_area = [None] * FILE_SIZE
overflow_area = []


# Хеш-функція (метод ділення)
def hash_func(key: int) -> int:
    return key % PRIME_DIVISOR


# INSERT: додає запис у хеш-таблицю
def insert_record(key: int, data: str):
    index = hash_func(key)
    if main_area[index] is None:
        main_area[index] = (key, data)
    else:
        # Колізія -> область переповнення
        overflow_area.append((key, data))


# SELECT: пошук запису
def select_record(key: int):
    index = hash_func(key)
    if main_area[index] and main_area[index][0] == key:
        return main_area[index][1]
    # шукати в зоні переповнення
    for k, v in overflow_area:
        if k == key:
            return v
    return None


# DELETE: логічне видалення запису
def delete_record(key: int):
    index = hash_func(key)
    if main_area[index] and main_area[index][0] == key:
        main_area[index] = None
        return True
    for i, (k, _) in enumerate(overflow_area):
        if k == key:
            del overflow_area[i]
            return True
    return False


# Аналіз зон щільного заповнення
def analyze_density(window=100, threshold=0.55):
    filled = [1 if rec is not None else 0 for rec in main_area]

    # Розрахунок щільності по блоках
    density = []
    for i in range(0, len(filled), window):
        block = filled[i:i + window]
        block_density = sum(block) / len(block)  # враховує короткі останні блоки
        density.append(block_density)

    # Пошук зон щільності
    zones = []
    start = None
    for i, d in enumerate(density):
        if d > threshold and start is None:
            start = i * window
        elif (d <= threshold or i == len(density) - 1) and start is not None:
            end = (i + 1) * window if d > threshold else i * window
            zones.append((start, min(end, len(filled))))
            start = None

    # Вивід зон
    if zones:
        print("\n🔍 Зони щільного заповнення:")
        for z in zones:
            print(f"  від {z[0]} до {z[1]} (щільність ≥ {threshold})")
    else:
        print("\n🔍 Зони щільного заповнення не знайдено")

    # Візуалізація
    plt.figure(figsize=(10, 4))
    plt.plot(density, marker='o', label="Щільність (0-1)")
    plt.axhline(threshold, color='r', linestyle='--', label=f'Поріг {threshold}')
    plt.title("Щільність заповнення блоків у хеш-файлі")
    plt.xlabel(f"Номер блоку (по {window} записів)")
    plt.ylabel("Щільність")
    plt.grid(True)
    plt.legend()
    plt.show()


# Основний цикл: обробка команд з файлу
def process_commands(filename="commands.txt"):
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split('/')
            cmd = parts[0].lower()
            key = int(parts[1])

            if cmd == 'insert' and len(parts) > 2:
                data = parts[2]
                insert_record(key, data)
            elif cmd == 'select':
                result = select_record(key)
                if result:
                    print(f"SELECT {key} → {result}")
            elif cmd == 'delete':
                success = delete_record(key)
                if success:
                    print(f"DELETE {key} → успішно")
            else:
                print(f"⚠️ Невідома команда: {line}")


if __name__ == "__main__":
    print("=== МОДЕЛЬ BERKELEY DB: HospitalDB ===")
    process_commands("commands.txt")

    print(f"\n📊 Основний файл заповнений на {sum(r is not None for r in main_area)} записів")
    print(f"📦 Область переповнення: {len([r for r in overflow_area if r is not None])} записів")

    analyze_density()
