from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.travel_plan import TravelPlan, ItineraryDay
from backend.app.schemas.itinerary import (
    ItineraryGenerateRequest,
    ItineraryGenerateResponse,
)
from backend.app.services.itinerary_service import generate_itinerary


router = APIRouter(
    prefix="/itineraries",
    tags=["Itineraries"],
)


@router.post(
    "/generate",
    response_model=ItineraryGenerateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_itinerary(
    payload: ItineraryGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return generate_itinerary(
            db=db,
            user_id=current_user.id,
            payload=payload,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Invalid AI itinerary response: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Itinerary generation failed. Please try again.",
        ) from exc


@router.get("/")
def list_my_itineraries(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plans = (
        db.query(TravelPlan)
        .filter(TravelPlan.user_id == current_user.id)
        .order_by(TravelPlan.created_at.desc())
        .all()
    )

    return [
        {
            "id": plan.id,
            "title": plan.title,
            "destination": plan.destination,
            "start_date": plan.start_date,
            "end_date": plan.end_date,
            "budget": float(plan.estimated_budget) if plan.estimated_budget else None,
            "travellers": plan.travellers,
            "travel_style": plan.travel_style,
            "status": plan.status,
        }
        for plan in plans
    ]


@router.get("/{plan_id}")
def get_itinerary(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = (
        db.query(TravelPlan)
        .options(
            selectinload(TravelPlan.days).selectinload(ItineraryDay.items)
        )
        .filter(
            TravelPlan.id == plan_id,
            TravelPlan.user_id == current_user.id,
        )
        .first()
    )

    if plan is None:
        raise HTTPException(status_code=404, detail="Itinerary not found.")

    return {
        "id": plan.id,
        "title": plan.title,
        "destination": plan.destination,
        "starting_location": plan.starting_location,
        "start_date": plan.start_date,
        "end_date": plan.end_date,
        "budget": float(plan.estimated_budget) if plan.estimated_budget else None,
        "currency": plan.currency,
        "travellers": plan.travellers,
        "travel_style": plan.travel_style,
        "interests": plan.interests,
        "days": [
            {
                "day_number": day.day_number,
                "date": day.day_date,
                "title": day.title,
                "activities": [
                    {
                        "sequence": item.sequence_number,
                        "start_time": item.start_time,
                        "duration_minutes": item.duration_minutes,
                        "notes": item.notes,
                    }
                    for item in sorted(day.items, key=lambda x: x.sequence_number)
                ],
            }
            for day in sorted(plan.days, key=lambda x: x.day_number)
        ],
    }


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_itinerary(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = (
        db.query(TravelPlan)
        .filter(
            TravelPlan.id == plan_id,
            TravelPlan.user_id == current_user.id,
        )
        .first()
    )

    if plan is None:
        raise HTTPException(status_code=404, detail="Itinerary not found.")

    db.delete(plan)
    db.commit()
    return None
