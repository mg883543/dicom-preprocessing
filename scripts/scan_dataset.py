"""Сканирование датасета DICOM: сбор статистики по сериям."""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import pydicom


def scan_folder(root: str | Path) -> dict:
    """Быстрый проход по всем DICOM-файлам. Группирует по Study + Series."""
    root = Path(root)
    studies: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))

    for path in root.rglob("*"):
        if not path.is_file():
            continue
        try:
            ds = pydicom.dcmread(str(path), stop_before_pixels=True)
        except Exception:
            continue

        study_uid = str(getattr(ds, "StudyInstanceUID", ""))
        series_uid = str(getattr(ds, "SeriesInstanceUID", ""))
        if not study_uid or not series_uid:
            continue

        studies[study_uid][series_uid].append(
            {
                "path": str(path),
                "modality": getattr(ds, "Modality", None),
                "series_description": getattr(ds, "SeriesDescription", None),
                "protocol_name": getattr(ds, "ProtocolName", None),
                "rows": getattr(ds, "Rows", None),
                "columns": getattr(ds, "Columns", None),
                "slice_thickness": getattr(ds, "SliceThickness", None),
                "pixel_spacing": list(getattr(ds, "PixelSpacing", []) or []),
                "instance_number": getattr(ds, "InstanceNumber", None),
                "transfer_syntax": str(
                    getattr(ds.file_meta, "TransferSyntaxUID", "")
                ),
            }
        )
    return studies


def print_report(studies: dict, limit_studies: int | None = None) -> None:
    print(f"\nВсего исследований: {len(studies)}\n")
    for i, (study_uid, series_dict) in enumerate(studies.items()):
        if limit_studies is not None and i >= limit_studies:
            break
        print(f"Study: {study_uid}  ({len(series_dict)} серий)")
        for series_uid, slices in series_dict.items():
            first = slices[0]
            print(
                f"  Series: {series_uid[:20]}... "
                f"| slices={len(slices)} "
                f"| mod={first['modality']} "
                f"| desc={first['series_description']!r} "
                f"| proto={first['protocol_name']!r} "
                f"| {first['rows']}x{first['columns']} "
                f"| thick={first['slice_thickness']} "
                f"| spacing={first['pixel_spacing']} "
                f"| ts={first['transfer_syntax']}"
            )
        print()


def summarize_series_descriptions(studies: dict) -> None:
    """Сколько раз встречается каждое SeriesDescription — для правила выбора."""
    from collections import Counter

    counter = Counter()
    for series_dict in studies.values():
        for slices in series_dict.values():
            desc = slices[0]["series_description"]
            counter[desc] += 1

    print("\n=== SeriesDescription (частота) ===")
    for desc, count in counter.most_common():
        print(f"  {count:5d}  {desc!r}")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python -m scripts.scan_dataset <path_to_dicom_root>")
        sys.exit(1)

    root = sys.argv[1]
    print(f"Сканирую: {root}")
    studies = scan_folder(root)
    print_report(studies, limit_studies=10)
    summarize_series_descriptions(studies)


if __name__ == "__main__":
    main()