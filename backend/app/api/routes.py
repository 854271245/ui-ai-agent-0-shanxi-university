from __future__ import annotations

import math
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import Building, CanteenItem, Classroom, Errand, ExpressStation, MarketplaceItem
from app.schemas.entities import (
    AnalyticsOut,
    AnnouncementOut,
    BuildingOut,
    CanteenItemOut,
    ChatRequest,
    ChatResponse,
    ClassroomOut,
    ErrandIn,
    ErrandOut,
    ExpressStationOut,
    MarketplaceItemIn,
    MarketplaceItemOut,
    RouteOut,
    WeatherOut,
)
from app.services.aggregator import campus_calendar, fetch_official_list, fetch_weather
from app.services.cache import cache
from app.services.llm import chat_with_rag
from app.services.rag import retrieve

router = APIRouter(prefix="/api")


def haversine_meters(a: Building, b: Building) -> int:
    radius = 6_371_000
    lat1 = math.radians(a.lat)
    lat2 = math.radians(b.lat)
    d_lat = math.radians(b.lat - a.lat)
    d_lng = math.radians(b.lng - a.lng)
    value = math.sin(d_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(d_lng / 2) ** 2
    return round(2 * radius * math.asin(math.sqrt(value)))


@router.get("/buildings", response_model=list[BuildingOut], tags=["Campus Map"])
def list_buildings(
    db: Annotated[Session, Depends(get_db)],
    q: str | None = Query(default=None),
    type: str | None = Query(default=None),
) -> list[Building]:
    query = db.query(Building).order_by(Building.type, Building.name)
    if q:
        query = query.filter(or_(Building.name.ilike(f"%{q}%"), Building.description.ilike(f"%{q}%")))
    if type:
        query = query.filter(Building.type == type)
    return query.all()


@router.get("/map/route", response_model=RouteOut, tags=["Campus Map"])
def route_plan(
    db: Annotated[Session, Depends(get_db)],
    from_id: str = Query(...),
    to_id: str = Query(...),
) -> dict:
    origin = db.get(Building, from_id)
    destination = db.get(Building, to_id)
    if not origin or not destination:
        raise HTTPException(status_code=404, detail="Origin or destination not found")
    distance = haversine_meters(origin, destination)
    eta = max(2, math.ceil(distance / 80))
    return {
        "origin": origin,
        "destination": destination,
        "distance_meters": distance,
        "eta_minutes": eta,
        "steps": [
            f"从{origin.name}出发，沿校区主步道前进",
            "优先选择照明良好和人流稳定的路线",
            f"到达{destination.name}，预计步行 {eta} 分钟",
        ],
        "path": [
            {"lat": origin.lat, "lng": origin.lng},
            {"lat": (origin.lat + destination.lat) / 2 + 0.00018, "lng": (origin.lng + destination.lng) / 2},
            {"lat": destination.lat, "lng": destination.lng},
        ],
    }


@router.get("/life/weather", response_model=WeatherOut, tags=["Campus Life"])
async def weather() -> dict:
    return await cache.get_or_set("life:weather", 600, fetch_weather)


@router.get("/life/announcements", response_model=list[AnnouncementOut], tags=["Campus Life"])
async def announcements() -> list[dict[str, str]]:
    return await cache.get_or_set("life:announcements", 900, lambda: fetch_official_list("announcements"))


@router.get("/life/news", response_model=list[AnnouncementOut], tags=["Campus Life"])
async def news() -> list[dict[str, str]]:
    return await cache.get_or_set("life:news", 900, lambda: fetch_official_list("news"))


@router.get("/life/calendar", tags=["Campus Life"])
def calendar() -> list[dict[str, str]]:
    return campus_calendar()


@router.get("/canteens/recommendations", response_model=list[CanteenItemOut], tags=["Canteens"])
def canteen_recommendations(
    db: Annotated[Session, Depends(get_db)],
    mode: str = Query(default="recommended", pattern="^(recommended|value|diet|night)$"),
) -> list[dict]:
    items = db.query(CanteenItem).all()
    if mode == "diet":
        items = [item for item in items if "减脂" in item.tags or "高蛋白" in item.tags]
    elif mode == "night":
        items = [item for item in items if "夜宵" in item.tags]
    rows = []
    for item in items:
        payload = CanteenItemOut.model_validate(item).model_dump()
        payload["value_score"] = round(item.rating / max(item.price, 1) * 10, 2)
        rows.append(payload)
    key = "value_score" if mode == "value" else "rating"
    return sorted(rows, key=lambda row: row[key] or 0, reverse=True)[:10]


@router.get("/express/stations", response_model=list[ExpressStationOut], tags=["Express"])
def express_stations(db: Annotated[Session, Depends(get_db)]) -> list[ExpressStation]:
    return db.query(ExpressStation).order_by(ExpressStation.provider).all()


@router.get("/classrooms", response_model=list[ClassroomOut], tags=["Classrooms"])
def classrooms(
    db: Annotated[Session, Depends(get_db)],
    status: str | None = Query(default=None),
    building: str | None = Query(default=None),
    min_capacity: int | None = Query(default=None, ge=1),
) -> list[Classroom]:
    query = db.query(Classroom).order_by(Classroom.building, Classroom.room)
    if status:
        query = query.filter(Classroom.status == status)
    if building:
        query = query.filter(Classroom.building == building)
    if min_capacity:
        query = query.filter(Classroom.capacity >= min_capacity)
    return query.all()


@router.post("/classrooms/{classroom_id}/favorite", response_model=ClassroomOut, tags=["Classrooms"])
def favorite_classroom(classroom_id: int, db: Annotated[Session, Depends(get_db)]) -> Classroom:
    item = db.get(Classroom, classroom_id)
    if not item:
        raise HTTPException(status_code=404, detail="Classroom not found")
    item.favorite_count += 1
    db.commit()
    db.refresh(item)
    return item


@router.post("/ai/chat", response_model=ChatResponse, tags=["DongshanGPT"])
async def chat(req: ChatRequest) -> dict:
    chunks = retrieve(req.message)
    return await chat_with_rag(req.message, req.history, chunks)


@router.get("/ai/knowledge", tags=["DongshanGPT"])
def knowledge(q: str = Query(default="东山校区")) -> list[dict[str, str]]:
    return [{"title": chunk.title, "source": chunk.source, "content": chunk.content} for chunk in retrieve(q)]


@router.get("/marketplace/items", response_model=list[MarketplaceItemOut], tags=["Marketplace"])
def marketplace_items(
    db: Annotated[Session, Depends(get_db)],
    q: str | None = None,
    category: str | None = None,
) -> list[MarketplaceItem]:
    query = db.query(MarketplaceItem).order_by(MarketplaceItem.favorite_count.desc())
    if q:
        query = query.filter(or_(MarketplaceItem.title.ilike(f"%{q}%"), MarketplaceItem.description.ilike(f"%{q}%")))
    if category:
        query = query.filter(MarketplaceItem.category == category)
    return query.all()


@router.post("/marketplace/items", response_model=MarketplaceItemOut, tags=["Marketplace"])
def create_marketplace_item(payload: MarketplaceItemIn, db: Annotated[Session, Depends(get_db)]) -> MarketplaceItem:
    item = MarketplaceItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.post("/marketplace/items/{item_id}/favorite", response_model=MarketplaceItemOut, tags=["Marketplace"])
def favorite_marketplace_item(item_id: int, db: Annotated[Session, Depends(get_db)]) -> MarketplaceItem:
    item = db.get(MarketplaceItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.favorite_count += 1
    db.commit()
    db.refresh(item)
    return item


@router.get("/errands", response_model=list[ErrandOut], tags=["Errands"])
def errands(db: Annotated[Session, Depends(get_db)], type: str | None = None) -> list[Errand]:
    query = db.query(Errand).order_by(Errand.reward.desc(), Errand.id.desc())
    if type:
        query = query.filter(Errand.type == type)
    return query.all()


@router.post("/errands", response_model=ErrandOut, tags=["Errands"])
def create_errand(payload: ErrandIn, db: Annotated[Session, Depends(get_db)]) -> Errand:
    item = Errand(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/analytics/overview", response_model=AnalyticsOut, tags=["Analytics"])
def analytics(db: Annotated[Session, Depends(get_db)]) -> dict:
    canteen_rows = db.query(CanteenItem.window, func.count(CanteenItem.id)).group_by(CanteenItem.window).all()
    classroom_rows = db.query(Classroom.building, func.sum(Classroom.favorite_count)).group_by(Classroom.building).all()
    building_rows = db.query(Building.type, func.count(Building.id)).group_by(Building.type).all()
    return {
        "canteen_heat": [{"name": name, "value": int(value) * 12} for name, value in canteen_rows],
        "classroom_heat": [{"name": name, "value": int(value or 0)} for name, value in classroom_rows],
        "building_visits": [{"name": name, "value": int(value) * 80} for name, value in building_rows],
        "user_activity": [
            {"name": "周一", "value": 420},
            {"name": "周二", "value": 510},
            {"name": "周三", "value": 580},
            {"name": "周四", "value": 620},
            {"name": "周五", "value": 760},
            {"name": "周六", "value": 690},
            {"name": "周日", "value": 540},
        ],
    }
