from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.pdfmetrics import registerFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "dongshan_survival_guide.pdf"


def build_pdf() -> None:
    registerFont(UnicodeCIDFont("STSong-Light"))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    base = ParagraphStyle(
        "DongshanBase",
        parent=styles["Normal"],
        fontName="STSong-Light",
        fontSize=10.5,
        leading=17,
        textColor=colors.HexColor("#233447"),
        spaceAfter=7,
    )
    title = ParagraphStyle(
        "DongshanTitle",
        parent=base,
        fontSize=22,
        leading=30,
        textColor=colors.HexColor("#12665f"),
        alignment=1,
        spaceAfter=14,
    )
    heading = ParagraphStyle(
        "DongshanHeading",
        parent=base,
        fontSize=14,
        leading=20,
        textColor=colors.HexColor("#12665f"),
        spaceBefore=9,
        spaceAfter=7,
    )
    small = ParagraphStyle("DongshanSmall", parent=base, fontSize=9, leading=14, textColor=colors.HexColor("#536171"))

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="东山校区生存手册",
    )

    story = [
        Paragraph("东山校区生存手册", title),
        Paragraph("Shanxi University Dongshan Life OS 新生版", small),
        Spacer(1, 8),
    ]

    quick_table = Table(
        [
            ["场景", "建议"],
            ["到校", "先到南门或东门迎新志愿服务台，再按学院指引报到"],
            ["入住", "领取钥匙后检查水电、门锁、网络、洗衣与热水服务"],
            ["学习", "用空教室系统筛选求真楼、博闻楼、崇理楼、笃行楼"],
            ["生活", "先熟悉食堂、超市、快递站、医务点和打印点位置"],
        ],
        colWidths=[32 * mm, 122 * mm],
    )
    quick_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "STSong-Light"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeeea")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#12665f")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#b8c7c4")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(quick_table)
    story.append(Spacer(1, 10))

    sections = [
        ("1. 报到流程", "准备身份证、录取通知书、报到二维码或学校要求的电子材料。完成身份核验后，前往学生事务服务中心领取校园卡、宿舍信息、床位信息和新生资料袋。"),
        ("2. 宿舍入住", "入住后先检查门锁、床板、桌椅、水电、网络接口和洗衣/热水服务。发现问题及时拍照并在宿舍报修渠道登记。"),
        ("3. 校园卡办理", "校园卡可用于食堂消费、门禁和身份认证。首次领卡后建议尽快完成绑定和充值。丢失后先挂失，再到校园卡服务点补办。"),
        ("4. 网络办理", "新生可在校园网络服务点或学校线上渠道办理校园网账号。开学周办理人数较多，建议错峰处理。"),
        ("5. 学习与自习", "求真楼、博闻楼、崇理楼、笃行楼可作为课程和自习核心区域。考研同学建议收藏固定自习室，并保持每周复盘。"),
        ("6. 食堂与生活", "食堂推荐系统支持推荐菜、性价比排行、减脂餐和夜宵推荐。快递助手支持菜鸟、京东、顺丰点位与取件提醒。"),
        ("7. 常见问题", "找不到教学楼时，在 Life OS 校园地图搜索楼名并使用路线规划。报到材料不齐时，先到迎新志愿服务台说明情况，再按学院老师指引补交。"),
    ]
    for heading_text, body in sections:
        story.append(Paragraph(heading_text, heading))
        story.append(Paragraph(body, base))

    story.append(Spacer(1, 8))
    story.append(Paragraph("提示：本手册为产品演示版，关键事务请以学校和学院正式通知为准。", small))
    doc.build(story)


if __name__ == "__main__":
    build_pdf()
