"""CLI для предобработки датасета: DICOM → .npy.

Использование:
  python -m scripts.preprocess_dataset data/raw data/processed
"""

from __future__ import annotations

import logging
import sys

from app.services.preprocessing import preprocess_dataset


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    if len(sys.argv) < 3:
        print("Usage: python -m scripts.preprocess_dataset <raw_dir> <out_dir>")
        sys.exit(1)

    raw_dir, out_dir = sys.argv[1], sys.argv[2]
    saved = preprocess_dataset(raw_dir, out_dir)
    print(f"\nГотово. Сохранено файлов: {len(saved)}")
    for uid, path in list(saved.items())[:5]:
        print(f"  {uid} -> {path}")
    if len(saved) > 5:
        print(f"  ... и ещё {len(saved) - 5}")


if __name__ == "__main__":
    main()