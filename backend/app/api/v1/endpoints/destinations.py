from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError

from backend.app.db.session import get_db

from backend.app.models.destination import (
    DestinationCategory,
    Destination,
    DestinationImage,
)

from backend.app.models.location import Locality

from backend.app.schemas.destination import (
    DestinationCategoryCreate,
    DestinationCategoryUpdate,
    DestinationCategoryResponse,
    DestinationCreate,
    DestinationUpdate,
    DestinationResponse,
    DestinationDetailResponse,
    DestinationImageCreate,
    DestinationImageResponse,
)


router = APIRouter(
    prefix="/destinations",
    tags=["Destination Management"],
)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def save_record(db: Session, record):
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Record already exists or violates a database constraint.",
        )


def update_record(db: Session, record, data: dict):
    try:
        for key, value in data.items():
            setattr(record, key, value)

        db.commit()
        db.refresh(record)
        return record
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Update conflicts with an existing record.",
        )


# ==========================================
# DESTINATION CATEGORY APIs
# ==========================================

@router.post(
    "/categories",
    response_model=DestinationCategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    data: DestinationCategoryCreate,
    db: Session = Depends(get_db),
):
    category = DestinationCategory(**data.model_dump())
    return save_record(db, category)


@router.get(
    "/categories",
    response_model=list[DestinationCategoryResponse],
)
def get_categories(
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(DestinationCategory)

    if search:
        statement = statement.where(
            DestinationCategory.name.ilike(f"%{search.strip()}%")
        )

    statement = statement.order_by(
        DestinationCategory.name
    ).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get(
    "/categories/{category_id}",
    response_model=DestinationCategoryResponse,
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = db.get(DestinationCategory, category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found.")

    return category


@router.put(
    "/categories/{category_id}",
    response_model=DestinationCategoryResponse,
)
def update_category(
    category_id: int,
    data: DestinationCategoryUpdate,
    db: Session = Depends(get_db),
):
    category = db.get(DestinationCategory, category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found.")

    return update_record(
        db,
        category,
        data.model_dump(exclude_unset=True),
    )


@router.delete(
    "/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = db.get(DestinationCategory, category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found.")

    if category.destinations:
        raise HTTPException(
            status_code=409,
            detail="Category contains destinations. Reassign them first.",
        )

    db.delete(category)
    db.commit()


# ==========================================
# DESTINATION APIs
# ==========================================

@router.post(
    "",
    response_model=DestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destination(
    data: DestinationCreate,
    db: Session = Depends(get_db),
):
    if not db.get(DestinationCategory, data.category_id):
        raise HTTPException(
            status_code=404,
            detail="Destination category not found.",
        )

    if data.locality_id is not None:
        if not db.get(Locality, data.locality_id):
            raise HTTPException(
                status_code=404,
                detail="Locality not found.",
            )

    destination = Destination(**data.model_dump())

    return save_record(db, destination)


@router.get(
    "",
    response_model=list[DestinationResponse],
)
def get_destinations(
    category_id: int | None = None,
    locality_id: int | None = None,
    search: str | None = None,
    verified_only: bool = False,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(Destination).where(
        Destination.is_active.is_(True)
    )

    if category_id is not None:
        statement = statement.where(
            Destination.category_id == category_id
        )

    if locality_id is not None:
        statement = statement.where(
            Destination.locality_id == locality_id
        )

    if search:
        statement = statement.where(
            Destination.name.ilike(f"%{search.strip()}%")
        )

    if verified_only:
        statement = statement.where(
            Destination.is_verified.is_(True)
        )

    statement = statement.order_by(
        Destination.name
    ).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get(
    "/{destination_id}",
    response_model=DestinationDetailResponse,
)
def get_destination(
    destination_id: int,
    db: Session = Depends(get_db),
):
    statement = (
        select(Destination)
        .options(
            selectinload(Destination.category),
            selectinload(Destination.images),
        )
        .where(Destination.id == destination_id)
    )

    destination = db.scalar(statement)

    if not destination:
        raise HTTPException(
            status_code=404,
            detail="Destination not found.",
        )

    return destination


@router.put(
    "/{destination_id}",
    response_model=DestinationResponse,
)
def update_destination(
    destination_id: int,
    data: DestinationUpdate,
    db: Session = Depends(get_db),
):
    destination = db.get(Destination, destination_id)

    if not destination:
        raise HTTPException(
            status_code=404,
            detail="Destination not found.",
        )

    update_data = data.model_dump(exclude_unset=True)

    if "category_id" in update_data:
        if not db.get(DestinationCategory, update_data["category_id"]):
            raise HTTPException(
                status_code=404,
                detail="Destination category not found.",
            )

    if update_data.get("locality_id") is not None:
        if not db.get(Locality, update_data["locality_id"]):
            raise HTTPException(
                status_code=404,
                detail="Locality not found.",
            )

    return update_record(db, destination, update_data)


@router.delete(
    "/{destination_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_destination(
    destination_id: int,
    db: Session = Depends(get_db),
):
    destination = db.get(Destination, destination_id)

    if not destination:
        raise HTTPException(
            status_code=404,
            detail="Destination not found.",
        )

    db.delete(destination)
    db.commit()


# ==========================================
# DESTINATION IMAGE APIs
# ==========================================

@router.post(
    "/{destination_id}/images",
    response_model=DestinationImageResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_destination_image(
    destination_id: int,
    data: DestinationImageCreate,
    db: Session = Depends(get_db),
):
    if not db.get(Destination, destination_id):
        raise HTTPException(
            status_code=404,
            detail="Destination not found.",
        )

    image = DestinationImage(
        destination_id=destination_id,
        **data.model_dump(),
    )

    return save_record(db, image)


@router.get(
    "/{destination_id}/images",
    response_model=list[DestinationImageResponse],
)
def get_destination_images(
    destination_id: int,
    db: Session = Depends(get_db),
):
    if not db.get(Destination, destination_id):
        raise HTTPException(
            status_code=404,
            detail="Destination not found.",
        )

    statement = select(DestinationImage).where(
        DestinationImage.destination_id == destination_id
    )

    return db.scalars(statement).all()


@router.delete(
    "/images/{image_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_destination_image(
    image_id: int,
    db: Session = Depends(get_db),
):
    image = db.get(DestinationImage, image_id)

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Destination image not found.",
        )

    db.delete(image)
    db.commit()