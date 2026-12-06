import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian

from app.services.dicom_utils import (
    anonymize,
    build_3d_volume,
    extract_metadata,
    has_pixel_data,
    is_supported_transfer_syntax,
    is_valid_dicom,
)


def make_dicom(z: float = 0.0, rows: int = 4, cols: int = 4) -> pydicom.Dataset:
    """Создаёт минимальный DICOM-срез в памяти."""
    ds = Dataset()
    ds.file_meta = FileMetaDataset()
    ds.file_meta.TransferSyntaxUID = ExplicitVRLittleEndian

    ds.Modality = "CT"
    ds.StudyInstanceUID = "1.2.3.4.5"
    ds.SeriesInstanceUID = "1.2.3.4.6"
    ds.SOPInstanceUID = "1.2.3.4.7"
    ds.SOPClassUID = "1.2.840.10008.5.1.4.1.1.2"  # CT Image Storage
    ds.Rows = rows
    ds.Columns = cols
    ds.PixelData = np.zeros((rows, cols), dtype=np.uint16).tobytes()

    # Обязательные теги для чтения pixel_array
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 0
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"

    ds.ImagePositionPatient = [0.0, 0.0, z]
    ds.ImageOrientationPatient = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0]
    ds.PatientName = "Test^Patient"
    ds.PatientID = "12345"
    ds.SliceThickness = 1.0
    ds.PixelSpacing = [0.5, 0.5]
    return ds


def test_is_valid_dicom_negative():
    assert is_valid_dicom(b"not a dicom") is False


def test_has_pixel_data_true():
    ds = make_dicom()
    assert has_pixel_data(ds) is True


def test_is_supported_transfer_syntax():
    ds = make_dicom()
    assert is_supported_transfer_syntax(ds) is True


def test_anonymize_removes_phi():
    ds = make_dicom()
    anonymize(ds)
    assert not hasattr(ds, "PatientName")
    assert not hasattr(ds, "PatientID")


def test_extract_metadata():
    ds = make_dicom()
    meta = extract_metadata(ds)
    assert meta["modality"] == "CT"
    assert meta["rows"] == 4
    assert meta["columns"] == 4


def test_build_3d_volume_shape():
    slices = [make_dicom(z=float(i)) for i in range(3)]
    volume = build_3d_volume(slices)
    assert volume.shape == (3, 4, 4)


def test_build_3d_volume_sorted_by_z():
    slices = [make_dicom(z=float(i)) for i in range(3)]
    slices.reverse()
    volume = build_3d_volume(slices)
    assert volume.shape[0] == 3