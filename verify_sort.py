import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import csv
import os

class SortVerifier:
    SORT_KEYS = {
        0: 'author',
        1: 'title',
        2: 'genre',
        3: 'pages',
        4: 'publication_date',
        5: 'availability'
    }

    def __init__(self, filename: str, sort_key: int = 0):
        self.filename = filename
        self.sort_key = sort_key

    def get_value(self, row):
        val = row[self.sort_key]
        if self.sort_key == 3:
            return int(val) if val else 0
        else:
            return str(val)

    def verify(self, limit: int = 10000):
        with open(self.filename, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            data = []
            for i, row in enumerate(reader):
                if i >= limit:
                    break
                data.append(row)
        if not data:
            return True, 0, None, None
        prev_val = self.get_value(data[0])
        for i, row in enumerate(data[1:], start=2):
            curr_val = self.get_value(row)
            if curr_val < prev_val:
                return False, i, prev_val, curr_val
            prev_val = curr_val
        return True, 0, None, None

    def print_verification_result(self, limit=10000):
        print(f"\n{'=' * 60}")
        print("ПРОВЕРКА ПРАВИЛЬНОСТИ СОРТИРОВКИ")
        print(f"{'=' * 60}")
        print(f"Файл: {self.filename}")
        print(f"Ключ сортировки: {self.SORT_KEYS[self.sort_key]}")
        is_sorted, pos, prev_val, curr_val = self.verify(limit)
        if is_sorted:
            print(f"\nФайл правильно отсортирован по ключу '{self.SORT_KEYS[self.sort_key]}'")
        else:
            print(f"\nОШИБКА: Неправильная сортировка на строке {pos}")
            print(f"   Предыдущее: {prev_val} | Текущее: {curr_val}")
        print(f"{'=' * 60}\n")

    def print_sample(self, num_rows=20):
        print(f"\n{'=' * 80}")
        print(f"ПЕРВЫЕ {num_rows} ЗАПИСЕЙ")
        print(f"{'=' * 80}")
        with open(self.filename, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
            print(f"{header[0]:<25} {header[1]:<35} {header[2]:<12} {header[3]:<8} {header[4]:<15} {header[5]:<12}")
            print(f"{'-' * 80}")
            for i, row in enumerate(reader):
                if i >= num_rows:
                    break
                print(f"{row[0]:<25} {row[1]:<35} {row[2]:<12} {row[3]:<8} {row[4]:<15} {row[5]:<12}")
        print(f"{'=' * 80}\n")

def main():
    args = sys.argv[1:]
    filename = "sorted.txt"
    sort_key = 0
    check_mode = False
    sample_mode = False

    i = 0
    while i < len(args):
        if args[i] == '--check':
            check_mode = True
        elif args[i] == '--sample':
            sample_mode = True
        elif args[i] == '--key' and i+1 < len(args):
            sort_key = int(args[i+1])
            i += 1
        elif not args[i].startswith('-'):
            filename = args[i]
        i += 1

    if not os.path.exists(filename):
        print(f"Файл {filename} не найден!")
        sys.exit(1)

    verifier = SortVerifier(filename, sort_key)

    if check_mode:
        verifier.print_verification_result()
    elif sample_mode:
        verifier.print_sample(20)
    else:
        print("\n1. Проверить сортировку\n2. Показать первые строки")
        choice = input("Выберите (1/2): ").strip()
        if choice == '1':
            verifier.print_verification_result()
        elif choice == '2':
            verifier.print_sample(20)
        else:
            print("Неверный выбор")

if __name__ == "__main__":
    main()