"""Связывание тензоров .npy с CaseID и генерация финального датасета."""
import shutil
from pathlib import Path

import pydicom

RAW_DIR = Path("data/raw")
STUDIES_DIR = RAW_DIR / "Studies"
PROCESSED_DIR = Path("data/processed")
FINAL_DIR = Path("data/final_dataset")

def main():
    if not PROCESSED_DIR.exists():
        print("Ошибка: нет папки data/processed с .npy файлами")
        return

    FINAL_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Создаем карту: StudyInstanceUID -> CaseID
    # Читаем по одному файлу из каждой папки Studies, чтобы узнать UID
    print("Сканирую оригинальные DICOM для связи UID и CaseID...")
    uid_to_case = {}
    for case_dir in STUDIES_DIR.iterdir():
        if not case_dir.is_dir():
            continue
        
        # Берем первый попавшийся .dcm файл в папке
        dcm_files = list(case_dir.glob("*.dcm"))
        if not dcm_files:
            continue
            
        try:
            ds = pydicom.dcmread(str(dcm_files[0]), stop_before_pixels=True)
            study_uid = str(ds.StudyInstanceUID)
            uid_to_case[study_uid] = case_dir.name
        except Exception as e:
            print(f"Ошибка чтения {dcm_files[0]}: {e}")

    # 2. Копируем .npy файлы под новыми именами
    print("Переименовываем тензоры...")
    count = 0
    for npy_file in PROCESSED_DIR.glob("*.npy"):
        study_uid = npy_file.stem  # имя файла без .npy
        
        if study_uid in uid_to_case:
            case_id = uid_to_case[study_uid]
            new_name = f"{case_id}.npy"
            shutil.copy(npy_file, FINAL_DIR / new_name)
            count += 1
        else:
            print(f" Не найден CaseID для {study_uid}")

    # 3. Копируем labels.csv в финальную папку
    labels_src = RAW_DIR / "labels.csv"
    if labels_src.exists():
        shutil.copy(labels_src, FINAL_DIR / "labels.csv")
        print(" labels.csv скопирован в финальную папку.")
    else:
        print(" labels.csv не найден. Запусти сначала generate_labels.py")

    print(f"\n Готово! {count} тензоров с разметкой лежат в {FINAL_DIR}")

if __name__ == "__main__":
    main()