import json
import re
from datetime import timedelta

from sqlalchemy.orm import Session

from backend.app.llm.router import llm_router
from backend.app.models.travel_plan import TravelPlan, ItineraryDay, ItineraryItem
from backend.app.schemas.itinerary import (
    ItineraryGenerateRequest,
    ItineraryGenerateResponse,
    ItineraryDayResponse,
    ActivityResponse,
    BudgetBreakdown,
)


SYSTEM_PROMPT = """
You are an expert India travel itinerary planner.

Create practical, realistic travel itineraries.
Return ONLY valid JSON. Do not use Markdown fences.

Rules:
- Generate exactly the requested number of days.
- Respect the user's budget and travel style.
- Do not invent exact live prices, opening hours or availability.
- Use approximate activity costs only.
- Avoid unrealistic travel distances and overloaded schedules.
- Include useful activity descriptions and suggested time slots.
- Return this JSON structure:
{
  "days": [
    {
      "title": "Day title",
      "activities": [
        {
          "name": "Activity name",
          "description": "Short description",
          "location": "Suggested location",
          "start_time": "09:00",
          "duration_minutes": 120,
          "estimated_cost": 500
        }
      ]
    }
  ]
}
"""


def _parse_ai_json(content: str, expected_days: int) -> list[dict]:
    cleaned = content.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    data = json.loads(cleaned)
    days = data.get("days")

    if not isinstance(days, list) or len(days) != expected_days:
        raise ValueError("AI returned an invalid number of itinerary days.")

    for day in days:
        if not isinstance(day, dict) or not isinstance(day.get("activities"), list):
            raise ValueError("AI returned an invalid itinerary day.")

        for activity in day["activities"]:
            if not isinstance(activity, dict) or not activity.get("name"):
                raise ValueError("AI returned an invalid activity.")

    return days


def generate_itinerary(
    db: Session,
    user_id: int,
    payload: ItineraryGenerateRequest,
) -> ItineraryGenerateResponse:

    prompt_data = {
        "destination": payload.destination,
        "starting_location": payload.starting_location,
        "duration_days": payload.duration_days,
        "start_date": str(payload.start_date) if payload.start_date else None,
        "total_budget_inr": payload.budget,
        "travellers": payload.travellers,
        "travel_style": payload.travel_style,
        "interests": payload.interests,
    }

    user_prompt = (
        "Create a travel itinerary using these requirements:\n"
        + json.dumps(prompt_data, ensure_ascii=False)
    )

    llm_response = llm_router.generate_with_fallback(
        provider_name=payload.provider,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        fallback_providers=["groq"] if payload.provider == "azure" else ["azure"],
        temperature=0.3,
        max_tokens=3000,
    )

    generated_days = _parse_ai_json(
        llm_response.content,
        payload.duration_days,
    )

    end_date = (
        payload.start_date + timedelta(days=payload.duration_days - 1)
        if payload.start_date else None
    )

    plan = TravelPlan(
        user_id=user_id,
        title=f"{payload.destination} - {payload.duration_days} Day Trip",
        destination=payload.destination,
        starting_location=payload.starting_location,
        start_date=payload.start_date,
        end_date=end_date,
        estimated_budget=payload.budget,
        currency="INR",
        travellers=payload.travellers,
        travel_style=payload.travel_style,
        interests=payload.interests,
        status="draft",
    )

    try:
        db.add(plan)
        db.flush()

        response_days = []

        for day_index, generated_day in enumerate(generated_days, start=1):
            day_date = (
                payload.start_date + timedelta(days=day_index - 1)
                if payload.start_date else None
            )

            day = ItineraryDay(
                travel_plan_id=plan.id,
                day_number=day_index,
                day_date=day_date,
                title=str(generated_day.get("title") or f"Day {day_index}")[:200],
            )

            db.add(day)
            db.flush()

            response_activities = []

            for sequence, activity in enumerate(
                generated_day["activities"], start=1
            ):
                duration = activity.get("duration_minutes")
                if duration is not None:
                    duration = max(1, min(int(duration), 1440))

                estimated_cost = max(
                    0, float(activity.get("estimated_cost") or 0)
                )

                name = str(activity["name"])[:200]
                description = str(activity.get("description") or "")
                location = activity.get("location")
                start_time = activity.get("start_time")

                notes = (
                    f"Activity: {name}\n"
                    f"Description: {description}\n"
                    f"Location: {location or 'Not specified'}\n"
                    f"Estimated cost: INR {estimated_cost:.2f}"
                )

                db.add(
                    ItineraryItem(
                        itinerary_day_id=day.id,
                        sequence_number=sequence,
                        start_time=str(start_time)[:10] if start_time else None,
                        duration_minutes=duration,
                        notes=notes,
                    )
                )

                response_activities.append(
                    ActivityResponse(
                        name=name,
                        description=description,
                        location=location,
                        start_time=start_time,
                        duration_minutes=duration,
                        estimated_cost=estimated_cost,
                    )
                )

            response_days.append(
                ItineraryDayResponse(
                    day_number=day_index,
                    date=day_date,
                    title=day.title,
                    activities=response_activities,
                )
            )

        db.commit()
        db.refresh(plan)

    except Exception:
        db.rollback()
        raise

    budget = payload.budget

    return ItineraryGenerateResponse(
        plan_id=plan.id,
        title=plan.title,
        destination=payload.destination,
        starting_location=payload.starting_location,
        duration_days=payload.duration_days,
        travellers=payload.travellers,
        travel_style=payload.travel_style,
        budget=BudgetBreakdown(
            accommodation=round(budget * 0.35, 2),
            food=round(budget * 0.25, 2),
            transport=round(budget * 0.25, 2),
            activities=round(budget * 0.15, 2),
            total=round(budget, 2),
        ),
        days=response_days,
        provider=llm_response.provider,
        model=llm_response.model,
    )
