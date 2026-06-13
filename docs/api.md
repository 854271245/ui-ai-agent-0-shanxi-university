# API Overview

FastAPI automatically exposes OpenAPI documentation at `/docs`.

| Module | Method | Path | Description |
| --- | --- | --- | --- |
| System | GET | `/health` | Service health |
| Campus Map | GET | `/api/buildings` | Search and filter campus buildings/POIs |
| Campus Map | GET | `/api/map/route` | Route planning between two building IDs |
| Campus Life | GET | `/api/life/weather` | Taiyuan weather with offline fallback |
| Campus Life | GET | `/api/life/announcements` | Official announcement aggregation with cache |
| Campus Life | GET | `/api/life/news` | Official news aggregation with cache |
| Campus Life | GET | `/api/life/calendar` | Campus calendar demo data |
| Canteens | GET | `/api/canteens/recommendations` | Recommended, value, diet and night snack modes |
| Express | GET | `/api/express/stations` | Cainiao, JD and SF station data |
| Classrooms | GET | `/api/classrooms` | Empty classrooms and study rooms |
| Classrooms | POST | `/api/classrooms/{id}/favorite` | Favorite a classroom |
| DongshanGPT | POST | `/api/ai/chat` | RAG-backed campus assistant |
| DongshanGPT | GET | `/api/ai/knowledge` | Inspect retrieved knowledge chunks |
| Marketplace | GET | `/api/marketplace/items` | Search and category filter |
| Marketplace | POST | `/api/marketplace/items` | Publish second-hand item |
| Marketplace | POST | `/api/marketplace/items/{id}/favorite` | Favorite second-hand item |
| Errands | GET | `/api/errands` | List runner tasks |
| Errands | POST | `/api/errands` | Publish runner task |
| Analytics | GET | `/api/analytics/overview` | Dashboard data for ECharts |

Example:

```bash
curl "http://localhost:8000/api/map/route?from_id=b-qz&to_id=b-jb-gym"
```

