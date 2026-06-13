from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BuildingOut(BaseModel):
    id: str
    name: str
    type: str
    lat: float
    lng: float
    description: str
    source: str

    model_config = ConfigDict(from_attributes=True)


class RouteOut(BaseModel):
    origin: BuildingOut
    destination: BuildingOut
    distance_meters: int
    eta_minutes: int
    steps: list[str]
    path: list[dict[str, float]]


class WeatherOut(BaseModel):
    city: str = "太原"
    temperature: float
    wind_speed: float
    summary: str
    source: str


class AnnouncementOut(BaseModel):
    title: str
    date: str
    url: str
    source: str


class CanteenItemOut(BaseModel):
    id: int
    canteen: str
    floor: int
    window: str
    dish: str
    price: float
    rating: float
    tags: list[str]
    value_score: float | None = None

    model_config = ConfigDict(from_attributes=True)


class ClassroomOut(BaseModel):
    id: int
    building: str
    room: str
    capacity: int
    status: str
    features: list[str]
    favorite_count: int

    model_config = ConfigDict(from_attributes=True)


class ExpressStationOut(BaseModel):
    id: int
    provider: str
    name: str
    location: str
    opening_hours: str
    reminder_minutes: int

    model_config = ConfigDict(from_attributes=True)


class MarketplaceItemIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    category: Literal["教材", "考研资料", "数码产品", "自行车"]
    price: float = Field(ge=0)
    seller: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=4, max_length=1000)


class MarketplaceItemOut(MarketplaceItemIn):
    id: int
    favorite_count: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class ErrandIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    type: Literal["代取快递", "代买饭", "校园拼车", "校园兼职"]
    reward: float = Field(ge=0)
    pickup: str
    dropoff: str


class ErrandOut(ErrandIn):
    id: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[dict[str, str]] = Field(default_factory=list)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    provider: str


class AnalyticsOut(BaseModel):
    canteen_heat: list[dict[str, int | str]]
    classroom_heat: list[dict[str, int | str]]
    building_visits: list[dict[str, int | str]]
    user_activity: list[dict[str, int | str]]
