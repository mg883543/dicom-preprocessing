"""Генерация файла labels.csv на основе наличия STL-масок."""
import csv
import re
from pathlib import Path

RAW_DIR = Path("data/raw")
STUDIES_DIR = RAW_DIR / "Studies"
ANNOTATIONS_DIR = RAW_DIR / "Annotations"
OUTPUT_CSV = RAW_DIR / "labels.csv"

def main():
    if not STUDIES_DIR.exists() or not ANNOTATIONS_DIR.exists():
        print("Ошибка: не найдены папки Studies или Annotations в data/raw")
        return

    # Собираем все доступные CaseID из папок (например, '001', '002')
    study_ids = {p.name for p in STUDIES_DIR.iterdir() if p.is_dir()}
    
    # Собираем ID из аннотаций (отрезаем 'an_' и '.stl', убираем суффиксы вроде '_1')
    # Пример: an_008_1.stl -> 008
    annotated_ids = set()
    for f in ANNOTATIONS_DIR.glob("*.stl"):
        match = re.search(r"an_(\d+)", f.name)
        if match:
            annotated_ids.add(match.group(1))

    # Формируем разметку
    labels = []
    for study_id in sorted(study_ids):
        has_aneurysm = 1 if study_id in annotated_ids else 0
        labels.append({
            "case_id": study_id,
            "has_aneurysm": has_aneurysm
        })

    # Сохраняем в CSV
    with open(OUTPUT_CSV, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "has_aneurysm"])
        writer.writeheader()
        writer.writerows(labels)

    # Выводим статистику
    total = len(labels)
    positive = sum(l["has_aneurysm"] for l in labels)
    negative = total - positive
    
    print(f"Файл {OUTPUT_CSV} создан!")
    print(f"Всего исследований: {total}")
    print(f"С аневризмой (1): {positive}")
    print(f"Без аневризмы (0): {negative}")

if __name__ == "__main__":
    main()