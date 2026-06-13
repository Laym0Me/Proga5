import csv
import random
import os
import time
import argparse
from datetime import datetime, timedelta

class LiteratureDataGenerator:
    def __init__(self):
        self.authors = [
            "Александр Пушкин", "Лев Толстой", "Фёдор Достоевский", "Антон Чехов",
            "Иван Тургенев", "Николай Гоголь", "Михаил Булгаков", "Борис Пастернак",
            "Анна Ахматова", "Марина Цветаева", "Владимир Набоков", "Иван Бунин",
            "Михаил Шолохов", "Александр Солженицын", "Виктор Пелевин", "Татьяна Толстая"
        ]
        self.titles_prefix = [
            "Война и ", "Преступление и ", "Анна ", "Евгений ", "Мёртвые ",
            "Тихий ", "Доктор ", "Мастер и ", "Собачье ", "Записки из ",
            "Белая ", "Чёрный ", "Солнечный ", "Лунный ", "Старик и "
        ]
        self.titles_suffix = [
            "мир", "наказание", "Каренина", "Онегин", "души", "Дон", "Живаго",
            "Маргарита", "сердце", "подполья", "гвардия", "монах", "удар", "берег", "море"
        ]
        self.standard_genres = ["Стих", "Поэма", "Рассказ", "Повесть", "Роман", "Драма", "Эссе"]
        self.other_genres = ["ЯЯЯ", "adasd", "ad"]
        self.availability = ["Internet", "Book"]

    def generate_title(self) -> str:
        prefix = random.choice(self.titles_prefix)
        suffix = random.choice(self.titles_suffix)
        return (prefix + suffix).strip()

    def generate_author(self) -> str:
        return random.choice(self.authors)

    def generate_genre(self) -> str:
        if random.random() < 0.2:
            return random.choice(self.other_genres)
        return random.choice(self.standard_genres)

    def generate_pages(self, genre: str) -> int:
        ranges = {
            "Стих": (1, 50), "Поэма": (20, 150), "Рассказ": (5, 60),
            "Повесть": (60, 200), "Роман": (200, 1000), "Драма": (50, 250),
            "Эссе": (10, 100),
            "ЯЯЯ": (1, 500),
            "adasd": (10, 300),
            "ad": (5, 200)
        }
        low, high = ranges.get(genre, (10, 500))
        return random.randint(low, high)

    def generate_date(self, years_ago_max: int, years_ago_min: int = 0) -> str:
        days_ago = random.randint(years_ago_min * 365, years_ago_max * 365)
        date = datetime.now() - timedelta(days=days_ago)
        return date.strftime('%Y-%m-%d')

    def generate_availability(self) -> str:
        return random.choice(self.availability)

    def generate_work(self) -> dict:
        genre = self.generate_genre()
        return {
            'author': self.generate_author(),
            'title': self.generate_title(),
            'genre': genre,
            'pages': self.generate_pages(genre),
            'publication_date': self.generate_date(years_ago_max=300, years_ago_min=0),
            'availability': self.generate_availability()
        }

    def generate_file(self, filename: str, target_size_gb: float):
        target_size_bytes = int(target_size_gb * 1024 * 1024 * 1024)
        print(f"\n{'=' * 60}")
        print(f"ГЕНЕРАЦИЯ ДАННЫХ (ЛИТЕРАТУРА)")
        print(f"{'=' * 60}")
        print(f"Файл: {filename}")
        print(f"Целевой размер: {target_size_gb:.2f} ГБ ({target_size_gb*1024:.1f} МБ)")
        print(f"{'=' * 60}\n")

        start_time = time.time()
        row_count = 0
        stats = {'by_genre': {}, 'by_availability': {}}

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['author', 'title', 'genre', 'pages', 'publication_date', 'availability'])

            last_progress = 0
            while True:
                work = self.generate_work()
                writer.writerow([
                    work['author'], work['title'], work['genre'],
                    work['pages'], work['publication_date'], work['availability']
                ])
                row_count += 1

                stats['by_genre'][work['genre']] = stats['by_genre'].get(work['genre'], 0) + 1
                stats['by_availability'][work['availability']] = stats['by_availability'].get(work['availability'], 0) + 1

                if row_count % 5000 == 0:
                    current_size = f.tell()
                    progress = (current_size / target_size_bytes) * 100
                    if progress - last_progress >= 1:
                        elapsed = time.time() - start_time
                        remaining = (elapsed / progress) * (100 - progress) if progress > 0 else 0
                        print(f"Прогресс: {progress:.1f}% | Размер: {current_size // (1024*1024)}/{target_size_gb*1024:.0f} МБ | "
                              f"Записей: {row_count:,} | Осталось: {remaining:.0f} сек")
                        last_progress = progress

                    if current_size >= target_size_bytes:
                        print(f"\nГотово! Достигли нужного размера.")
                        break

        elapsed = time.time() - start_time
        final_size = os.path.getsize(filename) / (1024*1024*1024)
        print(f"\n{'=' * 60}")
        print(f"ГЕНЕРАЦИЯ ЗАВЕРШЕНА")
        print(f"{'=' * 60}")
        print(f"Всего записей: {row_count:,}")
        print(f"\nПо жанрам:")
        for genre, cnt in sorted(stats['by_genre'].items()):
            print(f"  {genre}: {cnt:,} ({cnt/row_count*100:.1f}%)")
        print(f"\nДоступность:")
        for avail, cnt in stats['by_availability'].items():
            print(f"  {avail}: {cnt:,} ({cnt/row_count*100:.1f}%)")
        print(f"Размер файла: {final_size:.2f} ГБ ({final_size*1024:.1f} МБ)")
        print(f"Время: {elapsed:.2f} сек")
        print(f"{'=' * 60}\n")

def generate_test_data(filename: str, num_records: int = 100000):
    generator = LiteratureDataGenerator()
    print(f"\n{'=' * 60}")
    print(f"ГЕНЕРАЦИЯ ТЕСТОВЫХ ДАННЫХ")
    print(f"Файл: {filename}, записей: {num_records:,}")
    print(f"{'=' * 60}\n")
    start_time = time.time()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['author', 'title', 'genre', 'pages', 'publication_date', 'availability'])
        for i in range(num_records):
            work = generator.generate_work()
            writer.writerow([work['author'], work['title'], work['genre'],
                             work['pages'], work['publication_date'], work['availability']])
            if (i+1) % 20000 == 0:
                print(f"  Создано {i+1:,} записей...")
    elapsed = time.time() - start_time
    file_size = os.path.getsize(filename) / (1024*1024)
    print(f"\nТестовые данные готовы! {num_records:,} записей, размер {file_size:.1f} МБ, время {elapsed:.2f} сек\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Генератор данных о литературных произведениях')
    parser.add_argument('--test', action='store_true', help='Сгенерировать тестовые данные (100k записей)')
    parser.add_argument('--size', type=float, default=1.1, help='Размер файла в ГБ (для полной генерации)')
    parser.add_argument('--output', default='data.csv', help='Выходной файл')
    args = parser.parse_args()

    if args.test:
        generate_test_data(args.output, num_records=100000)
    else:
        generator = LiteratureDataGenerator()
        generator.generate_file(args.output, target_size_gb=args.size)