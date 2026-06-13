import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import csv
import os
import tempfile
import shutil
import heapq
import time

class ExternalSortPython:
    SORT_KEYS = {
        0: ('author', 'str'),
        1: ('title', 'str'),
        2: ('genre', 'str'),
        3: ('pages', 'int'),
        4: ('publication_date', 'str'),
        5: ('availability', 'str')
    }

    def __init__(self, input_file: str, output_file: str = "sorted.txt", sort_key: int = 0, reverse: bool = False):
        self.input_file = input_file
        self.output_file = output_file
        self.sort_key = sort_key
        self.reverse = reverse
        self.temp_dir = None
        self.temp_files = []
        self.stats = {'file_size': 0, 'memory_limit': 0, 'num_chunks': 0,
                      'split_time': 0, 'merge_time': 0, 'total_time': 0, 'records_count': 0}
        self.stats['file_size'] = os.path.getsize(input_file)
        self.stats['memory_limit'] = self.stats['file_size'] // 10
        print(f"\n{'=' * 60}")
        print(f"ВНЕШНЯЯ СОРТИРОВКА (PYTHON) – КАТАЛОГ ЛИТЕРАТУРЫ")
        print(f"{'=' * 60}")
        print(f"Входной файл: {input_file}")
        print(f"Выходной файл: {output_file}")
        print(f"Ключ сортировки: {self.SORT_KEYS[sort_key][0]}")
        print(f"Порядок: {'убывание' if reverse else 'возрастание'}")
        print(f"Размер файла: {self.stats['file_size'] / (1024 * 1024):.1f} МБ")
        print(f"Лимит памяти (10%): {self.stats['memory_limit'] / (1024 * 1024):.1f} МБ")
        print(f"{'=' * 60}\n")

    def __del__(self):
        self.cleanup()

    def cleanup(self):
        if self.temp_files:
            for f in self.temp_files:
                if os.path.exists(f):
                    try: os.remove(f)
                    except: pass
        if self.temp_dir and os.path.exists(self.temp_dir):
            try: shutil.rmtree(self.temp_dir)
            except: pass

    def get_key_func(self):
        key_name, key_type = self.SORT_KEYS[self.sort_key]
        def key_func(row):
            value = row[self.sort_key]
            if key_type == 'int':
                return int(value) if value else 0
            return value if value else ''
        return key_func

    def read_chunks(self):
        chunk = []
        chunk_memory = 0
        with open(self.input_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
            for row in reader:
                row_size = sum(len(str(cell)) for cell in row)
                chunk_memory += row_size
                chunk.append(row)
                if chunk_memory >= self.stats['memory_limit']:
                    yield header, chunk
                    chunk = []
                    chunk_memory = 0
            if chunk:
                yield header, chunk

    def sort_and_write_chunk(self, header, chunk, chunk_idx):
        key_func = self.get_key_func()
        chunk.sort(key=key_func, reverse=self.reverse)
        temp_file = os.path.join(self.temp_dir, f"chunk_{chunk_idx:04d}.csv")
        with open(temp_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(chunk)
        return temp_file

    def split_phase(self):
        print("ФАЗА 1: РАЗБИЕНИЕ")
        print("-" * 40)
        start = time.time()
        self.temp_dir = tempfile.mkdtemp(prefix="ext_sort_py_")
        chunk_count = 0
        records_count = 0
        for header, chunk in self.read_chunks():
            temp_file = self.sort_and_write_chunk(header, chunk, chunk_count)
            self.temp_files.append(temp_file)
            records_count += len(chunk)
            chunk_count += 1
            if chunk_count % 10 == 0:
                print(f"  Создано чанков: {chunk_count}")
        elapsed = time.time() - start
        self.stats['split_time'] = elapsed
        self.stats['num_chunks'] = chunk_count
        self.stats['records_count'] = records_count
        print(f"  Создано {chunk_count} чанков")
        print(f"  Время разбиения: {elapsed:.2f} сек\n")
        return chunk_count

    def merge_phase(self):
        print("ФАЗА 2: СЛИЯНИЕ")
        print("-" * 40)
        start = time.time()
        if not self.temp_files:
            raise ValueError("Нет временных файлов")
        files = []
        readers = []
        try:
            for temp_file in self.temp_files:
                f = open(temp_file, 'r', encoding='utf-8')
                reader = csv.reader(f)
                header = next(reader)
                files.append(f)
                readers.append(reader)
            key_func = self.get_key_func()
            heap = []

            class ReverseKey:
                def __init__(self, key):
                    self.key = key
                def __lt__(self, other):
                    return self.key > other.key

            if self.reverse:
                def wrap_key(key):
                    return ReverseKey(key)
            else:
                def wrap_key(key):
                    return key

            heap = []
            for idx, reader in enumerate(readers):
                try:
                    row = next(reader)
                    val = key_func(row)
                    wrapped = wrap_key(val)
                    heapq.heappush(heap, (wrapped, idx, row))
                except StopIteration:
                    pass

            with open(self.output_file, 'w', newline='', encoding='utf-8') as out_f:
                writer = csv.writer(out_f)
                writer.writerow(header)
                output_count = 0
                while heap:
                    wrapped, idx, row = heapq.heappop(heap)
                    writer.writerow(row)
                    output_count += 1
                    if output_count % 50000 == 0:
                        print(f"  Записано записей: {output_count:,}")
                    try:
                        next_row = next(readers[idx])
                        next_val = key_func(next_row)
                        next_wrapped = wrap_key(next_val)
                        heapq.heappush(heap, (next_wrapped, idx, next_row))
                    except StopIteration:
                        pass
            print(f"  Записано {output_count:,} записей")
        finally:
            for f in files:
                f.close()
        elapsed = time.time() - start
        self.stats['merge_time'] = elapsed
        print(f"  Время слияния: {elapsed:.2f} сек\n")

    def sort(self):
        total_start = time.time()
        try:
            num_chunks = self.split_phase()
            if num_chunks == 0:
                raise ValueError("Нет данных")
            self.merge_phase()
        except Exception as e:
            print(f"Ошибка: {e}")
            raise
        finally:
            self.cleanup()
        self.stats['total_time'] = time.time() - total_start
        self.print_statistics()
        return self.stats

    def print_statistics(self):
        print(f"\n{'=' * 60}")
        print(f"ИТОГОВАЯ СТАТИСТИКА")
        print(f"{'=' * 60}")
        print(f"Всего записей: {self.stats['records_count']:,}")
        print(f"Количество чанков: {self.stats['num_chunks']}")
        print(f"Время разбиения: {self.stats['split_time']:.2f} сек")
        print(f"Время слияния: {self.stats['merge_time']:.2f} сек")
        print(f"Общее время: {self.stats['total_time']:.2f} сек")
        print(f"{'=' * 60}\n")

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Внешняя сортировка CSV файла')
    parser.add_argument('input_file', help='Входной CSV файл')
    parser.add_argument('output_file', nargs='?', default='sorted.txt', help='Выходной файл')
    parser.add_argument('sort_key', nargs='?', type=int, default=0, help='Ключ сортировки (0-5)')
    parser.add_argument('--reverse', '-r', action='store_true', help='Сортировка по убыванию')
    args = parser.parse_args()

    sorter = ExternalSortPython(args.input_file, args.output_file, args.sort_key, args.reverse)
    sorter.sort()

if __name__ == "__main__":
    main()