# -*- coding: utf-8 -*-
"""
地图视图模块：按真实经纬度、等比例把中国澳门轮廓与景点画在内嵌 SVG 上。

设计要点：
- 完全离线、零依赖；海岸线用真实经纬度近似，按「每公里像素数」等比例投影，
  可清楚辨认澳门半岛、氹仔、路氹、路环四部分及邻近珠海；
- 鼠标移到景点圆点上即时显示该地点名称（SVG 内嵌 hover 标签，不依赖 JS）；
- 点击圆点在新窗口打开 OpenStreetMap 对应坐标的真实底图；
- 行程中的景点用高亮色与序号标出，与双景点路线 / 多日行程 / 紧急替换联动。
"""

import math
from typing import Any, Dict, List, Optional, Set, Tuple

from utils import i18n

# 投影范围（真实经纬度）
LAT_MIN, LAT_MAX = 22.119, 22.215
LNG_MIN, LNG_MAX = 113.530, 113.568
WIDTH, HEIGHT = 460, 720
PAD_X, PAD_Y = 30, 30

# 等比例投影：纬度每度约 110.57 km，经度每度约 111.32×cos(纬度) km
KM_PER_LAT = 110.57
KM_PER_LNG = 111.32 * math.cos(math.radians(22.16))
SCALE = 60.0  # 每公里像素数
INNER_W, INNER_H = WIDTH - 2 * PAD_X, HEIGHT - 2 * PAD_Y
MAP_W = (LNG_MAX - LNG_MIN) * KM_PER_LNG * SCALE
MAP_H = (LAT_MAX - LAT_MIN) * KM_PER_LAT * SCALE
OFFSET_X, OFFSET_Y = (INNER_W - MAP_W) / 2, (INNER_H - MAP_H) / 2

ZONE_COLORS = {
    "historic": "#1f7a6b",
    "taipa": "#c1663f",
    "cotai": "#7a5aa0",
    "coloane": "#2b6e8f",
}

# 海岸线近似坐标（经纬度，按顺序连成多边形），可画出可辨认的澳门轮廓
COASTLINES: Dict[str, List[Tuple[float, float]]] = {
    "peninsula": [
        (22.213, 113.540), (22.213, 113.548), (22.209, 113.554),
        (22.204, 113.558), (22.198, 113.559), (22.193, 113.556),
        (22.190, 113.549), (22.189, 113.542), (22.192, 113.536),
        (22.198, 113.534), (22.205, 113.534), (22.210, 113.536),
    ],
    "taipa": [
        (22.163, 113.550), (22.163, 113.556), (22.160, 113.560),
        (22.156, 113.560), (22.152, 113.557), (22.151, 113.552),
        (22.154, 113.548), (22.159, 113.547),
    ],
    "cotai": [
        (22.151, 113.552), (22.152, 113.560), (22.150, 113.568),
        (22.146, 113.568), (22.142, 113.560), (22.141, 113.552),
        (22.145, 113.548), (22.149, 113.549),
    ],
    "coloane": [
        (22.140, 113.549), (22.139, 113.557), (22.135, 113.562),
        (22.130, 113.564), (22.125, 113.560), (22.122, 113.555),
        (22.121, 113.550), (22.124, 113.545), (22.130, 113.543),
        (22.136, 113.545),
    ],
}

# 邻近珠海陆地（非澳门），仅作地理参照
NEIGHBOR_LAND: List[List[Tuple[float, float]]] = [
    [(22.216, 113.530), (22.216, 113.546), (22.211, 113.539),
     (22.202, 113.531), (22.216, 113.530)],
    [(22.137, 113.530), (22.122, 113.534), (22.119, 113.545),
     (22.124, 113.542), (22.133, 113.535), (22.137, 113.530)],
]

# 区域名在地图上的落点
REGION_ANCHORS = {
    "historic": (22.203, 113.542),
    "taipa": (22.157, 113.554),
    "cotai": (22.146, 113.560),
    "coloane": (22.130, 113.553),
}
REGION_NAMES = {
    "historic": ("澳门半岛", "澳門半島", "Peninsula"),
    "taipa": ("氹仔", "氹仔", "Taipa"),
    "cotai": ("路氹", "路氹", "Cotai"),
    "coloane": ("路环", "路環", "Coloane"),
}


def project(lat: float, lng: float) -> Tuple[float, float]:
    """等比例投影：经纬度分别按实际公里数换算，澳门形状不会被拉伸变形。"""
    x = PAD_X + OFFSET_X + (lng - LNG_MIN) * KM_PER_LNG * SCALE
    y = PAD_Y + OFFSET_Y + (LAT_MAX - lat) * KM_PER_LAT * SCALE
    return round(x, 1), round(y, 1)


def osm_url(spot: Dict[str, Any]) -> str:
    lat, lng = spot.get("lat"), spot.get("lng")
    if lat is None or lng is None:
        return "https://www.openstreetmap.org/search?query=Macao"
    return f"https://www.openstreetmap.org/?mlat={lat}&mlon={lng}#map=17/{lat}/{lng}"


def _esc(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _label_width(text: str) -> int:
    cjk = sum(1 for ch in text if ord(ch) > 127)
    return int(max(36, cjk * 11 + (len(text) - cjk) * 6 + 14))


def _polygon(points: List[Tuple[float, float]], fill: str, stroke: str,
             opacity: float = 1.0, width: float = 1.0) -> str:
    pts = " ".join(
        f"{project(lat, lng)[0]},{project(lat, lng)[1]}" for lat, lng in points
    )
    return (
        f'<polygon points="{pts}" fill="{fill}" fill-opacity="{opacity}" '
        f'stroke="{stroke}" stroke-width="{width}"/>'
    )


def _base_map(code: str) -> str:
    """水域、邻近陆地、澳门海岸线、区域名与指北针。"""
    parts: List[str] = [
        f'<rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="#dcecf0"/>',
    ]
    for land in NEIGHBOR_LAND:
        parts.append(_polygon(land, "#d8ddd8", "#b9c2bd", 0.9, 0.8))
    for key, color in (
        ("peninsula", "#1f7a6b"),
        ("taipa", "#c1663f"),
        ("cotai", "#7a5aa0"),
        ("coloane", "#2b6e8f"),
    ):
        parts.append(_polygon(COASTLINES[key], "#f4f1e3", color, 1.0, 1.6))

    zone_of = {"peninsula": "historic", "taipa": "taipa",
               "cotai": "cotai", "coloane": "coloane"}
    for key, zone in zone_of.items():
        lat, lng = REGION_ANCHORS[zone]
        x, y = project(lat, lng)
        zh, tw, en = REGION_NAMES[zone]
        text = {"zh": zh, "tw": tw, "en": en}[code]
        parts.append(
            f'<text x="{x}" y="{y}" font-size="12" font-weight="500" '
            f'text-anchor="middle" fill="{ZONE_COLORS[zone]}" '
            f'opacity="0.85">{_esc(text)}</text>'
        )
    parts.append(
        '<g transform="translate(410,60)">'
        '<path d="M0,-16 L5,6 L0,1 L-5,6 Z" fill="#145c52"/>'
        '<text x="0" y="20" font-size="11" text-anchor="middle" fill="#145c52">N</text>'
        '</g>'
    )
    return "".join(parts)


HOVER_STYLE = (
    "<style>"
    ".mv-marker .mv-tip{display:none;pointer-events:none}"
    ".mv-marker:hover .mv-tip{display:block}"
    "</style>"
)


def build_svg(
    spots: List[Dict[str, Any]],
    lang: str = i18n.DEFAULT_LANG,
    highlight_ids: Optional[Set[str]] = None,
    order: Optional[List[str]] = None,
) -> str:
    """生成景点分布 SVG：真实轮廓 + 悬停只显示名称的标记。"""
    code = i18n.normalize_lang(lang)
    highlight = highlight_ids or set()
    order_index = {sid: idx + 1 for idx, sid in enumerate(order or [])}

    svg: List[str] = [
        f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" width="100%" '
        f'style="border:1px solid #cfe0d8;border-radius:12px" '
        f'role="img" aria-label="{_esc(i18n.t("map_title", code))}">',
        HOVER_STYLE,
        _base_map(code),
    ]

    for spot in spots:
        lat, lng = spot.get("lat"), spot.get("lng")
        if lat is None or lng is None:
            continue
        x, y = project(lat, lng)
        color = ZONE_COLORS.get(spot.get("zone"), "#555")
        is_hl = spot["id"] in highlight
        radius = 7 if is_hl else 4.5
        name = i18n.spot_name(spot, code)
        width = _label_width(name)
        tip_y = y - 14 if y > 40 else y + 24
        svg.append(
            f'<g class="mv-marker">'
            f'<a href="{osm_url(spot)}" target="_blank" rel="noopener">'
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" '
            f'fill-opacity="{0.95 if is_hl else 0.8}" '
            f'stroke="{"#8a4a26" if is_hl else "#fff"}" '
            f'stroke-width="{2 if is_hl else 1}">'
            f'<title>{_esc(name)}</title></circle></a>'
            f'<g class="mv-tip" transform="translate({x},{tip_y})">'
            f'<rect x="{-width / 2:.1f}" y="-15" width="{width}" height="18" rx="5" '
            f'fill="#145c52" fill-opacity="0.95"/>'
            f'<text x="0" y="-2" font-size="11" fill="#ffffff" '
            f'text-anchor="middle">{_esc(name)}</text></g>'
        )
        if spot["id"] in order_index:
            svg.append(
                f'<text x="{x}" y="{y-10}" font-size="10" font-weight="500" '
                f'text-anchor="middle" fill="#8a4a26">{order_index[spot["id"]]}</text>'
            )
        svg.append("</g>")

    svg.append("</svg>")
    return "".join(svg)


def build_map_html(
    spots: List[Dict[str, Any]],
    lang: str = i18n.DEFAULT_LANG,
    highlight_ids: Optional[Set[str]] = None,
    order: Optional[List[str]] = None,
    itinerary: Optional[Dict[str, Any]] = None,
) -> str:
    """生成可直接嵌入 Streamlit 组件 / 独立页面的完整 HTML 片段。"""
    code = i18n.normalize_lang(lang)
    svg = build_svg(spots, code, highlight_ids, order)
    title = _esc(i18n.t("map_title", code))
    caption = _esc(i18n.t("map_caption", code))
    hint = _esc(i18n.t("map_offline_hint", code))
    btn = _esc(i18n.t("map_online", code))

    detail = ""
    if itinerary and itinerary.get("ok"):
        rows = []
        for day in itinerary["days"]:
            for item in day["items"]:
                spot = next((s for s in spots if s["id"] == item.get("spot_id")), None)
                if not spot:
                    continue
                rows.append(
                    f'<div style="padding:6px 0;border-bottom:1px dashed #e4dcc9;font-size:12px">'
                    f'<b>{_esc(item["time"])} {_esc(item["name"])}</b><br>'
                    f'{_esc(i18n.t("map_open_hours", code))}: {_esc(i18n.spot_open_hours(spot, code))}<br>'
                    f'{_esc(i18n.t("map_ticket", code))}: {_esc(i18n.spot_ticket(spot, code))}'
                    f'</div>'
                )
        detail = (
            f'<div style="margin-top:10px;max-height:260px;overflow:auto">{"".join(rows)}</div>'
        )

    return (
        f'<div style="font-family:-apple-system,BlinkMacSystemFont,Segoe UI,PingFang SC,Microsoft YaHei,sans-serif;color:#2b3a36">'
        f'<div style="font-size:15px;font-weight:600;color:#145c52">{title}</div>'
        f'<div style="font-size:12px;color:#6d7f78;margin:4px 0 8px">{caption}</div>'
        f'<div style="max-width:460px;margin:0 auto">{svg}</div>'
        f'<div style="font-size:11px;color:#8a7a63;margin-top:6px">{hint} '
        f'· <a href="https://www.openstreetmap.org/?mlat=22.19&mlon=113.54#map=12/22.19/113.54" '
        f'target="_blank" rel="noopener" style="color:#2b6e8f">{btn} →</a></div>'
        f'{detail}'
        f'</div>'
    )
