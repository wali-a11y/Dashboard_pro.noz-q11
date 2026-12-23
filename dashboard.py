"""Production Dashboard  |  التشغيل: streamlit run dashboard.py"""

import itertools
from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Production Dashboard", page_icon="🏭", layout="wide")

# تعريف التدرجات اللي بتستخدمها الأعمدة الزجاجية (SVG مخفي في الصفحة)
st.markdown("""
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <linearGradient id="gWhite" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity=".80"/>
      <stop offset="1" stop-color="#E9D5FF" stop-opacity=".20"/>
    </linearGradient>
    <linearGradient id="gWhiteHi" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="1" stop-color="#F5D0FE" stop-opacity=".88"/>
    </linearGradient>
    <linearGradient id="gPink" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFB3EA" stop-opacity=".85"/>
      <stop offset="1" stop-color="#F0529C" stop-opacity=".28"/>
    </linearGradient>
    <linearGradient id="gPinkHi" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFE3F7" stop-opacity="1"/>
      <stop offset="1" stop-color="#F472B6" stop-opacity=".9"/>
    </linearGradient>
  </defs>
</svg>
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* ===== الخلفية: ألوان بنفسجية متدرجة ===== */
.stApp {
    background-color: #1A0B3B;
    background-image:
        radial-gradient(rgba(255,255,255,.08) 1px, transparent 1.6px),
        linear-gradient(180deg, rgba(20,8,48,.55) 0%, rgba(20,8,48,.22) 45%, rgba(244,214,255,.16) 100%),
        linear-gradient(90deg, #4C1D95 0%, #7E22CE 9%, #C026D3 19%, #6D28D9 30%, #A78BFA 41%,
                               #7C3AED 52%, #DB2777 62%, #8B5CF6 72%, #6366F1 83%, #C084FC 92%, #7C3AED 100%) !important;
    background-size: 24px 24px, 100% 100%, 100% 100% !important;
    background-attachment: fixed !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
    background: rgba(20,8,48,.62) !important;
    backdrop-filter: blur(12px);
}

/* ===== الاتجاه ===== */
[data-testid="stMain"], [data-testid="stSidebarContent"] {direction: rtl; text-align: right;}
.js-plotly-plot, [data-testid="stDataFrame"], [data-testid="stSlider"] {direction: ltr;}

/* ===== العنوان ===== */
h1 {font-size: 1.7rem !important; font-weight: 600 !important; letter-spacing: .02em !important;
    direction: ltr; text-align: right;}
h2, h3 {letter-spacing: 0;}

/* ===== الكروت: زجاج شفاف ===== */
[data-testid="stMetric"] {
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18);
    border-radius: 14px; backdrop-filter: blur(10px);
}
[data-testid="stMetricValue"] {direction:ltr; text-align:right; font-size: clamp(1.2rem, 1.5vw, 1.7rem);}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
    white-space: normal !important; overflow: visible !important; text-overflow: clip !important;
}
[data-testid="stPlotlyChart"] {
    background: rgba(22,9,52,.46); border: 1px solid rgba(255,255,255,.16);
    border-radius: 18px; padding: 6px; backdrop-filter: blur(10px);
}
[data-testid="stAlert"], [data-testid="stAlertContainer"] {
    background: rgba(38,14,92,.55) !important; border-radius: 14px;
}
[data-testid="stAlert"] {border: 1px solid rgba(216,180,254,.45);}
[data-testid="stAlert"] *, [data-testid="stAlertContainer"] * {color: #F3EBFF !important;}
[data-testid="stDataFrame"] {
    border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,.16);
}
.stTabs [data-baseweb="tab-list"] {gap: 6px; flex-wrap: wrap;}
.stTabs [data-baseweb="tab"] {color: rgba(243,235,255,.82);}
.stTabs [aria-selected="true"] {color: #FFFFFF !important; font-weight: 600;}
.stTabs [data-baseweb="tab-highlight"] {background-color: #FFFFFF !important;}
[data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p, [data-testid="stMain"] [data-testid="stRadio"] label p {
    text-shadow: 0 1px 10px rgba(18,6,44,.75);
}

/* ===== الأعمدة الزجاجية (g-<لون>-<hl|x>-<رقم>) ===== */
[class*="st-key-g-"] .barlayer .point path {
    fill: url(#gWhite) rgba(255,255,255,.5) !important; fill-opacity: 1 !important;
    stroke: rgba(255,255,255,.55) !important; stroke-width: 1px !important;
}
[class*="st-key-g-pink"] .barlayer .point path {
    fill: url(#gPink) rgba(255,140,220,.6) !important; stroke: rgba(255,200,240,.65) !important;
}
[class*="st-key-g-multi"] .barlayer .trace:nth-child(2) .point path {
    fill: url(#gPink) rgba(255,140,220,.6) !important; stroke: rgba(255,200,240,.65) !important;
}
/* آخر عمود: أبيض مضيء */
[class*="st-key-g-"][class*="-hl-"] .barlayer .point:last-child path {
    fill: url(#gWhiteHi) #fff !important; stroke: rgba(255,255,255,.95) !important;
    filter: drop-shadow(0 0 9px rgba(255,255,255,.85));
}
[class*="st-key-g-pink"][class*="-hl-"] .barlayer .point:last-child path,
[class*="st-key-g-multi"][class*="-hl-"] .barlayer .trace:nth-child(2) .point:last-child path {
    fill: url(#gPinkHi) #ffd0f0 !important; stroke: rgba(255,230,248,.95) !important;
    filter: drop-shadow(0 0 9px rgba(255,150,225,.9));
}
</style>""", unsafe_allow_html=True)

# ---------- أعمدة الشيت ----------
DATE, MONTH, SHIFT, PLANT = "التاريخ", "السنة-الشهر", "الوردية", "المصنع"
DAY, MACHINE, MOLD = "اليوم", "الماكينة (مصنع-رقم)", "رقم العين (القالب)"
ITEM, MATERIAL, ROWTYPE = "وصف الصنف (موحد)", "اسم الخامة", "نوع الصف"
PIECES, GOOD, WASTE = "إجمالي العدد الصافي", "وزن المنتج السليم (كجم)", "إجمالي الهالك (كجم)"
ALLOWED, BAD = "هالك مسموح (كجم)", "هالك غير مسموح (كجم)"
OUTPUT, UNDER = "إجمالي مخرجات الماكينة (كجم)", "وزن تحت الفحص (كجم)"
W_ACT, W_STD = "وزن القطعة الفعلي (كجم)", "وزن القطعة المعياري (كجم)"
WASTE_PARTS = {
    "المصبات": "إجمالي المصبات (كجم)", "العصيان": "عصيان (كجم)",
    "المرفوض": "وزن المرفوض (كجم)", "المختبر": "وزن المختبر (كجم)",
    "المعيب": "معيب (كجم)", "الكتل": "كتل (كجم)",
    "بودرة النظافة": "بودرة نظافة (كجم)", "عينات خارجية": "وزن العينات الخارجية (كجم)",
}
FLAGS = ["علامة: نص اتصلّح", "علامة: عدد العيون صفر", "علامة: صافي سالب", "علامة: العداد غير سليم"]

# ---------- الألوان ----------
TEXT = "#F3EBFF"                      # نصوص الرسومات
GRID = "rgba(255,255,255,0.13)"
GLOW = "#C084FC"
WHITE_GLASS = "rgba(255,255,255,0.55)"    # بديل لو الـ CSS ما اشتغلش
PINK_GLASS = "rgba(255,140,220,0.65)"
LINE_A, LINE_B = "#F3E8FF", "#F472B6"     # خطوط الرسومات
DOTS = "#E9D5FF"
SEQ = ["#1E0B4D", "#4C1D95", "#7C3AED", "#C026D3", "#F472B6", "#FBCFE8", "#FFFFFF"]
TONES = {"white": WHITE_GLASS, "pink": PINK_GLASS}

_chart_ids = itertools.count()


# ---------- تحميل البيانات ----------
@st.cache_data(show_spinner="بقرأ الشيت… أول مرة بس بتاخد شوية")
def load(src):
    df = pd.read_excel(src)
    # الصف التاني في الشيت أسماء إنجليزية للأعمدة، مش بيانات
    if str(df.iloc[0, 0]) == "src_row":
        df = df.iloc[1:].reset_index(drop=True)
    df[DATE] = pd.to_datetime(df[DATE])
    text = [DATE, MONTH, SHIFT, PLANT, DAY, MACHINE, MOLD, ITEM, MATERIAL, ROWTYPE,
            "كود المصنع", "كود الصنف", "وصف الصنف", "كود الخامة"]
    for c in df.columns:
        if c in FLAGS or c == "يوم جمعة؟":
            df[c] = df[c].astype(str).str.lower().eq("true")
        elif c not in text:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in [MONTH, SHIFT, PLANT, DAY, MACHINE, MOLD, ITEM, MATERIAL, ROWTYPE]:
        df[c] = df[c].astype(str)
    return df


# ---------- دوال مساعدة ----------
def pct(a, b):
    return 100 * a / b if b else 0.0


def agg(df, by):
    g = df.groupby(by, as_index=False)[[PIECES, GOOD, WASTE, ALLOWED, BAD, OUTPUT]].sum()
    g["نسبة الهالك %"] = (100 * g[WASTE] / g[OUTPUT].where(g[OUTPUT] > 0)).round(2)
    g["نسبة غير المسموح %"] = (100 * g[BAD] / g[OUTPUT].where(g[OUTPUT] > 0)).round(2)
    return g


def show(fig, height=380, legend=True, bars=None, hl=False):
    """bars: None (مش أعمدة) | "white" | "pink" | "multi" (لونين حسب ترتيب السلسلة)
    hl: تمييز آخر عمود (أبيض مضيء)"""
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=50, b=10), showlegend=legend,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT),
        legend=dict(orientation="h", y=-0.18, title_text="", font_color=TEXT),
        title=dict(x=0.95, xanchor="right", font_size=16, font_color=TEXT),
        hoverlabel=dict(bgcolor="#2A1457", bordercolor=GLOW, font_color=TEXT),
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, automargin=True)
    key = None
    if bars:
        try:  # أركان مدوّرة لو إصدار plotly يدعمها
            fig.update_traces(marker_cornerradius=6, selector=dict(type="bar"))
        except ValueError:
            pass
        key = f"g-{bars}-{'hl' if hl else 'x'}-{next(_chart_ids)}"
    st.plotly_chart(fig, theme=None, key=key)


def top_bar(data, label, value, title, n=15, tone="white"):
    d = data.nlargest(n, value).iloc[::-1]          # الأكبر في الآخر = بيتميّز
    total = data[value].clip(lower=0).sum()
    is_pct = value.endswith("%")
    hover = "%{y}<br>%{x:.1f}%" if is_pct else "%{y}<br>%{x:,.0f} كجم<br>من الإجمالي: %{customdata}"
    share = None if is_pct else [f"{pct(v, total):.1f}%" for v in d[value]]
    fig = go.Figure(go.Bar(
        x=d[value], y=d[label], orientation="h", marker_color=TONES[tone], customdata=share,
        hovertemplate=hover + "<extra></extra>"))
    fig.update_layout(title_text=title)
    fig.update_yaxes(type="category")
    show(fig, height=max(300, 28 * len(d) + 90), legend=False, bars=tone, hl=True)


def table(data):
    cfg = {c: st.column_config.NumberColumn(format="%.0f")
           for c in [PIECES, GOOD, WASTE, ALLOWED, BAD, OUTPUT] if c in data}
    cfg |= {c: st.column_config.NumberColumn(format="%.1f%%")
            for c in data.columns if c.endswith("%")}
    st.dataframe(data, hide_index=True, column_config=cfg)


@st.cache_data(show_spinner="بجهّز ملف الإكسيل…")
def to_excel(data):
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        data.to_excel(writer, index=False, sheet_name="records")
        sheet = writer.sheets["records"]
        sheet.sheet_view.rightToLeft = True
        sheet.freeze_panes = "A2"
    return buf.getvalue()


# ---------- المصدر ----------
st.title("🏭 Production Dashboard")
default = Path(__file__).with_name("production_clean.xlsx")
upload = st.sidebar.file_uploader("ارفع شيت جديد (اختياري)", type="xlsx")
if upload is None and not default.exists():
    st.info("ارفع ملف production_clean.xlsx من القائمة الجانبية.")
    st.stop()
df = load(upload if upload is not None else str(default))

# ---------- الفلاتر ----------
st.sidebar.header("الفلاتر")
dmin, dmax = df[DATE].min().date(), df[DATE].max().date()
period = st.sidebar.date_input("الفترة", (dmin, dmax), min_value=dmin, max_value=dmax)
if len(period) != 2:
    st.info("اختار تاريخ البداية والنهاية.")
    st.stop()
f = df[df[DATE].between(pd.Timestamp(period[0]), pd.Timestamp(period[1]))]
for label, col in [("المصنع", PLANT), ("الوردية", SHIFT), ("الماكينة", MACHINE),
                   ("الصنف", ITEM), ("الخامة", MATERIAL)]:
    picked = st.sidebar.multiselect(label, sorted(df[col].unique()), placeholder="الكل")
    if picked:
        f = f[f[col].isin(picked)]
price = st.sidebar.number_input("سعر كيلو الخامة (جنيه) - اختياري", min_value=0.0, step=1.0)
if f.empty:
    st.warning("مفيش بيانات بالفلاتر دي.")
    st.stop()

# ---------- المؤشرات ----------
good, waste, bad, out = f[GOOD].sum(), f[WASTE].sum(), f[BAD].sum(), f[OUTPUT].sum()
k = st.columns(5)
k[0].metric("المنتج السليم (طن)", f"{good/1000:,.1f}", border=True)
k[1].metric("صافي القطع", f"{f[PIECES].sum():,.0f}", border=True)
k[2].metric("إجمالي الهالك (طن)", f"{waste/1000:,.1f}", border=True)
k[3].metric("نسبة الهالك", f"{pct(waste, out):.1f}%", border=True)
k[4].metric("هالك غير مسموح (طن)", f"{bad/1000:,.1f}", border=True)
if price:
    st.metric("تكلفة خامة الهالك غير المسموح (جنيه)", f"{bad*price:,.0f}", border=True,
              help="تقدير: الوزن × السعر، من غير خصم قيمة إعادة التدوير")

tabs = st.tabs(["📊 نظرة عامة", "♻️ الهالك", "⚙️ الماكينات", "📦 الأصناف والقوالب",
                "⚖️ الأوزان", "🕐 الورديات", "⛔ التوقفات", "🧹 جودة البيانات"])

# 1) نظرة عامة
with tabs[0]:
    m = agg(f, MONTH)
    machines = agg(f, MACHINE)
    items = agg(f, ITEM)
    if bad > 0:
        wm, wi = machines.loc[machines[BAD].idxmax()], items.loc[items[BAD].idxmax()]
        st.info(
            f"**أهم الملاحظات:** {pct(bad, waste):.0f}% من الهالك غير مسموح.  \n"
            f"أكبر ماكينة فيه: **{wm[MACHINE]}** ({pct(wm[BAD], bad):.1f}% منه).  \n"
            f"أكبر صنف فيه: **{wi[ITEM]}** ({pct(wi[BAD], bad):.1f}% منه).")
    a, b = st.columns(2)
    with a:
        fig = px.bar(m, x=MONTH, y=GOOD, title="المنتج السليم شهريًا (كجم)",
                     color_discrete_sequence=[WHITE_GLASS])
        fig.update_xaxes(type="category", title="")
        fig.update_yaxes(title="")
        show(fig, legend=False, bars="white", hl=True)
    with b:
        fig = px.line(m, x=MONTH, y=["نسبة الهالك %", "نسبة غير المسموح %"], markers=True,
                      title="اتجاه نسبة الهالك %", color_discrete_sequence=[LINE_A, LINE_B])
        fig.update_xaxes(type="category", title="")
        fig.update_yaxes(title="", rangemode="tozero")
        show(fig)
    st.subheader("مقارنة المصانع")
    table(agg(f, PLANT))

# 2) الهالك
with tabs[1]:
    parts = pd.DataFrame({"النوع": list(WASTE_PARTS),
                          "كجم": [f[c].sum() for c in WASTE_PARTS.values()]})
    a, b = st.columns(2)
    with a:
        top_bar(parts, "النوع", "كجم", "تصنيف الهالك (كجم)", n=len(parts))
    with b:
        long = agg(f, MONTH).melt(MONTH, [ALLOWED, BAD], "النوع", "كجم")
        fig = px.bar(long, x=MONTH, y="كجم", color="النوع",
                     title="تصنيف الهالك المسموح والغير مسموح شهري",
                     category_orders={"النوع": [ALLOWED, BAD]},
                     color_discrete_map={ALLOWED: WHITE_GLASS, BAD: PINK_GLASS})
        fig.update_xaxes(type="category", title="")
        fig.update_yaxes(title="")
        show(fig, bars="multi", hl=True)
    dim = st.radio("رتّب الهالك غير المسموح حسب", [ITEM, MACHINE, MOLD, MATERIAL], horizontal=True)
    top_bar(agg(f, dim), dim, BAD, f"أعلى 15 - {dim} (كجم)", tone="pink")

# 3) الماكينات
with tabs[2]:
    mm = agg(f, [MACHINE, MONTH])
    order = machines.sort_values("نسبة الهالك %", ascending=False)[MACHINE]
    heat = mm.pivot(index=MACHINE, columns=MONTH, values="نسبة الهالك %").reindex(order)
    cap = float(mm["نسبة الهالك %"].quantile(0.95)) if mm["نسبة الهالك %"].notna().any() else 1
    fig = px.imshow(heat, color_continuous_scale=SEQ, aspect="auto", zmin=0, zmax=cap or 1,
                    title="خريطة حرارية: نسبة الهالك % لكل ماكينة كل شهر",
                    labels=dict(x="", y="", color="%"))
    fig.update_xaxes(type="category")
    fig.update_yaxes(type="category")
    show(fig, height=max(350, 20 * len(heat) + 100), legend=False)
    st.caption("اللون متثبت عند أعلى 5% من القيم عشان الشواذ ما تغطيش على الباقي.")
    table(machines.sort_values(BAD, ascending=False))

# 4) الأصناف والقوالب
with tabs[3]:
    a, b = st.columns(2)
    with a:
        top_bar(items, ITEM, GOOD, "أعلى 15 صنف إنتاجًا (كجم)")
    with b:
        big = items[items[OUTPUT] >= items[OUTPUT].quantile(0.75)]
        top_bar(big, ITEM, "نسبة الهالك %", "أعلى نسبة هالك (ضمن أكبر ربع أصناف)", tone="pink")
    s = items[items[OUTPUT] > 0]
    fig = px.scatter(s, x=OUTPUT, y="نسبة الهالك %", hover_name=ITEM, log_x=True,
                     title="الأولوية: الأصناف اللي فوق على اليمين (إنتاج كبير وهالك عالي)",
                     color_discrete_sequence=[DOTS])
    fig.update_traces(marker=dict(size=9, opacity=0.7))
    fig.add_hline(y=pct(waste, out), line_dash="dot", line_color=LINE_B,
                  annotation_text="المتوسط", annotation_font_color=TEXT)
    show(fig, height=450, legend=False)
    st.subheader("القوالب")
    table(agg(f, [MOLD]).sort_values(BAD, ascending=False))

# 5) الأوزان
with tabs[4]:
    w = f[(f[ROWTYPE] == "PRODUCTION") & (f[W_STD] > 0) & (f[W_ACT] > 0) & (f[PIECES] > 0)].copy()
    if w.empty:
        st.info("مفيش بيانات أوزان بالفلاتر دي.")
    else:
        w["std_kg"] = w[W_STD] * w[PIECES]
        w["diff_kg"] = (w[W_ACT] - w[W_STD]) * w[PIECES]
        wi = w.groupby(ITEM, as_index=False)[["std_kg", "diff_kg", PIECES]].sum()
        wi["انحراف الوزن %"] = (100 * wi["diff_kg"] / wi["std_kg"]).round(2)
        over = wi.loc[wi["diff_kg"] > 0, "diff_kg"].sum()
        under = -wi.loc[wi["diff_kg"] < 0, "diff_kg"].sum()
        c = st.columns(3)
        c[0].metric("خامة زيادة عن المعياري (كجم)", f"{over:,.0f}", border=True)
        c[1].metric("وزن ناقص عن المعياري (كجم)", f"{under:,.0f}", border=True)
        c[2].metric("صافي الانحراف", f"{pct(over-under, wi['std_kg'].sum()):+.2f}%", border=True)
        a, b = st.columns(2)
        with a:
            top_bar(wi[wi["diff_kg"] > 0], ITEM, "diff_kg", "أصناف أعلى من الوزن المعياري (كجم)", tone="pink")
        with b:
            top_bar(wi[wi["diff_kg"] < 0].assign(n=lambda x: -x["diff_kg"]), ITEM, "n",
                    "أصناف أقل من الوزن المعياري - خطر جودة (كجم)")
        st.caption("الحساب: (الوزن الفعلي − المعياري) × صافي القطع، لصفوف الإنتاج بس.")

# 6) الورديات
with tabs[5]:
    sp = agg(f, [PLANT, SHIFT])
    plants = sorted(df[PLANT].unique())
    colors = dict(zip(plants, [WHITE_GLASS, PINK_GLASS]))
    a, b = st.columns(2)
    for box, col, title in [(a, GOOD, "المنتج السليم (كجم)"), (b, "نسبة الهالك %", "نسبة الهالك %")]:
        with box:
            fig = px.bar(sp, x=SHIFT, y=col, color=PLANT, barmode="group", title=title,
                         category_orders={PLANT: plants}, color_discrete_map=colors)
            fig.update_yaxes(title="")
            show(fig, bars="multi")
    days = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    ar = dict(zip(days, ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"]))
    dd = agg(f, DAY).set_index(DAY).reindex(days).dropna(how="all").reset_index()
    dd[DAY] = dd[DAY].map(ar)
    fig = px.bar(dd, x=DAY, y="نسبة الهالك %", title="نسبة الهالك حسب اليوم",
                 color_discrete_sequence=[WHITE_GLASS])
    show(fig, legend=False, bars="white")
    table(sp)

# 7) التوقفات
with tabs[6]:
    st.caption("الشيت مفيهوش مدة التوقف، فالأرقام دي عدد سجلات مش ساعات.")
    stop = f[ROWTYPE].isin(["STOP", "NO_OUTPUT"])
    c = st.columns(3)
    c[0].metric("سجلات توقف", f"{(f[ROWTYPE]=='STOP').sum():,}", border=True)
    c[1].metric("سجلات بدون إنتاج", f"{(f[ROWTYPE]=='NO_OUTPUT').sum():,}", border=True)
    c[2].metric("نسبتهم من كل السجلات", f"{pct(stop.sum(), len(f)):.1f}%", border=True)
    if stop.any():
        s = f[stop].groupby([MACHINE, ROWTYPE], as_index=False).size()
        order = s.groupby(MACHINE)["size"].sum().sort_values(ascending=False).index.tolist()
        fig = px.bar(s, x=MACHINE, y="size", color=ROWTYPE, title="حسب الماكينة",
                     category_orders={MACHINE: order, ROWTYPE: ["NO_OUTPUT", "STOP"]},
                     color_discrete_map={"NO_OUTPUT": WHITE_GLASS, "STOP": PINK_GLASS})
        fig.update_yaxes(title="عدد السجلات")
        fig.update_xaxes(title="", type="category")
        show(fig, height=420, bars="multi")
        t = f.assign(stop=stop).groupby(MONTH, as_index=False)["stop"].mean()
        t["stop"] *= 100
        fig = px.line(t, x=MONTH, y="stop", markers=True, title="نسبة سجلات التوقف شهريًا %",
                      color_discrete_sequence=[LINE_A])
        fig.update_xaxes(type="category", title="")
        fig.update_yaxes(title="", rangemode="tozero")
        show(fig, legend=False)

# 8) جودة البيانات
with tabs[7]:
    c = st.columns(len(FLAGS))
    for box, flag in zip(c, FLAGS):
        box.metric(flag.replace("علامة: ", ""), f"{f[flag].sum():,}",
                   f"{pct(f[flag].sum(), len(f)):.1f}% من السجلات", delta_color="off", border=True)
    no_std = f[(f["الوزن المعياري (كجم)"] == 0) & (f[GOOD] > 0)]
    if len(no_std):
        st.warning(f"{len(no_std):,} سجل فيه منتج سليم من غير وزن معياري.")
    flag = st.selectbox("اعرض السجلات اللي عليها", FLAGS, index=2)
    bad_rows = f[f[flag]]
    st.dataframe(bad_rows.head(1000), hide_index=True)
    st.download_button("⬇️ نزّل كل السجلات دي Excel",
                       to_excel(bad_rows),
                       "records_to_review.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
