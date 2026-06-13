import re
from datetime import date

import httpx


OFFICIAL_NEWS_URL = "https://www.sxu.edu.cn/xwzx/index.htm"
OFFICIAL_NOTICE_URL = "https://www.sxu.edu.cn/tzgg/index.htm"


async def fetch_weather() -> dict[str, float | str]:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=37.79&longitude=112.65&current=temperature_2m,wind_speed_10m&timezone=Asia%2FShanghai"
    )
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            current = resp.json()["current"]
            temperature = float(current["temperature_2m"])
            wind_speed = float(current["wind_speed_10m"])
            summary = "适合通勤与户外活动" if wind_speed < 24 else "风力偏大，建议减少户外久留"
            return {
                "city": "太原",
                "temperature": temperature,
                "wind_speed": wind_speed,
                "summary": summary,
                "source": "Open-Meteo",
            }
    except Exception:
        return {
            "city": "太原",
            "temperature": 22.0,
            "wind_speed": 8.0,
            "summary": "离线演示天气：早晚温差明显，出门带水，晚自习后注意保暖。",
            "source": "offline-demo",
        }


async def fetch_official_list(kind: str) -> list[dict[str, str]]:
    url = OFFICIAL_NOTICE_URL if kind == "announcements" else OFFICIAL_NEWS_URL
    fallback_title = "山西大学东山校区智慧生活平台演示公告" if kind == "announcements" else "山西大学校园新闻聚合演示"
    try:
        async with httpx.AsyncClient(timeout=6, follow_redirects=True) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            html = resp.text
        matches = re.findall(r'<a[^>]+href="([^"]+)"[^>]*title="([^"]+)"', html)
        items: list[dict[str, str]] = []
        for href, title in matches[:8]:
            full_url = href if href.startswith("http") else url.rsplit("/", 1)[0] + "/" + href
            items.append({"title": re.sub(r"\s+", " ", title).strip(), "date": str(date.today()), "url": full_url, "source": "sxu.edu.cn"})
        if items:
            return items
    except Exception:
        pass
    return [
        {"title": fallback_title, "date": str(date.today()), "url": url, "source": "offline-demo"},
        {"title": "东山校区生活服务数据正在同步，当前展示为产品样例", "date": str(date.today()), "url": url, "source": "offline-demo"},
    ]


def campus_calendar() -> list[dict[str, str]]:
    return [
        {"date": "2026-06-01", "title": "夏季学期课程与自习热度监测", "type": "教学"},
        {"date": "2026-06-10", "title": "四六级/期末复习周提醒", "type": "学习"},
        {"date": "2026-06-20", "title": "毕业季校园服务加开窗口", "type": "服务"},
        {"date": "2026-09-05", "title": "东山校区迎新报到", "type": "迎新"},
    ]
