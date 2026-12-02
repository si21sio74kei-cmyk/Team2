# -*- coding: utf-8 -*-
"""
路线规划模块：完全基于本地 JSON 资料库，计算两个景点之间的
「步行 + 巴士」最短时间路线，并生成三语文字说明。

不依赖网络、不依赖任何第三方库；无 API Key 时同样可用。
"""

import copy
import heapq
import json
import os
import random
from typing import Any, Dict, List, Optional, Tuple

try:  # 兼容 `python src/streamlit_app.py` 与 `python src/utils/planner.py` 两种运行方式
    from utils import i18n
except ImportError:  # pragma: no cover - 取决于调用方式
    import i18n  # type: ignore

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)


def _load_json(filename: str) -> Dict[str, Any]:
    with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as handle:
        return json.load(handle)


class RoutePlanner:
    """把景点网络建模成图，用 Dijkstra 求最短通行时间路线。"""

    def __init__(
        self,
        spots_data: Optional[Dict[str, Any]] = None,
        bus_data: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.spots_data = spots_data if spots_data is not None else _load_json("spots.json")
        self.bus_data = bus_data if bus_data is not None else _load_json("bus.json")
        self.spots: Dict[str, Dict[str, Any]] = {
            spot["id"]: spot for spot in self.spots_data.get("spots", [])
        }
        self.bus_lines: Dict[str, Dict[str, Any]] = {
            line["id"]: line for line in self.bus_data.get("bus_lines", [])
        }
        self.wait_minutes = int(
            self.bus_data.get("config", {}).get("bus_wait_minutes", 6)
        )
        self.graph = self._build_graph()

    # ------------------------------------------------------------------
    # 图构建
    # ------------------------------------------------------------------
    def _build_graph(self) -> Dict[str, List[Dict[str, Any]]]:
        graph: Dict[str, List[Dict[str, Any]]] = {sid: [] for sid in self.spots}

        # 步行连接（双向）
        for link in self.bus_data.get("walk_links", []):
            a, b = link["a"], link["b"]
            minutes = int(link["minutes"])
            if a not in graph or b not in graph:
                continue
            graph[a].append(
                {
                    "to": b,
                    "mode": "walk",
                    "minutes": minutes,
                    "line_id": None,
                    "desc": link,
                    "from_id": a,
                }
            )
            graph[b].append(
                {
                    "to": a,
                    "mode": "walk",
                    "minutes": minutes,
                    "line_id": None,
                    "desc": link,
                    "from_id": b,
                }
            )

        # 巴士连接：同一线路相邻站点之间双向通行
        for line in self.bus_data.get("bus_lines", []):
            stops = line.get("stops", [])
            minutes = line.get("minutes", [])
            for index in range(len(stops) - 1):
                ride = int(minutes[index]) if index < len(minutes) else 5
                frm, to = stops[index], stops[index + 1]
                if frm not in graph or to not in graph:
                    continue
                graph[frm].append(
                    {
                        "to": to,
                        "mode": "bus",
                        "minutes": ride,
                        "line_id": line["id"],
                        "from_index": index,
                        "to_index": index + 1,
                    }
                )
                graph[to].append(
                    {
                        "to": frm,
                        "mode": "bus",
                        "minutes": ride,
                        "line_id": line["id"],
                        "from_index": index + 1,
                        "to_index": index,
                    }
                )
        return graph

    # ------------------------------------------------------------------
    # 最短路径：状态 = (当前景点, 上次所乘线路)
    # 换乘/首次上车才计入候车时间，从而得到真实的总时长。
    # ------------------------------------------------------------------
    def _shortest_path(
        self, origin: str, destination: str
    ) -> Optional[Tuple[List[str], List[Dict[str, Any]], int]]:
        infinity = float("inf")
        start = (origin, None)
        dist: Dict[Tuple[str, Optional[str]], float] = {start: 0}
        prev: Dict[Tuple[str, Optional[str]], Tuple[Tuple[str, Optional[str]], Dict[str, Any]]] = {}
        # 用自增序号作为 tie-breaker，避免 last_line 为 None 与 str 时无法比较
        heap: List[Tuple[float, int, str, Optional[str]]] = [(0, 0, origin, None)]
        counter = 1
        visited = set()

        while heap:
            cost, _, node, last_line = heapq.heappop(heap)
            state = (node, last_line)
            if state in visited:
                continue
            visited.add(state)

            for edge in self.graph.get(node, []):
                if edge["mode"] == "bus":
                    extra = 0 if edge["line_id"] == last_line else self.wait_minutes
                    next_line = edge["line_id"]
                else:
                    extra = 0
                    next_line = None
                new_cost = cost + edge["minutes"] + extra
                next_state = (edge["to"], next_line)
                if new_cost < dist.get(next_state, infinity):
                    dist[next_state] = new_cost
                    prev[next_state] = (state, edge)
                    heapq.heappush(heap, (new_cost, counter, edge["to"], next_line))
                    counter += 1

        candidates = [
            (cost, state) for state, cost in dist.items() if state[0] == destination
        ]
        if not candidates:
            return None
        best_cost, best_state = min(candidates, key=lambda item: item[0])

        nodes = [destination]
        edges: List[Dict[str, Any]] = []
        cursor = best_state
        while cursor != start:
            previous_state, edge = prev[cursor]
            edges.append(edge)
            nodes.append(previous_state[0])
            cursor = previous_state
        nodes.reverse()
        edges.reverse()
        return nodes, edges, int(best_cost)

    # ------------------------------------------------------------------
    # 文案生成
    # ------------------------------------------------------------------
    def _walk_description(self, edge: Dict[str, Any], lang: str) -> str:
        link = edge["desc"]
        if edge["from_id"] == link.get("a"):
            return i18n.localize(link, "desc", lang)
        frm = i18n.spot_name(self.spots[edge["from_id"]], lang)
        to = i18n.spot_name(self.spots[edge["to"]], lang)
        return i18n.t(
            "walk_reverse", lang, frm=frm, to=to, minutes=edge["minutes"]
        )

    def _build_steps(
        self, nodes: List[str], edges: List[Dict[str, Any]], lang: str
    ) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
        steps: List[Dict[str, Any]] = []
        walk_minutes = 0
        bus_minutes = 0
        wait_minutes = 0
        bus_segments = 0
        index = 0

        while index < len(edges):
            edge = edges[index]
            if edge["mode"] == "walk":
                steps.append(
                    {
                        "kind": "walk",
                        "minutes": edge["minutes"],
                        "text": self._walk_description(edge, lang),
                    }
                )
                walk_minutes += edge["minutes"]
                index += 1
                continue

            line_id = edge["line_id"]
            # 合并同线连续乘车段
            end = index
            ride_minutes = 0
            stop_count = 0
            while (
                end < len(edges)
                and edges[end]["mode"] == "bus"
                and edges[end]["line_id"] == line_id
            ):
                ride_minutes += edges[end]["minutes"]
                stop_count += 1
                end += 1

            needs_wait = not (
                index > 0
                and edges[index - 1]["mode"] == "bus"
                and edges[index - 1]["line_id"] == line_id
            )
            if needs_wait:
                steps.append(
                    {
                        "kind": "wait",
                        "minutes": self.wait_minutes,
                        "text": i18n.t("step_wait", lang, minutes=self.wait_minutes),
                    }
                )
                wait_minutes += self.wait_minutes

            board_stop = i18n.spot_station(self.spots[nodes[index]], lang)
            alight_spot = self.spots[nodes[end]]
            alight_stop = i18n.spot_station(alight_spot, lang)
            line_name = i18n.localize(self.bus_lines[line_id], "name", lang)

            steps.append(
                {
                    "kind": "board",
                    "minutes": 0,
                    "text": i18n.t(
                        "step_board", lang, station=board_stop, line=line_name
                    ),
                }
            )
            steps.append(
                {
                    "kind": "bus",
                    "minutes": ride_minutes,
                    "text": i18n.t(
                        "step_ride",
                        lang,
                        line=line_name,
                        stops=stop_count,
                        minutes=ride_minutes,
                    ),
                }
            )
            steps.append(
                {
                    "kind": "alight",
                    "minutes": 0,
                    "text": i18n.t(
                        "step_alight",
                        lang,
                        station=alight_stop,
                        spot=i18n.spot_name(alight_spot, lang),
                    ),
                }
            )

            bus_minutes += ride_minutes
            bus_segments += 1
            index = end

        stats = {
            "walk": walk_minutes,
            "bus": bus_minutes,
            "wait": wait_minutes,
            "transfers": max(0, bus_segments - 1),
        }
        return steps, stats

    # ------------------------------------------------------------------
    # 对外接口
    # ------------------------------------------------------------------
    def spot_ids(self) -> List[str]:
        return list(self.spots.keys())

    def plan(self, origin: str, destination: str, lang: str = i18n.DEFAULT_LANG) -> Dict[str, Any]:
        """规划两个景点之间的路线；始终返回字典，失败时 ok=False。"""
        if origin == destination:
            return {"ok": False, "error": i18n.t("same_spot_warning", lang)}
        if origin not in self.spots or destination not in self.spots:
            return {"ok": False, "error": i18n.t("plan_error", lang, error="invalid spot id")}

        path = self._shortest_path(origin, destination)
        if path is None:
            return {"ok": False, "error": i18n.t("plan_error", lang, error="no path")}

        nodes, edges, _ = path
        steps, stats = self._build_steps(nodes, edges, lang)
        total = stats["walk"] + stats["bus"] + stats["wait"]
        return {
            "ok": True,
            "origin": self.spots[origin],
            "destination": self.spots[destination],
            "path_ids": nodes,
            "steps": steps,
            "walk_minutes": stats["walk"],
            "bus_minutes": stats["bus"],
            "wait_minutes": stats["wait"],
            "transfers": stats["transfers"],
            "total_minutes": total,
            "mode": "walk_bus" if stats["bus"] > 0 else "walk",
            "route_text": " ".join(step["text"] for step in steps if step["text"]),
            "summary": i18n.t("step_summary", lang, minutes=total),
        }


def get_planner() -> RoutePlanner:
    """创建规划器实例（Streamlit 中可用 cache_resource 缓存）。"""
    return RoutePlanner()


# ===========================================================================
# 多日个性化行程规划（本地算法，不调用大模型 API）
# ===========================================================================
ITIN_TEXTS: Dict[str, Dict[str, str]] = {
    "zh": {
        "multi_title": "多日全程攻略规划",
        "multi_caption": "选好偏好，本地算法即时生成按天拆分的完整行程",
        "days_label": "游玩天数",
        "companions_label": "同行人员",
        "preferences_label": "核心偏好（可多选）",
        "budget_label": "预算水平",
        "pace_label": "体力节奏",
        "generate_btn": "生成全程攻略",
        "comp_couple": "情侣/朋友",
        "comp_family": "亲子游（带小孩）",
        "comp_elder": "带长辈",
        "comp_solo": "独自旅行",
        "pref_history": "历史古迹",
        "pref_food": "美食探店",
        "pref_photo": "拍照打卡",
        "pref_shopping": "购物娱乐",
        "pref_nature": "自然风光",
        "budget_economy": "经济游",
        "budget_comfort": "舒适",
        "budget_premium": "高端",
        "pace_compact": "特种兵紧凑",
        "pace_leisure": "悠闲慢游",
        "itinerary_title": "你的 {days} 天中国澳门行程",
        "day_title": "Day {day} · {zone}",
        "period_morning": "上午",
        "period_lunch": "午餐",
        "period_afternoon": "下午",
        "period_dinner": "晚餐",
        "period_night": "夜间",
        "tip_family": "亲子提示：{tip}",
        "tip_elder": "长辈提示：{tip}",
        "walk_minutes": "步行约 {minutes} 分钟",
        "walk_generic": "步行约 8 分钟",
        "bus_line": "搭乘 {line} 约 {minutes} 分钟",
        "bus_generic": "搭乘巴士约 15 分钟",
        "transport_label": "交通衔接",
        "stay_unit": "建议停留 {minutes} 分钟",
        "no_preference": "未选偏好时按经典路线安排。",
        "summary": "共 {days} 天 · {count} 个地点 · 全程本地生成",
        "replan": "重新规划",
        "emergency_title": "紧急情况 · 景点临时关闭替换",
        "emergency_caption": "若某景点临时不开放，勾选后系统会自动用同区域、同类型的新景点替换。",
        "close_label": "关闭并替换",
        "closed_badge": "已关闭",
        "replaced_by": "原「{old}」已替换为「{new}」",
        "no_replacement": "没有可用的替代景点，请放宽预算或偏好后重新规划。",
        "emergency_note": "紧急情况替换仅影响被勾选的节点，交通衔接已自动重算。",
        "export_itinerary": "导出行程文件",
        "export_hours": "开放时间",
        "export_ticket": "门票",
    },
    "tw": {
        "multi_title": "多日全程攻略規劃",
        "multi_caption": "選好偏好，本地演算法即時產生按天拆分的完整行程",
        "days_label": "遊玩天數",
        "companions_label": "同行人員",
        "preferences_label": "核心偏好（可多選）",
        "budget_label": "預算水平",
        "pace_label": "體力節奏",
        "generate_btn": "產生全程攻略",
        "comp_couple": "情侶/朋友",
        "comp_family": "親子遊（帶小孩）",
        "comp_elder": "帶長輩",
        "comp_solo": "獨自旅行",
        "pref_history": "歷史古蹟",
        "pref_food": "美食探店",
        "pref_photo": "拍照打卡",
        "pref_shopping": "購物娛樂",
        "pref_nature": "自然風光",
        "budget_economy": "經濟遊",
        "budget_comfort": "舒適",
        "budget_premium": "高端",
        "pace_compact": "特種兵緊湊",
        "pace_leisure": "悠閒慢遊",
        "itinerary_title": "你的 {days} 天中國澳門行程",
        "day_title": "Day {day} · {zone}",
        "period_morning": "上午",
        "period_lunch": "午餐",
        "period_afternoon": "下午",
        "period_dinner": "晚餐",
        "period_night": "夜間",
        "tip_family": "親子提示：{tip}",
        "tip_elder": "長輩提示：{tip}",
        "walk_minutes": "步行約 {minutes} 分鐘",
        "walk_generic": "步行約 8 分鐘",
        "bus_line": "搭乘 {line} 約 {minutes} 分鐘",
        "bus_generic": "搭乘巴士約 15 分鐘",
        "transport_label": "交通銜接",
        "stay_unit": "建議停留 {minutes} 分鐘",
        "no_preference": "未選偏好時按經典路線安排。",
        "summary": "共 {days} 天 · {count} 個地點 · 全程本地產生",
        "replan": "重新規劃",
        "emergency_title": "緊急情況 · 景點臨時關閉替換",
        "emergency_caption": "若某景點臨時不開放，勾選後系統會自動用同區域、同類型的新景點替換。",
        "close_label": "關閉並替換",
        "closed_badge": "已關閉",
        "replaced_by": "原「{old}」已替換為「{new}」",
        "no_replacement": "沒有可用的替代景點，請放寬預算或偏好後重新規劃。",
        "emergency_note": "緊急情況替換僅影響被勾選的節點，交通銜接已自動重算。",
        "export_itinerary": "匯出行程檔案",
        "export_hours": "開放時間",
        "export_ticket": "門票",
    },
    "en": {
        "multi_title": "Multi-Day Itinerary Planner",
        "multi_caption": "Pick your preferences and get a full day-by-day plan instantly, offline",
        "days_label": "Travel days",
        "companions_label": "Travel companions",
        "preferences_label": "Core preferences (multi-select)",
        "budget_label": "Budget level",
        "pace_label": "Pace",
        "generate_btn": "Plan my trip",
        "comp_couple": "Couple / Friends",
        "comp_family": "Family with kids",
        "comp_elder": "With seniors",
        "comp_solo": "Solo travel",
        "pref_history": "History & heritage",
        "pref_food": "Food & dining",
        "pref_photo": "Photo spots",
        "pref_shopping": "Shopping & fun",
        "pref_nature": "Nature",
        "budget_economy": "Economy",
        "budget_comfort": "Comfort",
        "budget_premium": "Premium",
        "pace_compact": "Fast-paced",
        "pace_leisure": "Leisurely",
        "itinerary_title": "Your {days}-day Macao, China itinerary",
        "day_title": "Day {day} · {zone}",
        "period_morning": "Morning",
        "period_lunch": "Lunch",
        "period_afternoon": "Afternoon",
        "period_dinner": "Dinner",
        "period_night": "Night",
        "tip_family": "Family tip: {tip}",
        "tip_elder": "Senior tip: {tip}",
        "walk_minutes": "Walk about {minutes} min",
        "walk_generic": "Walk about 8 min",
        "bus_line": "Take {line} for about {minutes} min",
        "bus_generic": "Take a bus for about 15 min",
        "transport_label": "Getting there",
        "stay_unit": "Suggested stay {minutes} min",
        "no_preference": "No preference selected; using a classic route.",
        "summary": "{days} days · {count} stops · generated entirely offline",
        "replan": "Re-plan route",
        "emergency_title": "Emergency · Closed spot replacement",
        "emergency_caption": "If a spot is unexpectedly closed, tick it and the system swaps in a new spot in the same area and category.",
        "close_label": "Close & replace",
        "closed_badge": "Closed",
        "replaced_by": "Replaced '{old}' with '{new}'",
        "no_replacement": "No replacement available. Try relaxing the budget or preferences and re-plan.",
        "emergency_note": "Only the ticked stop is changed; transport hints are recalculated automatically.",
        "export_itinerary": "Export itinerary file",
        "export_hours": "Opening hours",
        "export_ticket": "Admission",
    },
}

COMPANION_CODES = ("couple", "family", "elder", "solo")
PREFERENCE_CODES = ("history", "food", "photo", "shopping", "nature")
BUDGET_CODES = ("economy", "comfort", "premium")
PACE_CODES = ("compact", "leisure")

# 每个时段槽位：(时间, 时段代码)。紧凑型每天 6 个节点，悠闲型每天 4 个。
TIME_SLOTS: Dict[str, List[Tuple[str, str]]] = {
    "compact": [
        ("09:00", "morning"), ("10:45", "morning"), ("12:30", "lunch"),
        ("14:30", "afternoon"), ("16:15", "afternoon"), ("18:30", "dinner"),
    ],
    "leisure": [
        ("09:30", "morning"), ("12:30", "lunch"),
        ("15:00", "afternoon"), ("18:30", "dinner"),
    ],
}
BUDGET_RANK = {"economy": 0, "comfort": 1, "premium": 2}


def it(key: str, lang: str = i18n.DEFAULT_LANG, **kwargs: Any) -> str:
    """多日规划文案取值与格式化。"""
    code = i18n.normalize_lang(lang)
    table = ITIN_TEXTS.get(code, ITIN_TEXTS[i18n.DEFAULT_LANG])
    value = table.get(key, ITIN_TEXTS[i18n.DEFAULT_LANG].get(key, key))
    if kwargs:
        try:
            value = value.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            pass
    return value


def _transport_hint(
    planner_instance: RoutePlanner,
    frm: Dict[str, Any],
    to: Dict[str, Any],
    lang: str,
) -> str:
    """为相邻两点生成三语交通衔接提示。"""
    for link in planner_instance.bus_data.get("walk_links", []):
        if {link.get("a"), link.get("b")} == {frm["id"], to["id"]}:
            return it("walk_minutes", lang, minutes=int(link["minutes"]))
    for line in planner_instance.bus_data.get("bus_lines", []):
        stops = line.get("stops", [])
        if frm["id"] in stops and to["id"] in stops:
            left, right = sorted((stops.index(frm["id"]), stops.index(to["id"])))
            minutes = sum(
                int(value) for value in line.get("minutes", [])[left:right]
            )
            return it(
                "bus_line",
                lang,
                line=i18n.localize(line, "name", lang),
                minutes=minutes or 6,
            )
    if frm.get("zone") == to.get("zone"):
        return it("walk_generic", lang)
    return it("bus_generic", lang)


def _eligible_spots(
    engine: RoutePlanner,
    companion: str,
    spending: str,
    closed_ids: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """按同行人群、预算与已关闭清单过滤可用地点。"""
    closed = set(closed_ids or [])
    spots = [s for s in engine.spots.values() if s["id"] not in closed]
    if companion in ("family", "elder"):
        spots = [s for s in spots if not s.get("walk_intensive", False)]
    return [
        s for s in spots
        if s["type"] == "spot"
        or BUDGET_RANK.get(s.get("budget_level", "comfort"), 1) <= BUDGET_RANK[spending]
    ]


def _score(spot: Dict[str, Any], prefs: List[str], companion: str) -> int:
    value = sum(3 for tag in spot.get("tags", []) if tag in prefs)
    if companion in spot.get("suitable_for", []):
        value += 2
    return value


def _make_item(
    spot: Dict[str, Any],
    time_str: str,
    period: str,
    previous: Optional[Dict[str, Any]],
    companion: str,
    code: str,
    engine: RoutePlanner,
) -> Dict[str, Any]:
    tip = i18n.localize(spot, "guide_tip", code)
    if companion == "family":
        tip = it("tip_family", code, tip=tip)
    elif companion == "elder":
        tip = it("tip_elder", code, tip=tip)
    return {
        "time": time_str,
        "period": it("period_" + period, code),
        "spot_id": spot["id"],
        "name": i18n.spot_name(spot, code),
        "stay": int(spot.get("stay_time", spot.get("suggested_stay", 30))),
        "type": spot["type"],
        "tip": tip,
        "open_hours": i18n.spot_open_hours(spot, code),
        "ticket": i18n.spot_ticket(spot, code),
        "transport": "" if previous is None else _transport_hint(engine, previous, spot, code),
    }


def generate_itinerary(
    days: int,
    companions: str,
    preferences: List[str],
    budget: str,
    pace: str,
    lang: str = i18n.DEFAULT_LANG,
    planner_instance: Optional[RoutePlanner] = None,
    seed: Optional[int] = None,
    closed_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    本地多日行程生成：按区域聚类、偏好与人群打分过滤、节奏控量、
    时间轴分配、自动生成交通衔接与贴心提示。不调用任何 API。

    seed 相同则方案可复现；每次点击「重新规划」传入新的 seed 即可得到不同路线组合。
    closed_ids 中的景点会被完全排除（紧急情况关闭）。
    """
    code = i18n.normalize_lang(lang)
    engine = planner_instance or get_planner()
    rng = random.Random(seed)
    try:
        day_count = max(1, min(7, int(days)))
    except (TypeError, ValueError):
        day_count = 3
    companion = companions if companions in COMPANION_CODES else "couple"
    prefs = [p for p in (preferences or []) if p in PREFERENCE_CODES]
    spending = budget if budget in BUDGET_CODES else "comfort"
    rhythm = pace if pace in PACE_CODES else "leisure"

    spots = _eligible_spots(engine, companion, spending, closed_ids)

    def score(spot: Dict[str, Any]) -> int:
        return _score(spot, prefs, companion)

    # 按区域聚类；同一区域内按匹配度降序，并对同分地点做随机洗牌
    zones: Dict[str, List[Dict[str, Any]]] = {}
    for spot in spots:
        zones.setdefault(spot["zone"], []).append(spot)
    for zone in zones:
        zones[zone].sort(
            key=lambda s: (-score(s), int(s.get("stay_time", 30)), rng.random())
        )
    # 区域顺序：高分区域优先，但用随机扰动制造不同 visiting order
    zone_order = sorted(
        zones,
        key=lambda z: (-sum(score(s) for s in zones[z]) / max(1, len(zones[z])), rng.random()),
    )

    if not zone_order:
        return {"ok": False, "error": it("no_replacement", code), "days": []}

    used: set = set()
    result_days: List[Dict[str, Any]] = []
    total_stops = 0
    for day_index in range(day_count):
        zone = zone_order[day_index % len(zone_order)]
        pool = sorted(
            zones[zone],
            key=lambda s: (s["id"] in used, -score(s), rng.random()),
        )
        slots = TIME_SLOTS[rhythm]
        count = min(len(slots), len(pool))
        items: List[Dict[str, Any]] = []
        previous = None
        day_used: set = set()
        for slot_index in range(count):
            time_str, period = slots[slot_index]
            wanted = "restaurant" if period in ("lunch", "dinner") else "spot"
            candidates = [
                s for s in pool
                if s["id"] not in used and s["id"] not in day_used and s["type"] == wanted
            ]
            if not candidates:
                candidates = [s for s in pool if s["id"] not in day_used and s["type"] == wanted]
            if not candidates:
                candidates = [s for s in pool if s["id"] not in day_used]
            if not candidates:
                break
            # 从得分靠前的若干候选里随机挑一个，保证每次重新规划都可能不同
            candidates.sort(key=lambda s: -score(s))
            top_k = min(len(candidates), 3)
            pick = candidates[rng.randrange(top_k)]
            used.add(pick["id"])
            day_used.add(pick["id"])
            items.append(_make_item(pick, time_str, period, previous, companion, code, engine))
            previous = pick
            total_stops += 1

        zone_name = i18n.localize(pool[0], "zone_name", code) if pool else zone
        result_days.append({
            "day": day_index + 1,
            "zone": zone,
            "zone_name": zone_name,
            "items": items,
        })

    return {
        "ok": True,
        "days": result_days,
        "meta": {
            "days": day_count,
            "companions": companion,
            "preferences": prefs,
            "budget": spending,
            "pace": rhythm,
            "seed": seed,
            "closed_ids": list(closed_ids or []),
            "total_stops": total_stops,
            "summary": it("summary", code, days=day_count, count=total_stops),
            "note": it("no_preference", code) if not prefs else "",
        },
    }


def replace_closed_spot(
    itinerary: Dict[str, Any],
    day_index: int,
    item_index: int,
    lang: str = i18n.DEFAULT_LANG,
    planner_instance: Optional[RoutePlanner] = None,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    紧急情况：把行程中某个临时关闭的景点替换为同区域、同类型的新景点，
    并重算该节点及后继节点的交通衔接。不修改原对象，返回新的行程字典。
    """
    code = i18n.normalize_lang(lang)
    engine = planner_instance or get_planner()
    rng = random.Random(seed)
    result = copy.deepcopy(itinerary)
    if not result.get("ok"):
        return result

    try:
        day = result["days"][day_index]
        item = day["items"][item_index]
    except (IndexError, KeyError, TypeError):
        return result

    old_id = item.get("spot_id")
    old_spot = engine.spots.get(old_id)
    if old_spot is None:
        return result

    meta = result.get("meta", {})
    companion = meta.get("companions", "couple")
    spending = meta.get("budget", "comfort")
    prefs = meta.get("preferences", [])
    closed = set(meta.get("closed_ids", [])) | {old_id}

    used = {
        entry.get("spot_id")
        for d in result["days"] for entry in d["items"]
    } - {old_id}

    pool = _eligible_spots(engine, companion, spending, closed)
    pool = [s for s in pool if s["id"] not in used]
    zone, wanted_type = old_spot.get("zone"), old_spot["type"]

    # 优先同区域同类型 -> 同区域 -> 同类型 -> 全部可用
    tiers = [
        [s for s in pool if s.get("zone") == zone and s["type"] == wanted_type],
        [s for s in pool if s.get("zone") == zone],
        [s for s in pool if s["type"] == wanted_type],
        pool,
    ]
    candidates = next((tier for tier in tiers if tier), [])
    if not candidates:
        item["closed"] = True
        item["replacement_error"] = it("no_replacement", code)
        return result

    candidates.sort(key=lambda s: -_score(s, prefs, companion))
    top_k = min(len(candidates), 3)
    new_spot = candidates[rng.randrange(top_k)]

    item.update({
        "spot_id": new_spot["id"],
        "name": i18n.spot_name(new_spot, code),
        "stay": int(new_spot.get("stay_time", new_spot.get("suggested_stay", 30))),
        "type": new_spot["type"],
        "tip": i18n.localize(new_spot, "guide_tip", code),
        "open_hours": i18n.spot_open_hours(new_spot, code),
        "ticket": i18n.spot_ticket(new_spot, code),
    })
    if companion == "family":
        item["tip"] = it("tip_family", code, tip=item["tip"])
    elif companion == "elder":
        item["tip"] = it("tip_elder", code, tip=item["tip"])

    # 重算本节点与后继节点的交通提示
    items = day["items"]
    if item_index > 0:
        prev_spot = engine.spots.get(items[item_index - 1].get("spot_id"))
        item["transport"] = (
            _transport_hint(engine, prev_spot, new_spot, code) if prev_spot else ""
        )
    else:
        item["transport"] = ""
    if item_index + 1 < len(items):
        next_spot = engine.spots.get(items[item_index + 1].get("spot_id"))
        items[item_index + 1]["transport"] = (
            _transport_hint(engine, new_spot, next_spot, code) if next_spot else ""
        )

    item["replaced"] = {
        "old": i18n.spot_name(old_spot, code),
        "new": i18n.spot_name(new_spot, code),
        "text": it("replaced_by", code,
                   old=i18n.spot_name(old_spot, code),
                   new=i18n.spot_name(new_spot, code)),
    }
    meta["closed_ids"] = sorted(closed)
    meta["seed"] = seed
    return result


def export_itinerary_md(
    itinerary: Dict[str, Any],
    lang: str = i18n.DEFAULT_LANG,
    planner_instance: Optional[RoutePlanner] = None,
) -> str:
    """把多日行程导出为 Markdown 文本，包含开放时间、门票、交通与提示。"""
    code = i18n.normalize_lang(lang)
    engine = planner_instance or get_planner()
    if not itinerary.get("ok"):
        return ""

    lines: List[str] = []
    lines.append(f"# {it('itinerary_title', code, days=itinerary['meta']['days'])}")
    lines.append("")
    lines.append(itinerary["meta"].get("summary", ""))
    lines.append("")
    for day in itinerary["days"]:
        lines.append(f"## {it('day_title', code, day=day['day'], zone=day['zone_name'])}")
        lines.append("")
        for item in day["items"]:
            spot = engine.spots.get(item.get("spot_id"), {})
            lines.append(
                f"- **{item['time']} {item['period']} · {item['name']}** "
                f"({it('stay_unit', code, minutes=item['stay'])})"
            )
            if spot:
                lines.append(
                    f"  - {it('export_hours', code)}: "
                    f"{i18n.spot_open_hours(spot, code)}"
                )
                lines.append(
                    f"  - {it('export_ticket', code)}: "
                    f"{i18n.spot_ticket(spot, code)}"
                )
            if item.get("transport"):
                lines.append(f"  - {it('transport_label', code)}: {item['transport']}")
            if item.get("tip"):
                lines.append(f"  - {item['tip']}")
            if item.get("replaced"):
                lines.append(f"  - {item['replaced']['text']}")
        lines.append("")
    lines.append("---")
    lines.append(i18n.t("app_title", code) + " · " + i18n.t("footer", code))
    return "\n".join(lines)
