from __future__ import annotations

import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeChunk:
    title: str
    source: str
    content: str


KNOWLEDGE_BASE = [
    KnowledgeChunk(
        title="东山校区基础信息",
        source="校园介绍",
        content="山西大学东山校区位于太原市小店区南中环东街63号。公开展示建筑包括求真楼、博闻楼、崇理楼、笃行楼、积步体育馆、求真广场等。",
    ),
    KnowledgeChunk(
        title="新生报到流程",
        source="新生常见问题",
        content="建议新生先到南门或东门迎新志愿服务台核验身份，再前往学生事务服务中心完成报到、校园卡、宿舍入住和网络办理。",
    ),
    KnowledgeChunk(
        title="校园卡办理",
        source="校园服务",
        content="校园卡用于食堂消费、门禁和身份认证。若遗失，应先在校园卡服务点挂失，再按流程补办。",
    ),
    KnowledgeChunk(
        title="宿舍入住",
        source="校园服务",
        content="曦园宿舍区是演示系统的主要生活区锚点。入住时建议先领取钥匙和床位信息，再检查水电、网络、洗衣和热水点。",
    ),
    KnowledgeChunk(
        title="食堂推荐",
        source="校园生活",
        content="食堂推荐支持推荐菜、性价比排行、减脂餐和夜宵推荐。系统会综合价格、评分、标签和用餐时间给出排序。",
    ),
    KnowledgeChunk(
        title="空教室查询",
        source="学习服务",
        content="空教室系统支持按楼宇、容量、状态和多媒体设备筛选，也可收藏常用教室以便快速查看。",
    ),
    KnowledgeChunk(
        title="考研规划",
        source="学习建议",
        content="考研规划建议按目标院校、专业课、英语、政治和数学或业务课拆解，每周复盘时间投入和错题。管理科学与工程方向可加强数据分析、运筹优化和项目管理基础。",
    ),
    KnowledgeChunk(
        title="校园导航",
        source="校园地图",
        content="校园导航支持建筑、宿舍、教室、食堂和快递站定位。雨雪天气可优先选择教学连廊和照明更好的主干步道。",
    ),
]


def tokenize(text: str) -> list[str]:
    normalized = re.sub(r"\s+", "", text.lower())
    words = re.findall(r"[a-z0-9]+", normalized)
    chars = [normalized[i : i + 2] for i in range(max(0, len(normalized) - 1))]
    return words + chars


def score(query: str, content: str) -> float:
    q_tokens = tokenize(query)
    c_tokens = tokenize(content)
    if not q_tokens or not c_tokens:
        return 0
    c_freq = {token: c_tokens.count(token) for token in set(c_tokens)}
    overlap = sum(c_freq.get(token, 0) for token in q_tokens)
    return overlap / math.sqrt(len(c_tokens))


def retrieve(query: str, limit: int = 4) -> list[KnowledgeChunk]:
    ranked = sorted(KNOWLEDGE_BASE, key=lambda chunk: score(query, chunk.title + chunk.content), reverse=True)
    return [chunk for chunk in ranked[:limit] if score(query, chunk.title + chunk.content) > 0] or ranked[:2]


def fallback_answer(message: str, chunks: list[KnowledgeChunk]) -> str:
    facts = "\n".join(f"- {chunk.title}: {chunk.content}" for chunk in chunks)
    return (
        "我是 DongshanGPT。当前没有配置外部大模型 Key，因此使用本地 RAG 知识库回答。\n\n"
        f"针对你的问题“{message}”，我建议先参考这些信息：\n{facts}\n\n"
        "如果你要落地执行，可以在平台中继续使用校园地图、空教室、食堂推荐或跑腿模块完成下一步。"
    )
