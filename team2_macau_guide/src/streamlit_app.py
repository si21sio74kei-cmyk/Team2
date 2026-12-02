# -*- coding: utf-8 -*-
"""
澳门 AI 旅游向导 / 澳門 AI 旅遊向導 / Macao AI Travel Guide

Streamlit 单页应用：
- 初始页（含中国澳门元素）可选择进入「双景点路线规划」或「多日全程攻略规划」
- 两种模式均可返回初始页重新选择；每种模式内都带真实坐标景点地图
- 侧边栏三语切换与适老化模式在所有页面保留
- AI 助手：有 OPENAI_API_KEY 时调用模型；无 Key 或失败自动回退离线 FAQ
- 全程不依赖网络即可完成演示

运行： streamlit run src/streamlit_app.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from utils import i18n, mapview, planner

try:  # requests 缺失时不影响离线演示
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore

# ---------------------------------------------------------------------------
# 基础配置
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title=i18n.t("app_title", i18n.DEFAULT_LANG),
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="expanded",
)

if "lang" not in st.session_state:
    st.session_state.lang = i18n.DEFAULT_LANG
if "view" not in st.session_state:
    st.session_state.view = "home"

LANG = i18n.normalize_lang(st.session_state.lang)
VIEW = st.session_state.view

st.markdown(
    """
    <style>
    .stApp { background-color: #f6f2e9; }
    .block-container { padding-top: 1.6rem; padding-bottom: 2rem; max-width: 960px; }

    .hero {
        background: linear-gradient(135deg, #145c52 0%, #1f7a6b 55%, #2f9d86 100%);
        border-radius: 20px; padding: 26px 28px; color: #ffffff;
        box-shadow: 0 8px 24px rgba(20, 92, 82, 0.22); margin-bottom: 20px;
    }
    .hero h1 { color: #ffffff; font-size: 1.9rem; margin: 0 0 8px 0; letter-spacing: 1px; }
    .hero p { color: #e7f4f0; margin: 0 0 14px 0; font-size: 0.95rem; }
    .badge {
        display: inline-block; background: rgba(255,255,255,0.18);
        border: 1px solid rgba(255,255,255,0.45); color: #ffffff;
        padding: 3px 12px; border-radius: 999px; font-size: 0.76rem; margin-right: 6px;
    }
    .badge-warm { background: rgba(193,102,63,0.9); border-color: #c1663f; }

    .home-card {
        background: #fffdf8; border: 1px solid #e4dcc9; border-top: 5px solid #1f7a6b;
        border-radius: 16px; padding: 20px; height: 100%; box-shadow: 0 4px 16px rgba(20,92,82,.08);
    }
    .home-card h3 { color: #145c52; font-size: 1.25rem; margin: 10px 0 8px; }
    .home-card p { color: #6d7f78; font-size: 0.9rem; line-height: 1.65; margin: 0; }
    .home-icon { font-size: 2rem; }
    .home-pick { color: #8a7a63; font-size: 0.95rem; margin: 4px 0 16px; }

    .section-title {
        font-size: 1.25rem; font-weight: 700; color: #145c52;
        border-left: 5px solid #c1663f; padding-left: 12px; margin: 6px 0 2px 0;
    }
    .section-caption { color: #6d7f78; font-size: 0.88rem; margin-bottom: 14px; }

    .metric-card {
        background: #fffdf8; border: 1px solid #e4dcc9; border-left: 4px solid #c1663f;
        border-radius: 12px; padding: 10px 8px; text-align: center; margin-bottom: 8px;
    }
    .metric-label { color: #7a8b83; font-size: 0.78rem; }
    .metric-value { color: #145c52; font-size: 1.45rem; font-weight: 700; line-height: 1.2; }
    .metric-unit { color: #9aa79f; font-size: 0.74rem; }

    .timeline { background: #fffdf8; border: 1px solid #e4dcc9; border-radius: 14px; padding: 14px 16px; }
    .step-row { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-bottom: 1px dashed #ece4d3; }
    .step-row:last-child { border-bottom: none; }
    .step-icon { flex: 0 0 24px; height: 24px; border-radius: 50%; color: #fff; font-size: 0.8rem;
                 display: flex; align-items: center; justify-content: center; }
    .step-text { flex: 1; color: #33443e; font-size: 0.9rem; line-height: 1.5; }
    .step-time { color: #9a8874; font-size: 0.78rem; white-space: nowrap; }

    .spot-card { background: #fffdf8; border: 1px solid #e4dcc9; border-top: 4px solid #1f7a6b;
                 border-radius: 14px; padding: 16px; height: 100%; }
    .spot-name { color: #145c52; font-size: 1.05rem; font-weight: 700; margin-bottom: 4px; }
    .spot-meta { color: #c1663f; font-size: 0.78rem; margin-bottom: 8px; }
    .spot-desc { color: #4a5b54; font-size: 0.86rem; line-height: 1.65; }
    .spot-stay { display: inline-block; background: #e8f2ee; color: #145c52; border-radius: 8px;
                 padding: 4px 10px; font-size: 0.8rem; margin-top: 10px; }
    .spot-tip { color: #8a7a63; font-size: 0.8rem; margin-top: 8px; line-height: 1.55; }

    .status-card { border-radius: 12px; padding: 12px 14px; font-size: 0.84rem; line-height: 1.6; }
    .status-online { background: #e6f2ec; border: 1px solid #9bc9b4; color: #145c52; }
    .status-offline { background: #f7ebe0; border: 1px solid #e0b795; color: #8a4a26; }
    .itinerary-item { display: flex; gap: 12px; background: #fff; border: 1px solid #e4dcc9; border-left: 4px solid #1f7a6b; border-radius: 12px; padding: 10px 12px; margin-bottom: 8px; }
    .it-time { flex: 0 0 76px; color: #145c52; font-weight: 700; font-size: 0.95rem; }
    .it-period { display: block; color: #c1663f; font-size: 0.72rem; font-weight: 400; }
    .it-body { flex: 1; }
    .it-name { color: #2b3a36; font-weight: 600; font-size: 0.92rem; }
    .it-stay { color: #9a8874; font-size: 0.76rem; font-weight: 400; margin-left: 6px; }
    .it-tip { color: #6d7f78; font-size: 0.8rem; margin-top: 3px; line-height: 1.5; }
    .it-info { color: #2b6e8f; font-size: 0.76rem; margin-top: 3px; }
    .it-transport { color: #2b6e8f; font-size: 0.78rem; margin-top: 3px; }
    .day-title { color: #145c52; font-size: 1.05rem; margin: 16px 0 8px; }
    .it-replaced { color: #8a4a26; background: #f7ebe0; border-radius: 6px; padding: 3px 8px; font-size: 0.76rem; margin-top: 5px; }
    .emergency-box { background: #f7ebe0; border: 1px solid #e0b795; border-radius: 10px; padding: 10px 12px; font-size: 0.8rem; color: #8a4a26; line-height: 1.6; margin: 10px 0; }
    .footer { text-align: center; color: #9aa79f; font-size: 0.78rem; margin-top: 24px; }

    div[data-testid="stChatMessage"] { background: #fffdf8; border: 1px solid #e4dcc9; border-radius: 12px; }

    @media (max-width: 640px) {
        .hero { padding: 20px; border-radius: 16px; }
        .hero h1 { font-size: 1.5rem; }
        .metric-value { font-size: 1.2rem; }
        .step-text { font-size: 0.84rem; }
        .spot-card, .home-card { padding: 12px; }
        .it-time { flex: 0 0 58px; }
        .it-name { font-size: 0.86rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("senior_mode", False):
    st.markdown(
        """
        <style>
        html { font-size: 20px; }
        .block-container { font-size: 1.15rem; }
        .hero h1 { font-size: 2.2rem; }
        .hero p { font-size: 1.15rem; }
        .home-card h3, .section-title { font-size: 1.5rem; }
        .home-card p, .step-text, .spot-desc, .it-name { font-size: 1.1rem; }
        .it-tip, .it-transport, .it-info, .caption, .metric-label { font-size: 1rem; }
        .metric-value { font-size: 1.9rem; }
        button, .icon-btn { font-size: 1.1rem !important; min-height: 52px; }
        input, select { font-size: 1.1rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# 数据加载（失败也给出提示，不崩溃）
# ---------------------------------------------------------------------------
try:
    guide = planner.get_planner()
except Exception as exc:  # pragma: no cover - 资料库缺失时
    st.error(i18n.t("data_error", LANG, error=exc))
    st.stop()

API_KEY = (os.getenv("OPENAI_API_KEY") or "").strip()
AI_ONLINE = bool(API_KEY)

# ---------------------------------------------------------------------------
# 侧边栏：全局保留语言切换、适老化、模式导航、服务状态、资料库
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f"### {i18n.t('sidebar_header', LANG)}")
    st.selectbox(
        i18n.t("lang_label", LANG),
        options=list(i18n.LANG_CODES),
        format_func=lambda code: i18n.LANG_LABELS.get(code, code),
        key="lang",
        help=i18n.t("lang_help", LANG),
    )
    st.caption(i18n.t("default_lang_note", LANG))
    st.toggle(
        i18n.t("senior_mode", LANG),
        key="senior_mode",
        help=i18n.t("senior_mode", LANG),
    )
    st.divider()

    st.markdown(f"**{i18n.t('home_pick', LANG)}**")
    for code, glyph, text in (
        ("home", "⌂", i18n.t("home_back", LANG)),
        ("dual", "→", i18n.t("home_dual_title", LANG)),
        ("multi", "▦", i18n.t("home_multi_title", LANG)),
    ):
        label = f"{glyph} {text}"
        if st.button(label, key=f"nav_{code}", use_container_width=True,
                     type="primary" if VIEW == code else "secondary"):
            st.session_state.view = code
            st.rerun()

    st.divider()
    st.markdown(f"**{i18n.t('mode_title', LANG)}**")
    if AI_ONLINE:
        st.markdown(
            f'<div class="status-card status-online"><b>{i18n.t("mode_online", LANG)}</b><br>'
            f'{i18n.t("mode_online_desc", LANG)}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="status-card status-offline"><b>{i18n.t("mode_offline", LANG)}</b><br>'
            f'{i18n.t("mode_offline_desc", LANG)}</div>',
            unsafe_allow_html=True,
        )
    st.divider()
    st.markdown(f"**{i18n.t('sidebar_db', LANG)}**")
    st.caption(i18n.t("sidebar_db_count", LANG, n=len(guide.spots)))
    st.caption(i18n.t("sidebar_note", LANG))

# 语言切换后重新取一次，保证本次渲染全部使用新语言
LANG = i18n.normalize_lang(st.session_state.lang)
VIEW = st.session_state.view
T = lambda key, **kwargs: i18n.t(key, LANG, **kwargs)  # noqa: E731


def _macau_hero(heading: str, subtitle: str) -> str:
    """带中国澳门元素（大三巴牌坊 + 莲花 + 葡式波纹）的标题横幅。"""
    return f"""
    <div class="hero">
      <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap">
        <svg width="92" height="92" viewBox="0 0 100 100" aria-hidden="true">
          <path d="M18 88 Q50 76 82 88 L82 94 L18 94 Z" fill="#e7f4f0" opacity="0.9"/>
          <path d="M28 84 L28 40 L34 24 L40 40 L40 84 Z" fill="#e7f4f0"/>
          <path d="M60 84 L60 40 L66 24 L72 40 L72 84 Z" fill="#e7f4f0"/>
          <path d="M40 84 L40 34 L50 18 L60 34 L60 84 Z" fill="#ffffff" opacity="0.95"/>
          <rect x="45" y="46" width="10" height="16" rx="5" fill="#145c52" opacity="0.55"/>
          <rect x="30" y="56" width="6" height="10" rx="3" fill="#145c52" opacity="0.45"/>
          <rect x="64" y="56" width="6" height="10" rx="3" fill="#145c52" opacity="0.45"/>
          <path d="M50 12 L53 8 L50 4 L47 8 Z" fill="#f5c4b3"/>
        </svg>
        <div style="flex:1;min-width:220px">
          <h1>{heading}</h1>
          <p>{subtitle}</p>
          <span class="badge">{T('trilingual_badge')}</span>
          <span class="badge badge-warm">{T('mode_online') if AI_ONLINE else T('mode_offline')}</span>
        </div>
      </div>
    </div>
    """


def render_home() -> None:
    st.markdown(_macau_hero(T("home_heading"), T("home_subtitle")), unsafe_allow_html=True)
    st.markdown(f'<div class="home-pick">{T("home_pick")}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f'<div class="home-card"><div class="home-icon">→</div>'
            f'<h3>{T("home_dual_title")}</h3><p>{T("home_dual_desc")}</p></div>',
            unsafe_allow_html=True,
        )
        if st.button(T("home_enter"), key="enter_dual", use_container_width=True, type="primary"):
            st.session_state.view = "dual"
            st.rerun()
    with c2:
        st.markdown(
            f'<div class="home-card" style="border-top-color:#c1663f">'
            f'<div class="home-icon">▦</div>'
            f'<h3>{T("home_multi_title")}</h3><p>{T("home_multi_desc")}</p></div>',
            unsafe_allow_html=True,
        )
        if st.button(T("home_enter"), key="enter_multi", use_container_width=True):
            st.session_state.view = "multi"
            st.rerun()


def render_back() -> None:
    if st.button("← " + T("home_back"), key="back_home", use_container_width=True):
        st.session_state.view = "home"
        st.rerun()


def render_map(highlight_ids=None, order=None, itinerary=None, height=560) -> None:
    st.markdown(
        f'<div class="section-title">{T("map_title")}</div>', unsafe_allow_html=True
    )
    st.caption(T("map_caption"))
    html = mapview.build_map_html(
        list(guide.spots.values()), LANG,
        highlight_ids=highlight_ids, order=order, itinerary=itinerary,
    )
    st.components.v1.html(html, height=height, scrolling=True)


def render_chat() -> None:
    st.divider()
    st.markdown(f'<div class="section-title">{T("chat_title")}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="section-caption">'
        f'{T("chat_caption_online") if AI_ONLINE else T("chat_caption_offline")}</div>',
        unsafe_allow_html=True,
    )
    if not AI_ONLINE:
        st.info(T("offline_notice"))

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input(T("chat_placeholder"))
    if user_question:
        st.session_state.chat_messages.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.markdown(user_question)
        answer = (
            _online_answer(user_question) if AI_ONLINE
            else _offline_answer(user_question)
        )
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)
    if not AI_ONLINE:
        with st.expander(T("faq_title")):
            for item in i18n.get_faqs(LANG):
                st.markdown(f"**{item['q']}**")
                st.markdown(item["a"])
                st.markdown("---")


def _offline_answer(question: str) -> str:
    hit = i18n.match_faq(question, LANG)
    if hit:
        return f"**{hit['q']}**\n\n{hit['a']}"
    return i18n.t("no_answer", LANG)


def _online_answer(question: str) -> str:
    if requests is None:
        return _offline_answer(question)
    spot_summary = "；".join(
        f"{i18n.spot_name(spot, LANG)}（{i18n.spot_area(spot, LANG)}）"
        for spot in guide.spots.values()
    )
    prompts = {
        "zh": ("你是「中国澳门 AI 旅游向导」，请用简体中文简洁友好地回答游客问题。"
               f"景点资料：{spot_summary}。若超出范围，请引导使用路线规划或常见问题。"),
        "tw": ("你是「中國澳門 AI 旅遊向導」，請用繁體中文簡潔友善地回答遊客問題。"
               f"景點資料：{spot_summary}。若超出範圍，請引導使用路線規劃或常見問題。"),
        "en": ("You are the Macao AI Travel Guide (Macao, China). Answer briefly in English "
               f"using: {spot_summary}. If out of scope, point to the planner or FAQ."),
    }
    base_url = (os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={"model": model,
                  "messages": [{"role": "system", "content": prompts[LANG]},
                               {"role": "user", "content": question}],
                  "temperature": 0.4, "max_tokens": 600},
            timeout=12,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return f"{T('chat_error')}\n\n{_offline_answer(question)}"


def render_dual() -> None:
    render_back()
    st.markdown(_macau_hero(T("home_dual_title"), T("plan_caption")), unsafe_allow_html=True)

    spot_ids = [sid for sid, spot in guide.spots.items() if spot.get("type", "spot") == "spot"]
    spot_label = lambda sid: i18n.spot_name(guide.spots[sid], LANG)  # noqa: E731

    left, swap_col, right = st.columns([5, 1, 5])
    with left:
        origin = st.selectbox(T("from_label"), options=spot_ids, format_func=spot_label,
                              index=0, key="origin_spot")
    with swap_col:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        if st.button("⇄", help=T("swap_button"), use_container_width=True):
            current_origin = st.session_state.get("origin_spot", spot_ids[0])
            current_dest = st.session_state.get("dest_spot", spot_ids[-1])
            st.session_state["origin_spot"] = current_dest
            st.session_state["dest_spot"] = current_origin
            st.rerun()
    with right:
        destination = st.selectbox(T("to_label"), options=spot_ids, format_func=spot_label,
                                   index=len(spot_ids) - 1, key="dest_spot")

    if st.button(T("plan_button"), type="primary", use_container_width=True):
        st.toast(T("result_title"))

    route = guide.plan(origin, destination, LANG)
    if not route.get("ok"):
        st.warning(route.get("error", T("plan_error")))
    else:
        mode_label = T("mode_walk_bus") if route["mode"] == "walk_bus" else T("mode_walk")
        st.markdown(
            f"### {T('result_title')}  \n"
            f"**{i18n.spot_name(route['origin'], LANG)} → "
            f"{i18n.spot_name(route['destination'], LANG)}** "
            f"<span class='badge badge-warm'>{mode_label}</span>",
            unsafe_allow_html=True,
        )
        m1, m2, m3 = st.columns(3)
        m4, m5, _ = st.columns([2, 2, 3])
        for container, label, value, unit in (
            (m1, T("stat_total"), route["total_minutes"], T("min_unit")),
            (m2, T("stat_walk"), route["walk_minutes"], T("min_unit")),
            (m3, T("stat_bus"), route["bus_minutes"], T("min_unit")),
            (m4, T("stat_wait"), route["wait_minutes"], T("min_unit")),
            (m5, T("stat_transfers"), route["transfers"], T("transfer_unit")),
        ):
            with container:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-label">{label}</div>'
                    f'<div class="metric-value">{value}</div>'
                    f'<div class="metric-unit">{unit}</div></div>',
                    unsafe_allow_html=True,
                )
        step_icons = {"walk": "→", "wait": "◷", "board": "●", "bus": "▬", "alight": "◎"}
        step_colors = {"walk": "#1f7a6b", "wait": "#c1663f", "board": "#2b6e8f",
                       "bus": "#7a5aa0", "alight": "#145c52"}
        rows = [
            f'<div class="step-row">'
            f'<span class="step-icon" style="background:{step_colors[step["kind"]]}">'
            f'{step_icons[step["kind"]]}</span>'
            f'<span class="step-text">{step["text"]}</span>'
            f'<span class="step-time">{step["minutes"]} {T("min_unit")}</span></div>'
            for step in route["steps"]
        ]
        st.markdown(f"**{T('timeline_title')}**")
        st.markdown(f'<div class="timeline">{"".join(rows)}</div>', unsafe_allow_html=True)
        st.caption(T("route_disclaimer"))
        with st.expander(T("detail_toggle")):
            st.write(route["route_text"])
            st.success(route["summary"])

        st.markdown(f"**{T('stay_title')}**")
        s1, s2 = st.columns(2)
        for container, spot, label in (
            (s1, route["origin"], T("stay_origin")),
            (s2, route["destination"], T("stay_dest")),
        ):
            with container:
                st.markdown(
                    f'<div class="spot-card"><div class="spot-meta">{label}</div>'
                    f'<div class="spot-name">{i18n.spot_name(spot, LANG)}</div>'
                    f'<span class="spot-stay">{T("min_unit")} {spot["suggested_stay"]}</span></div>',
                    unsafe_allow_html=True,
                )
        st.markdown(f"**{T('spot_preview_title')}**")
        s3, s4 = st.columns(2)
        for container, spot in ((s3, route["origin"]), (s4, route["destination"])):
            with container:
                st.markdown(
                    f'<div class="spot-card">'
                    f'<div class="spot-name">{i18n.spot_name(spot, LANG)}</div>'
                    f'<div class="spot-meta">{i18n.spot_area(spot, LANG)} · '
                    f'{i18n.spot_category(spot, LANG)}</div>'
                    f'<div class="spot-desc">{i18n.spot_desc(spot, LANG)}</div>'
                    f'<div class="spot-tip"><b>{T("tip_label")}：</b>'
                    f'{i18n.spot_tip(spot, LANG)}</div></div>',
                    unsafe_allow_html=True,
                )

    st.divider()
    render_map(highlight_ids={origin, destination}, height=620)
    render_chat()


def render_multi() -> None:
    render_back()
    st.markdown(
        _macau_hero(T("home_multi_title"), planner.ITIN_TEXTS[LANG]["multi_caption"]),
        unsafe_allow_html=True,
    )

    IT = planner.ITIN_TEXTS[LANG]
    day_count = st.slider(IT["days_label"], min_value=1, max_value=7, value=3)
    comp_codes = list(planner.COMPANION_CODES)
    comp_labels = [IT["comp_" + code] for code in comp_codes]
    budget_codes = list(planner.BUDGET_CODES)
    budget_labels = [IT["budget_" + code] for code in budget_codes]
    pace_codes = list(planner.PACE_CODES)
    pace_labels = [IT["pace_" + code] for code in pace_codes]
    ic1, ic2, ic3 = st.columns(3)
    with ic1:
        chosen_comp = st.selectbox(IT["companions_label"], comp_labels)
    with ic2:
        chosen_budget = st.selectbox(IT["budget_label"], budget_labels)
    with ic3:
        chosen_pace = st.selectbox(IT["pace_label"], pace_labels)
    pref_codes = list(planner.PREFERENCE_CODES)
    pref_labels = [IT["pref_" + code] for code in pref_codes]
    chosen_prefs = st.multiselect(IT["preferences_label"], pref_labels, default=pref_labels[:2])
    companion = comp_codes[comp_labels.index(chosen_comp)]
    spending = budget_codes[budget_labels.index(chosen_budget)]
    rhythm = pace_codes[pace_labels.index(chosen_pace)]
    preferences = [code for code, label in zip(pref_codes, pref_labels) if label in chosen_prefs]

    if "itin_seed" not in st.session_state:
        st.session_state.itin_seed = 0
    params = (day_count, companion, tuple(preferences), spending, rhythm)
    if ("itinerary" not in st.session_state
            or st.session_state.get("itin_params") != params
            or st.session_state.get("itin_lang") != LANG):
        st.session_state.itin_params = params
        st.session_state.itin_lang = LANG
        st.session_state.itinerary = planner.generate_itinerary(
            day_count, companion, preferences, spending, rhythm, LANG, guide,
            seed=st.session_state.itin_seed,
        )

    icol1, icol2 = st.columns(2)
    for container, label in ((icol1, IT["generate_btn"]), (icol2, IT["replan"])):
        with container:
            if st.button(label, use_container_width=True, type="primary" if label == IT["generate_btn"] else "secondary"):
                st.session_state.itin_seed += 1
                st.session_state.itinerary = planner.generate_itinerary(
                    day_count, companion, preferences, spending, rhythm, LANG, guide,
                    seed=st.session_state.itin_seed,
                )
                st.rerun()

    itinerary = st.session_state.itinerary
    if itinerary.get("ok"):
        st.markdown(f"### {IT['itinerary_title'].format(days=day_count)}")
        st.caption(itinerary["meta"]["summary"])
        if itinerary["meta"]["note"]:
            st.caption(itinerary["meta"]["note"])
        st.markdown(
            f'<div class="emergency-box"><b>{IT["emergency_title"]}</b><br>'
            f'<span>{IT["emergency_caption"]}</span></div>',
            unsafe_allow_html=True,
        )
        for day in itinerary["days"]:
            st.markdown(
                f'<div class="day-title">{IT["day_title"].format(day=day["day"], zone=day["zone_name"])}</div>',
                unsafe_allow_html=True,
            )
            for item_index, item in enumerate(day["items"]):
                transport_html = (
                    f'<div class="it-transport">{IT["transport_label"]}：{item["transport"]}</div>'
                    if item["transport"] else ""
                )
                replaced_html = (
                    f'<div class="it-replaced">{item["replaced"]["text"]}</div>'
                    if item.get("replaced") else ""
                )
                st.markdown(
                    f'<div class="itinerary-item">'
                    f'<div class="it-time">{item["time"]}<span class="it-period">{item["period"]}</span></div>'
                    f'<div class="it-body"><div class="it-name">{item["name"]}'
                    f'<span class="it-stay">{IT["stay_unit"].format(minutes=item["stay"])}</span></div>'
                    f'<div class="it-info">{T("map_open_hours")}：{item.get("open_hours", "")} · '
                    f'{T("map_ticket")}：{item.get("ticket", "")}</div>'
                    f'<div class="it-tip">{item["tip"]}</div>'
                    f'{transport_html}{replaced_html}</div></div>',
                    unsafe_allow_html=True,
                )
                if item.get("replacement_error"):
                    st.caption(item["replacement_error"])
                if st.checkbox(
                    f'{IT["close_label"]}：{item["name"]}',
                    key=f'close_{day["day"]}_{item_index}_{item.get("spot_id")}',
                ):
                    st.session_state.itinerary = planner.replace_closed_spot(
                        st.session_state.itinerary, day["day"] - 1, item_index, LANG, guide,
                        seed=st.session_state.itin_seed + 100 + day["day"] * 10 + item_index,
                    )
                    st.session_state.itin_lang = LANG
                    st.rerun()
        st.caption(IT["emergency_note"])

        trip_order = [item.get("spot_id") for day in itinerary["days"] for item in day["items"]]
        render_map(highlight_ids=set(trip_order), order=trip_order, itinerary=itinerary, height=700)
        md = planner.export_itinerary_md(itinerary, LANG, guide)
        st.download_button(
            IT["export_itinerary"], data=md.encode("utf-8"),
            file_name=f"macao_itinerary_{LANG}.md", mime="text/markdown",
            use_container_width=True,
        )
    else:
        st.warning(itinerary.get("error", ""))
    render_chat()


# ---------------------------------------------------------------------------
# 视图分派
# ---------------------------------------------------------------------------
if VIEW == "dual":
    render_dual()
elif VIEW == "multi":
    render_multi()
else:
    render_home()
    render_chat()

st.markdown(f'<div class="footer">{T("footer")}</div>', unsafe_allow_html=True)
