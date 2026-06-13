from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.entities import Building, CanteenItem, Classroom, Errand, ExpressStation, MarketplaceItem


CONFIRMED_ANCHORS = {"求真楼", "博闻楼", "崇理楼", "笃行楼", "积步体育馆", "求真广场", "曦园宿舍区"}


def data_dir() -> Path:
    candidates = [
        Path.cwd() / "database",
        Path.cwd().parent / "database",
        Path(__file__).resolve().parents[3] / "database",
        Path(__file__).resolve().parents[3].parent / "database",
    ]
    for candidate in candidates:
        if (candidate / "buildings.json").exists():
            return candidate
    raise FileNotFoundError("database/buildings.json not found")


def seed_buildings(db: Session) -> None:
    if db.query(func.count(Building.id)).scalar() > 0:
        return
    payload = json.loads((data_dir() / "buildings.json").read_text(encoding="utf-8"))
    db.add_all(
        Building(
            id=item["id"],
            name=item["name"],
            type=item["type"],
            lat=item["lat"],
            lng=item["lng"],
            description=item["description"],
            source="public-anchor" if item["name"] in CONFIRMED_ANCHORS else "demo",
        )
        for item in payload
    )


def seed_canteens(db: Session) -> None:
    if db.query(func.count(CanteenItem.id)).scalar() > 0:
        return
    rows = [
        ("东山学生餐厅", 1, "山西面食", "刀削面套餐", 9.5, 4.8, ["推荐", "性价比"]),
        ("东山学生餐厅", 1, "热卤盖饭", "土豆牛肉盖饭", 13.0, 4.6, ["推荐", "午餐"]),
        ("东山学生餐厅", 1, "清真风味", "孜然鸡肉拌饭", 15.0, 4.7, ["清真", "高蛋白"]),
        ("东山学生餐厅", 1, "轻食窗口", "鸡胸肉藜麦碗", 16.0, 4.5, ["减脂", "高蛋白"]),
        ("东山学生餐厅", 2, "小火锅", "番茄小火锅", 19.0, 4.4, ["晚餐", "热度高"]),
        ("东山学生餐厅", 2, "砂锅米线", "菌菇砂锅米线", 12.0, 4.5, ["性价比", "晚餐"]),
        ("东山学生餐厅", 2, "夜宵档", "鸡蛋灌饼", 6.5, 4.3, ["夜宵", "性价比"]),
        ("东山学生餐厅", 2, "夜宵档", "热汤馄饨", 8.0, 4.4, ["夜宵", "暖胃"]),
        ("东山学生餐厅", 3, "自选称重", "三菜一汤", 14.0, 4.2, ["自选", "均衡"]),
        ("东山学生餐厅", 3, "水果酸奶", "酸奶水果杯", 9.0, 4.6, ["减脂", "下午茶"]),
        ("学习咖啡角", 1, "咖啡轻食", "美式咖啡", 8.0, 4.5, ["咖啡", "学习"]),
        ("学习咖啡角", 1, "咖啡轻食", "全麦鸡蛋三明治", 11.0, 4.4, ["减脂", "早餐"]),
    ]
    db.add_all(CanteenItem(canteen=a, floor=b, window=c, dish=d, price=e, rating=f, tags=g) for a, b, c, d, e, f, g in rows)


def seed_classrooms(db: Session) -> None:
    if db.query(func.count(Classroom.id)).scalar() > 0:
        return
    statuses = ["free", "occupied", "reserved", "free", "free"]
    buildings = ["求真楼", "博闻楼", "崇理楼", "笃行楼"]
    rooms: list[Classroom] = []
    for b_idx, building in enumerate(buildings):
        for idx, room in enumerate(["101", "104", "203", "206", "305", "312", "409", "501"]):
            rooms.append(
                Classroom(
                    building=building,
                    room=room,
                    capacity=48 + (idx % 4) * 24,
                    status=statuses[(idx + b_idx) % len(statuses)],
                    features=["多媒体", "空调"] + (["研讨白板"] if idx in {2, 5} else []),
                    favorite_count=(idx + 1) * (b_idx + 2),
                )
            )
    db.add_all(rooms)


def seed_express(db: Session) -> None:
    if db.query(func.count(ExpressStation.id)).scalar() > 0:
        return
    db.add_all(
        [
            ExpressStation(provider="菜鸟", name="菜鸟驿站东山点", location="曦园宿舍区东侧", opening_hours="09:00-21:30", reminder_minutes=45),
            ExpressStation(provider="京东", name="京东快递东山点", location="快递服务区中部", opening_hours="10:00-20:30", reminder_minutes=30),
            ExpressStation(provider="顺丰", name="顺丰校园服务点", location="快递服务区南侧", opening_hours="09:30-20:00", reminder_minutes=30),
        ]
    )


def seed_marketplace(db: Session) -> None:
    if db.query(func.count(MarketplaceItem.id)).scalar() > 0:
        return
    db.add_all(
        [
            MarketplaceItem(title="高等数学同济版教材", category="教材", price=18, seller="研一李同学", description="书况良好，适合期末复习。", favorite_count=12),
            MarketplaceItem(title="管理科学与工程考研资料包", category="考研资料", price=68, seller="上岸学姐", description="含运筹学、管理学笔记和真题整理。", favorite_count=35),
            MarketplaceItem(title="二手显示器 24 寸", category="数码产品", price=260, seller="东山数码社", description="宿舍学习外接屏，支持 HDMI。", favorite_count=18),
            MarketplaceItem(title="校园通勤自行车", category="自行车", price=120, seller="曦园3号楼同学", description="适合东山校区短距离通勤。", favorite_count=22),
        ]
    )


def seed_errands(db: Session) -> None:
    if db.query(func.count(Errand.id)).scalar() > 0:
        return
    db.add_all(
        [
            Errand(title="帮取菜鸟快递到曦园2号楼", type="代取快递", reward=3, pickup="菜鸟驿站东山点", dropoff="曦园2号公寓"),
            Errand(title="晚自习后带一份热汤馄饨", type="代买饭", reward=4, pickup="东山学生餐厅夜宵档", dropoff="求真楼305"),
            Errand(title="周五下午到南中环拼车", type="校园拼车", reward=0, pickup="东门访客停车区", dropoff="南中环商圈"),
            Errand(title="迎新志愿服务台临时协助", type="校园兼职", reward=50, pickup="南门", dropoff="迎新志愿服务台"),
        ]
    )


def seed_all(db: Session) -> None:
    seed_buildings(db)
    seed_canteens(db)
    seed_classrooms(db)
    seed_express(db)
    seed_marketplace(db)
    seed_errands(db)
    db.commit()
