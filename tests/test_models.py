import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.models import Classification, DicomFile, Study, User


@pytest.fixture
async def session():
    """In-memory SQLite для тестов."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as s:
        yield s

    await engine.dispose()


async def test_create_user(session: AsyncSession):
    user = User(email="test@example.com", hashed_password="hash")
    session.add(user)
    await session.commit()
    await session.refresh(user)

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.is_active is True


async def test_create_study_with_files_and_classification(session: AsyncSession):
    user = User(email="doc@example.com", hashed_password="hash")
    session.add(user)
    await session.commit()
    await session.refresh(user)

    study = Study(user_id=user.id, study_uid="1.2.3.4.5", modality="CT")
    session.add(study)
    await session.commit()
    await session.refresh(study)

    dicom = DicomFile(
        study_id=study.id,
        series_uid="1.2.3.4.6",
        instance_uid="1.2.3.4.7",
        file_path="/data/slice1.dcm",
        size_bytes=1024,
    )
    classification = Classification(
        study_id=study.id,
        has_pathology=True,
        probability=0.95,
        model_version="v0.1",
        processing_ms=1200,
    )
    session.add_all([dicom, classification])
    await session.commit()

    assert study.id is not None
    assert dicom.id is not None
    assert classification.id is not None
    assert classification.has_pathology is True