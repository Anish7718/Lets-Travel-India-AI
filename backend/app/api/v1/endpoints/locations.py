from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.db.session import get_db

from backend.app.models.location import (
    State,
    District,
    Tehsil,
    City,
    Locality,
)

from backend.app.schemas.location import (
    StateCreate,
    StateUpdate,
    StateResponse,
    DistrictCreate,
    DistrictUpdate,
    DistrictResponse,
    TehsilCreate,
    TehsilUpdate,
    TehsilResponse,
    CityCreate,
    CityUpdate,
    CityResponse,
    LocalityCreate,
    LocalityUpdate,
    LocalityResponse,
)


router = APIRouter(
    prefix="/locations",
    tags=["Location Management"],
)


# ==========================================
# COMMON HELPER FUNCTIONS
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
# STATE APIs
# ==========================================

@router.post(
    "/states",
    response_model=StateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_state(
    data: StateCreate,
    db: Session = Depends(get_db),
):
    state = State(**data.model_dump())
    return save_record(db, state)


@router.get("/states", response_model=list[StateResponse])
def get_states(
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(State)

    if search:
        statement = statement.where(
            State.name.ilike(f"%{search.strip()}%")
        )

    statement = statement.order_by(State.name).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get("/states/{state_id}", response_model=StateResponse)
def get_state(state_id: int, db: Session = Depends(get_db)):
    state = db.get(State, state_id)

    if not state:
        raise HTTPException(status_code=404, detail="State not found.")

    return state


@router.put("/states/{state_id}", response_model=StateResponse)
def update_state(
    state_id: int,
    data: StateUpdate,
    db: Session = Depends(get_db),
):
    state = db.get(State, state_id)

    if not state:
        raise HTTPException(status_code=404, detail="State not found.")

    return update_record(
        db, state, data.model_dump(exclude_unset=True)
    )


@router.delete("/states/{state_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_state(state_id: int, db: Session = Depends(get_db)):
    state = db.get(State, state_id)

    if not state:
        raise HTTPException(status_code=404, detail="State not found.")

    if state.districts:
        raise HTTPException(
            status_code=409,
            detail="Delete or reassign its districts before deleting this state.",
        )

    db.delete(state)
    db.commit()


# ==========================================
# DISTRICT APIs
# ==========================================

@router.post(
    "/districts",
    response_model=DistrictResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_district(
    data: DistrictCreate,
    db: Session = Depends(get_db),
):
    if not db.get(State, data.state_id):
        raise HTTPException(status_code=404, detail="State not found.")

    district = District(**data.model_dump())
    return save_record(db, district)


@router.get("/districts", response_model=list[DistrictResponse])
def get_districts(
    state_id: int | None = None,
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(District)

    if state_id is not None:
        statement = statement.where(District.state_id == state_id)

    if search:
        statement = statement.where(
            District.name.ilike(f"%{search.strip()}%")
        )

    statement = statement.order_by(District.name).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get("/districts/{district_id}", response_model=DistrictResponse)
def get_district(district_id: int, db: Session = Depends(get_db)):
    district = db.get(District, district_id)

    if not district:
        raise HTTPException(status_code=404, detail="District not found.")

    return district


@router.put("/districts/{district_id}", response_model=DistrictResponse)
def update_district(
    district_id: int,
    data: DistrictUpdate,
    db: Session = Depends(get_db),
):
    district = db.get(District, district_id)

    if not district:
        raise HTTPException(status_code=404, detail="District not found.")

    return update_record(
        db, district, data.model_dump(exclude_unset=True)
    )


@router.delete(
    "/districts/{district_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_district(district_id: int, db: Session = Depends(get_db)):
    district = db.get(District, district_id)

    if not district:
        raise HTTPException(status_code=404, detail="District not found.")

    if district.tehsils:
        raise HTTPException(
            status_code=409,
            detail="Delete or reassign its tehsils first.",
        )

    db.delete(district)
    db.commit()


# ==========================================
# TEHSIL APIs
# ==========================================

@router.post(
    "/tehsils",
    response_model=TehsilResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_tehsil(
    data: TehsilCreate,
    db: Session = Depends(get_db),
):
    if not db.get(District, data.district_id):
        raise HTTPException(status_code=404, detail="District not found.")

    tehsil = Tehsil(**data.model_dump())
    return save_record(db, tehsil)


@router.get("/tehsils", response_model=list[TehsilResponse])
def get_tehsils(
    district_id: int | None = None,
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(Tehsil)

    if district_id is not None:
        statement = statement.where(
            Tehsil.district_id == district_id
        )

    if search:
        statement = statement.where(
            Tehsil.name.ilike(f"%{search.strip()}%")
        )

    statement = statement.order_by(Tehsil.name).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get("/tehsils/{tehsil_id}", response_model=TehsilResponse)
def get_tehsil(tehsil_id: int, db: Session = Depends(get_db)):
    tehsil = db.get(Tehsil, tehsil_id)

    if not tehsil:
        raise HTTPException(status_code=404, detail="Tehsil not found.")

    return tehsil


@router.put("/tehsils/{tehsil_id}", response_model=TehsilResponse)
def update_tehsil(
    tehsil_id: int,
    data: TehsilUpdate,
    db: Session = Depends(get_db),
):
    tehsil = db.get(Tehsil, tehsil_id)

    if not tehsil:
        raise HTTPException(status_code=404, detail="Tehsil not found.")

    return update_record(
        db, tehsil, data.model_dump(exclude_unset=True)
    )


@router.delete("/tehsils/{tehsil_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tehsil(tehsil_id: int, db: Session = Depends(get_db)):
    tehsil = db.get(Tehsil, tehsil_id)

    if not tehsil:
        raise HTTPException(status_code=404, detail="Tehsil not found.")

    if tehsil.cities:
        raise HTTPException(
            status_code=409,
            detail="Delete or reassign its cities first.",
        )

    db.delete(tehsil)
    db.commit()


# ==========================================
# CITY APIs
# ==========================================

@router.post(
    "/cities",
    response_model=CityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_city(
    data: CityCreate,
    db: Session = Depends(get_db),
):
    if not db.get(Tehsil, data.tehsil_id):
        raise HTTPException(status_code=404, detail="Tehsil not found.")

    city = City(**data.model_dump())
    return save_record(db, city)


@router.get("/cities", response_model=list[CityResponse])
def get_cities(
    tehsil_id: int | None = None,
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(City)

    if tehsil_id is not None:
        statement = statement.where(City.tehsil_id == tehsil_id)

    if search:
        statement = statement.where(
            City.name.ilike(f"%{search.strip()}%")
        )

    statement = statement.order_by(City.name).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get("/cities/{city_id}", response_model=CityResponse)
def get_city(city_id: int, db: Session = Depends(get_db)):
    city = db.get(City, city_id)

    if not city:
        raise HTTPException(status_code=404, detail="City not found.")

    return city


@router.put("/cities/{city_id}", response_model=CityResponse)
def update_city(
    city_id: int,
    data: CityUpdate,
    db: Session = Depends(get_db),
):
    city = db.get(City, city_id)

    if not city:
        raise HTTPException(status_code=404, detail="City not found.")

    return update_record(
        db, city, data.model_dump(exclude_unset=True)
    )


@router.delete("/cities/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(city_id: int, db: Session = Depends(get_db)):
    city = db.get(City, city_id)

    if not city:
        raise HTTPException(status_code=404, detail="City not found.")

    if city.localities:
        raise HTTPException(
            status_code=409,
            detail="Delete or reassign its localities first.",
        )

    db.delete(city)
    db.commit()


# ==========================================
# LOCALITY APIs
# ==========================================

@router.post(
    "/localities",
    response_model=LocalityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_locality(
    data: LocalityCreate,
    db: Session = Depends(get_db),
):
    if not db.get(City, data.city_id):
        raise HTTPException(status_code=404, detail="City not found.")

    locality = Locality(**data.model_dump())
    return save_record(db, locality)


@router.get("/localities", response_model=list[LocalityResponse])
def get_localities(
    city_id: int | None = None,
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(Locality).where(Locality.is_active.is_(True))

    if city_id is not None:
        statement = statement.where(Locality.city_id == city_id)

    if search:
        statement = statement.where(
            Locality.name.ilike(f"%{search.strip()}%")
        )

    statement = statement.order_by(Locality.name).offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get("/localities/{locality_id}", response_model=LocalityResponse)
def get_locality(locality_id: int, db: Session = Depends(get_db)):
    locality = db.get(Locality, locality_id)

    if not locality:
        raise HTTPException(status_code=404, detail="Locality not found.")

    return locality


@router.put("/localities/{locality_id}", response_model=LocalityResponse)
def update_locality(
    locality_id: int,
    data: LocalityUpdate,
    db: Session = Depends(get_db),
):
    locality = db.get(Locality, locality_id)

    if not locality:
        raise HTTPException(status_code=404, detail="Locality not found.")

    return update_record(
        db, locality, data.model_dump(exclude_unset=True)
    )


@router.delete(
    "/localities/{locality_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_locality(locality_id: int, db: Session = Depends(get_db)):
    locality = db.get(Locality, locality_id)

    if not locality:
        raise HTTPException(status_code=404, detail="Locality not found.")

    db.delete(locality)
    db.commit()