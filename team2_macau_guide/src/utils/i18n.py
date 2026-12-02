# -*- coding: utf-8 -*-
"""
多语言模块：简体中文(zh) / 繁体中文(tw) / 英文(en)。

约定：
- lang 代码：zh = 简体中文, tw = 繁体中文, en = English
- 默认语言为繁体中文(tw)。
- JSON 数据中的字段命名规则为 <field>_zh / <field>_tw / <field>_en。
"""

from typing import Any, Dict, List, Optional

LANG_CODES = ("zh", "tw", "en")
LANG_LABELS = {
    "zh": "简体中文",
    "tw": "繁體中文",
    "en": "English",
}
DEFAULT_LANG = "tw"


def normalize_lang(value: Any) -> str:
    """把任意输入归一化为合法语言代码，非法值回退到默认语言。"""
    if value in LANG_CODES:
        return value
    text = str(value or "").lower()
    if "tw" in text or "繁" in text or "traditional" in text:
        return "tw"
    if "zh" in text or "简" in text or "簡" in text or "simplified" in text:
        return "zh"
    if "en" in text or "english" in text:
        return "en"
    return DEFAULT_LANG


# ---------------------------------------------------------------------------
# UI 文案字典：三个语种共用完全相同的 key。
# ---------------------------------------------------------------------------
TEXTS: Dict[str, Dict[str, str]] = {
    "zh": {
        "app_title": "澳门 AI 旅游向导",
        "app_subtitle": "三语智能导览 · 步行 + 巴士路线规划 · 离线可用",
        "trilingual_badge": "简体 / 繁體 / English",
        "sidebar_header": "导览设置",
        "lang_label": "界面语言",
        "lang_help": "切换后所有文字与景点资料即时更新",
        "default_lang_note": "默认：繁体中文",
        "mode_title": "服务状态",
        "mode_online": "AI 在线模式",
        "mode_offline": "备用路线模式（离线）",
        "mode_online_desc": "已检测到 API 密钥，AI 助手可在线回答。",
        "mode_offline_desc": "未检测到 API 密钥或网络不可用。路线规划与常见问题均使用内建资料库，全部演示功能可用。",
        "sidebar_db": "景点资料库",
        "sidebar_db_count": "已收录 {n} 个中国澳门景点",
        "sidebar_note": "本演示无需联网即可完成全部功能。",
        "plan_title": "双景点路线规划",
        "plan_caption": "选择出发地与目的地，立即生成步行 + 巴士路线",
        "from_label": "出发景点",
        "to_label": "目的景点",
        "select_placeholder": "请选择景点",
        "plan_button": "生成路线",
        "swap_button": "对调",
        "same_spot_warning": "出发景点与目的景点不能相同，请重新选择。",
        "result_title": "为你规划的路线",
        "stat_total": "总交通时长",
        "stat_walk": "步行",
        "stat_bus": "乘车",
        "stat_wait": "候车",
        "stat_transfers": "换乘",
        "min_unit": "分钟",
        "transfer_unit": "次",
        "timeline_title": "行程明细",
        "stay_title": "建议停留时间",
        "stay_origin": "出发景点",
        "stay_dest": "目的景点",
        "spot_preview_title": "景点速览",
        "tip_label": "小贴士",
        "mode_walk": "步行直达",
        "mode_walk_bus": "步行 + 巴士",
        "route_disclaimer": "时间为内建资料库估算值，实际路况请以现场为准。",
        "detail_toggle": "展开路线文字描述",
        "chat_title": "AI 旅游助手",
        "chat_caption_online": "由 AI 模型驱动，可回答中国澳门旅游相关问题",
        "chat_caption_offline": "离线模式：回答来自内建常见问题资料库",
        "chat_placeholder": "输入你的问题，例如：澳门有哪些必去景点？",
        "chat_send": "发送",
        "chat_empty": "请先输入问题。",
        "chat_error": "AI 服务暂时不可用，已自动切换为离线回答。",
        "assistant_label": "助手",
        "user_label": "你",
        "faq_title": "常见问题速查",
        "offline_notice": "当前为离线备用模式，以下回答来自内建资料库。",
        "footer": "中国澳门 AI 旅游向导 · 教学演示项目 · 三语实时切换",
        "senior_mode": "适老化模式",
        "senior_on": "适老化：开",
        "senior_off": "适老化：关",
        "map_title": "景点地图",
        "map_caption": "按真实经纬度标注中国澳门各景点，点击图标查看详情",
        "map_online": "在线地图",
        "map_offline": "离线示意图",
        "map_open_hours": "开放时间",
        "map_ticket": "门票",
        "map_online_hint": "当前为在线地图，底图由 OpenStreetMap 提供",
        "map_offline_hint": "当前为离线示意图，位置按真实经纬度投影",
        "export_btn": "导出行程",
        "export_title": "导出文件",
        "export_done": "行程已导出",
        "home_heading": "欢迎使用澳门 AI 旅游向导",
        "home_subtitle": "三语智能导览 · 步行与巴士路线 · 离线可用",
        "home_pick": "请选择一种模式开始",
        "home_dual_title": "双景点路线规划",
        "home_dual_desc": "选择两个景点，即时生成步行 + 巴士路线、逐站停留与路径说明。",
        "home_multi_title": "多日全程攻略规划",
        "home_multi_desc": "按偏好生成 1–7 天时间轴行程，含交通、开放时间、紧急替换与导出。",
        "home_enter": "进入模式",
        "home_back": "返回首页",
        "home_current": "当前模式",
        "data_error": "内建资料库读取失败：{error}",
        "plan_error": "路线规划失败：{error}",
        "no_answer": "离线资料库暂未收录这个问题。你可以试试询问景点、路线、语言或离线模式。",
        "step_wait": "候车约 {minutes} 分钟",
        "step_board": "在{station}搭乘 {line}",
        "step_ride": "乘 {line} 经过 {stops} 站，约 {minutes} 分钟",
        "step_alight": "在{station}下车，抵达{spot}",
        "walk_reverse": "从{frm}步行约 {minutes} 分钟至{to}",
        "step_summary": "全程交通约 {minutes} 分钟",
    },
    "tw": {
        "app_title": "澳門 AI 旅遊向導",
        "app_subtitle": "三語智能導覽 · 步行 + 巴士路線規劃 · 離線可用",
        "trilingual_badge": "簡體 / 繁體 / English",
        "sidebar_header": "導覽設定",
        "lang_label": "介面語言",
        "lang_help": "切換後所有文字與景點資料即時更新",
        "default_lang_note": "預設：繁體中文",
        "mode_title": "服務狀態",
        "mode_online": "AI 在線模式",
        "mode_offline": "備用路線模式（離線）",
        "mode_online_desc": "已偵測到 API 金鑰，AI 助手可線上回答。",
        "mode_offline_desc": "未偵測到 API 金鑰或網路不可用。路線規劃與常見問題均使用內建資料庫，全部演示功能可用。",
        "sidebar_db": "景點資料庫",
        "sidebar_db_count": "已收錄 {n} 個中國澳門景點",
        "sidebar_note": "本演示無需連線即可完成全部功能。",
        "plan_title": "雙景點路線規劃",
        "plan_caption": "選擇出發地與目的地，立即產生步行 + 巴士路線",
        "from_label": "出發景點",
        "to_label": "目的景點",
        "select_placeholder": "請選擇景點",
        "plan_button": "產生路線",
        "swap_button": "對調",
        "same_spot_warning": "出發景點與目的景點不能相同，請重新選擇。",
        "result_title": "為你規劃的路線",
        "stat_total": "總交通時長",
        "stat_walk": "步行",
        "stat_bus": "乘車",
        "stat_wait": "候車",
        "stat_transfers": "換乘",
        "min_unit": "分鐘",
        "transfer_unit": "次",
        "timeline_title": "行程明細",
        "stay_title": "建議停留時間",
        "stay_origin": "出發景點",
        "stay_dest": "目的景點",
        "spot_preview_title": "景點速覽",
        "tip_label": "小貼士",
        "mode_walk": "步行直達",
        "mode_walk_bus": "步行 + 巴士",
        "route_disclaimer": "時間為內建資料庫估算值，實際路況請以現場為準。",
        "detail_toggle": "展開路線文字描述",
        "chat_title": "AI 旅遊助手",
        "chat_caption_online": "由 AI 模型驅動，可回答中國澳門旅遊相關問題",
        "chat_caption_offline": "離線模式：回答來自內建常見問題資料庫",
        "chat_placeholder": "輸入你的問題，例如：澳門有哪些必去景點？",
        "chat_send": "傳送",
        "chat_empty": "請先輸入問題。",
        "chat_error": "AI 服務暫時不可用，已自動切換為離線回答。",
        "assistant_label": "助手",
        "user_label": "你",
        "faq_title": "常見問題速查",
        "offline_notice": "當前為離線備用模式，以下回答來自內建資料庫。",
        "footer": "中國澳門 AI 旅遊向導 · 教學演示項目 · 三語即時切換",
        "senior_mode": "適老化模式",
        "senior_on": "適老化：開",
        "senior_off": "適老化：關",
        "map_title": "景點地圖",
        "map_caption": "按真實經緯度標註中國澳門各景點，點擊圖標查看詳情",
        "map_online": "在線地圖",
        "map_offline": "離線示意圖",
        "map_open_hours": "開放時間",
        "map_ticket": "門票",
        "map_online_hint": "當前為在線地圖，底圖由 OpenStreetMap 提供",
        "map_offline_hint": "當前為離線示意圖，位置按真實經緯度投影",
        "export_btn": "匯出行程",
        "export_title": "匯出檔案",
        "export_done": "行程已匯出",
        "home_heading": "歡迎使用澳門 AI 旅遊向導",
        "home_subtitle": "三語智能導覽 · 步行與巴士路線 · 離線可用",
        "home_pick": "請選擇一種模式開始",
        "home_dual_title": "雙景點路線規劃",
        "home_dual_desc": "選擇兩個景點，即時產生步行 + 巴士路線、逐站停留與路徑說明。",
        "home_multi_title": "多日全程攻略規劃",
        "home_multi_desc": "按偏好產生 1–7 天時間軸行程，含交通、開放時間、緊急替換與匯出。",
        "home_enter": "進入模式",
        "home_back": "返回首頁",
        "home_current": "當前模式",
        "data_error": "內建資料庫讀取失敗：{error}",
        "plan_error": "路線規劃失敗：{error}",
        "no_answer": "離線資料庫暫未收錄這個問題。你可以試試詢問景點、路線、語言或離線模式。",
        "step_wait": "候車約 {minutes} 分鐘",
        "step_board": "在{station}搭乘 {line}",
        "step_ride": "乘 {line} 經過 {stops} 站，約 {minutes} 分鐘",
        "step_alight": "在{station}下車，抵達{spot}",
        "walk_reverse": "從{frm}步行約 {minutes} 分鐘至{to}",
        "step_summary": "全程交通約 {minutes} 分鐘",
    },
    "en": {
        "app_title": "Macao AI Travel Guide",
        "app_subtitle": "Trilingual smart guide · Walk + Bus routing · Works offline",
        "trilingual_badge": "简体 / 繁體 / English",
        "sidebar_header": "Guide Settings",
        "lang_label": "Interface Language",
        "lang_help": "All UI text and spot details update instantly",
        "default_lang_note": "Default: Traditional Chinese",
        "mode_title": "Service Status",
        "mode_online": "AI Online Mode",
        "mode_offline": "Offline Backup Mode",
        "mode_online_desc": "API key detected. The AI assistant can answer online.",
        "mode_offline_desc": "No API key or no network. Routing and FAQs run entirely on the built-in dataset.",
        "sidebar_db": "Spot Database",
        "sidebar_db_count": "{n} tourist spots in Macao, China",
        "sidebar_note": "This demo works fully without an internet connection.",
        "plan_title": "Two-Spot Route Planner",
        "plan_caption": "Pick a start and a destination to get a walk + bus route",
        "from_label": "Starting spot",
        "to_label": "Destination spot",
        "select_placeholder": "Select a spot",
        "plan_button": "Plan my route",
        "swap_button": "Swap",
        "same_spot_warning": "Start and destination must be different. Please choose again.",
        "result_title": "Your planned route",
        "stat_total": "Total travel time",
        "stat_walk": "Walking",
        "stat_bus": "On bus",
        "stat_wait": "Waiting",
        "stat_transfers": "Transfers",
        "min_unit": "min",
        "transfer_unit": "x",
        "timeline_title": "Step-by-step itinerary",
        "stay_title": "Suggested stay",
        "stay_origin": "Starting spot",
        "stay_dest": "Destination",
        "spot_preview_title": "Spot highlights",
        "tip_label": "Tip",
        "mode_walk": "Walking route",
        "mode_walk_bus": "Walk + Bus",
        "route_disclaimer": "Times are estimated from the built-in network; check real-time conditions on site.",
        "detail_toggle": "Show full route description",
        "chat_title": "AI Travel Assistant",
        "chat_caption_online": "Powered by an AI model for questions about Macao, China",
        "chat_caption_offline": "Offline mode: answers from the built-in FAQ database",
        "chat_placeholder": "Ask a question, e.g. What are the must-see spots?",
        "chat_send": "Send",
        "chat_empty": "Please enter a question first.",
        "chat_error": "AI service unavailable; switched to offline answers.",
        "assistant_label": "Assistant",
        "user_label": "You",
        "faq_title": "Quick FAQ",
        "offline_notice": "Currently in offline backup mode; answers come from the built-in database.",
        "footer": "Macao AI Travel Guide · Demo project · Instant trilingual switching",
        "senior_mode": "Senior-friendly mode",
        "senior_on": "Senior mode: on",
        "senior_off": "Senior mode: off",
        "map_title": "Attraction map",
        "map_caption": "Real coordinates of spots in Macao, China; tap a marker for details",
        "map_online": "Online map",
        "map_offline": "Offline sketch",
        "map_open_hours": "Opening hours",
        "map_ticket": "Admission",
        "map_online_hint": "Online map, tiles by OpenStreetMap",
        "map_offline_hint": "Offline sketch, positions projected from real coordinates",
        "export_btn": "Export itinerary",
        "export_title": "Export file",
        "export_done": "Itinerary exported",
        "home_heading": "Welcome to Macao AI Travel Guide",
        "home_subtitle": "Trilingual guide · Walking & bus routes · Works offline",
        "home_pick": "Choose a mode to begin",
        "home_dual_title": "Two-Spot Route Planner",
        "home_dual_desc": "Pick two spots for an instant walk + bus route with stops and step-by-step directions.",
        "home_multi_title": "Multi-Day Itinerary Planner",
        "home_multi_desc": "Build a 1–7 day timeline with transport, opening hours, emergency swaps and export.",
        "home_enter": "Enter mode",
        "home_back": "Back to home",
        "home_current": "Current mode",
        "data_error": "Failed to load built-in data: {error}",
        "plan_error": "Route planning failed: {error}",
        "no_answer": "No offline entry for that yet. Try asking about spots, routes, languages or offline mode.",
        "step_wait": "Wait about {minutes} minutes",
        "step_board": "Board {line} at {station}",
        "step_ride": "Ride {line} for {stops} stops, about {minutes} minutes",
        "step_alight": "Get off at {station} and arrive at {spot}",
        "walk_reverse": "Walk about {minutes} minutes from {frm} to {to}",
        "step_summary": "Total travel time about {minutes} minutes",
    },
}


def t(key: str, lang: str = DEFAULT_LANG, **kwargs: Any) -> str:
    """取文案；支持 {name} 格式化，缺失 key 时回退到默认语言。"""
    code = normalize_lang(lang)
    table = TEXTS.get(code, TEXTS[DEFAULT_LANG])
    value = table.get(key)
    if value is None:
        value = TEXTS[DEFAULT_LANG].get(key, key)
    if kwargs:
        try:
            value = value.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            pass
    return value


def localize(item: Dict[str, Any], field: str, lang: str = DEFAULT_LANG) -> str:
    """读取形如 field_zh / field_tw / field_en 的本地化字段。"""
    code = normalize_lang(lang)
    return (
        item.get(f"{field}_{code}")
        or item.get(f"{field}_{DEFAULT_LANG}")
        or item.get(f"{field}_en")
        or ""
    )


def spot_name(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "name", lang)


def spot_desc(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "desc", lang)


def spot_area(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "area", lang)


def spot_station(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "station", lang)


def spot_category(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "category", lang)


def spot_tip(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "tip", lang)


def spot_open_hours(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "open_hours", lang)


def spot_ticket(spot: Dict[str, Any], lang: str = DEFAULT_LANG) -> str:
    return localize(spot, "ticket", lang)


# ---------------------------------------------------------------------------
# 离线 FAQ 资料库
# ---------------------------------------------------------------------------
FAQ_ITEMS: List[Dict[str, Any]] = [
    {
        "q_zh": "中国澳门有哪些必去景点？",
        "q_tw": "中國澳門有哪些必去景點？",
        "q_en": "What are the must-see spots in Macao, China?",
        "a_zh": "推荐大三巴牌坊、议事亭前地、大炮台、妈阁庙与官也街。前四处位于澳门半岛，可步行串联；官也街在氹仔，建议搭巴士前往。",
        "a_tw": "推薦大三巴牌坊、議事亭前地、大炮台、媽閣廟與官也街。前四處位於澳門半島，可步行串聯；官也街在氹仔，建議搭巴士前往。",
        "a_en": "Try the Ruins of St. Paul's, Senado Square, Mount Fortress, A-Ma Temple and Rua da Cunha. The first four are on the peninsula and walkable; Rua da Cunha is in Taipa, best reached by bus.",
        "keywords": ["必去", "景点", "景點", "推荐", "推薦", "must", "see", "spot", "attraction", "澳门", "澳門"],
    },
    {
        "q_zh": "怎么从大三巴去官也街？",
        "q_tw": "怎麼從大三巴去官也街？",
        "q_en": "How do I get from St. Paul's to Rua da Cunha?",
        "a_zh": "从大三巴牌坊步行约 6 分钟到议事亭前地（新马路站），搭乘 10 路或 21A 路巴士约 20 分钟，在氹仔官也街站下车；总交通时间约 32 分钟。",
        "a_tw": "從大三巴牌坊步行約 6 分鐘到議事亭前地（新馬路站），搭乘 10 路或 21A 路巴士約 20 分鐘，在氹仔官也街站下車；總交通時間約 32 分鐘。",
        "a_en": "Walk about 6 minutes from the Ruins to Senado Square (Avenida Almeida Ribeiro stop), take bus 10 or 21A for about 20 minutes and get off at Taipa Rua da Cunha. Total travel time is about 32 minutes.",
        "keywords": ["大三巴", "官也街", "路线", "路線", "巴士", "bus", "route", "怎么", "怎麼", "how", "taipa", "氹仔"],
    },
    {
        "q_zh": "这个向导需要联网吗？",
        "q_tw": "這個向導需要連線嗎？",
        "q_en": "Does this guide need an internet connection?",
        "a_zh": "不需要。路线规划、景点资料与常见问题都读取内建资料库；只有 AI 助手的在线回答才需要网络与 API 密钥。",
        "a_tw": "不需要。路線規劃、景點資料與常見問題都讀取內建資料庫；只有 AI 助手的線上回答才需要網路與 API 金鑰。",
        "a_en": "No. Routing, spot details and FAQs all run on the built-in dataset. Only the AI assistant's online answers require network access and an API key.",
        "keywords": ["联网", "連線", "网络", "網路", "离线", "離線", "offline", "network", "internet", "需要"],
    },
    {
        "q_zh": "支持哪些语言？",
        "q_tw": "支援哪些語言？",
        "q_en": "Which languages are supported?",
        "a_zh": "支持简体中文、繁体中文与英文。在侧边栏的「界面语言」中选择即可实时切换，默认语言为繁体中文。",
        "a_tw": "支援簡體中文、繁體中文與英文。在側邊欄的「介面語言」中選擇即可即時切換，預設語言為繁體中文。",
        "a_en": "Simplified Chinese, Traditional Chinese and English. Choose under 'Interface Language' in the sidebar for instant switching. Traditional Chinese is the default.",
        "keywords": ["语言", "語言", "中文", "英文", "english", "language", "繁體", "繁体", "简体", "簡體", "切换", "切換"],
    },
    {
        "q_zh": "如何启用 AI 在线回答？",
        "q_tw": "如何啟用 AI 線上回答？",
        "q_en": "How do I enable online AI answers?",
        "a_zh": "设置环境变量 OPENAI_API_KEY 后重新启动应用即可启用；未设置时会自动进入离线备用模式，所有演示功能仍然可用。",
        "a_tw": "設定環境變數 OPENAI_API_KEY 後重新啟動應用即可啟用；未設定時會自動進入離線備用模式，所有演示功能仍可用。",
        "a_en": "Set the environment variable OPENAI_API_KEY and restart the app. Without it, the app automatically falls back to offline backup mode and every demo feature still works.",
        "keywords": ["api", "key", "密钥", "金鑰", "环境变量", "環境變數", "ai", "在线", "在線", "enable", "启用", "啟用"],
    },
    {
        "q_zh": "路线是如何计算的？",
        "q_tw": "路線是如何計算的？",
        "q_en": "How is the route calculated?",
        "a_zh": "系统把景点视为站点，用步行连接与巴士线路构成交通网络，以 Dijkstra 算法计算最短通行时间，并自动生成分步文字说明。",
        "a_tw": "系統把景點視為站點，用步行連接與巴士路線構成交通網路，以 Dijkstra 演算法計算最短通行時間，並自動產生分步文字說明。",
        "a_en": "Spots are treated as nodes in a network linked by walking paths and bus lines. A Dijkstra algorithm finds the fastest route and generates the step-by-step description automatically.",
        "keywords": ["路线", "路線", "规划", "規劃", "算法", "演算法", "algorithm", "dijkstra", "计算", "計算", "how", "walk", "巴士"],
    },
]


def get_faqs(lang: str = DEFAULT_LANG) -> List[Dict[str, str]]:
    """返回当前语言的 FAQ 列表：[{q, a}, ...]。"""
    return [
        {"q": localize(item, "q", lang), "a": localize(item, "a", lang)}
        for item in FAQ_ITEMS
    ]


def match_faq(question: str, lang: str = DEFAULT_LANG) -> Optional[Dict[str, str]]:
    """用关键词匹配离线 FAQ；无匹配返回 None。"""
    text = (question or "").lower()
    best: Optional[Dict[str, Any]] = None
    best_score = 0
    for item in FAQ_ITEMS:
        score = sum(1 for kw in item["keywords"] if kw.lower() in text)
        if score > best_score:
            best, best_score = item, score
    if best and best_score > 0:
        return {"q": localize(best, "q", lang), "a": localize(best, "a", lang)}
    return None
