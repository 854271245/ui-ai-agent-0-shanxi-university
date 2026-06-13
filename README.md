# Shanxi University Dongshan Life OS

山西大学东山校区智慧生活平台，面向本科生、研究生、新生与校园工作人员。项目包含校园地图、生活助手、食堂推荐、快递助手、空教室、DongshanGPT RAG 校园助手、新生手册、二手市场、校园跑腿和管理分析 Dashboard。

## Tech Stack

- Frontend: Next.js 15, TypeScript, TailwindCSS, Shadcn-style UI components, ECharts
- Backend: FastAPI, SQLAlchemy, Pydantic
- Database: PostgreSQL
- Cache: Redis
- Deployment: Docker Compose
- AI: OpenAI / Claude / Gemini compatible chat APIs, with local RAG fallback

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: http://localhost:13000
- Backend API: http://localhost:18000
- API docs: http://localhost:18000/docs

The backend creates tables and seeds demo data automatically on startup. You can also run:

```bash
cd backend
python ../seed.py
```

## Data Notes

`database/buildings.json` includes more than 50 campus POI records. Publicly confirmed anchors include 山西大学东山校区地址（太原市小店区南中环东街63号） and公开展示/报道中出现的求真楼、积步体育馆、求真广场等；教室、宿舍、服务点、窗口热度等为产品演示用模拟数据。

Reference sources used while preparing seed anchors:

- [山西大学招生就业处联系方式](https://job.sxu.edu.cn/lxwm/index.htm)
- [山西大学东山校区页面](https://ds.sxu.edu.cn/dsdt/index.htm)
- [山西大学体育学院东山校区场馆简介](https://tyy.sxu.edu.cn/xygk/cgzs/7313f2d933cf4e099586c2229849808b.htm)
- [山西大学基建处东山校区概况](https://jjc.sxu.edu.cn/xyjs/dsxq/index.htm)

## Generated Artifacts

- `database/buildings.json`: campus building and POI seed data
- `docs/development.md`: development guide
- `docs/deployment.md`: deployment guide
- `docs/api.md`: API overview
- `docs/freshman_survival_guide.md`: source version of the freshman guide
- `output/pdf/dongshan_survival_guide.pdf`: generated PDF
- `business_plan.md`: commercialization plan and revenue model
