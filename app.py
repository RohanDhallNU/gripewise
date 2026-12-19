import hashlib
import time
import pandas as pd
import streamlit as st
import gripewise_core as fc

st.set_page_config(page_title="Gripewise · Your race engineer for app reviews", page_icon="🏁", layout="wide",
                   initial_sidebar_state="expanded")

# Brand: Pit Red, Carbon, Paddock White, Deep Rosso, Radio Yellow (F1 race-engineer identity)
INK, TEAL, AMBER, ALARM, SLATE, PAPER = "#15151A", "#E10600", "#8B8B93", "#E10600", "#5A5A63", "#F4F1EC"
HIGHLIGHT, MIST, ROSSO = "#FFD400", "#ECE7DF", "#8B0A14"

LOGO = """<svg width="{s}" height="{s}" viewBox="0 0 110 100" xmlns="http://www.w3.org/2000/svg">
<g transform="skewX(-14) translate(22 0)">
<path d="M20 8 H96 V30 H44 V70 H70 V58 H58 V42 H96 V92 H20 Z" fill="{c}"/>
<rect x="12" y="44" width="30" height="5" fill="#F4F1EC"/><rect x="12" y="55" width="30" height="5" fill="#F4F1EC"/>
<rect x="70" y="42" width="14" height="16" fill="#E10600"/></g></svg>"""


def logo(size=40, color=INK):
    return LOGO.replace("{s}", str(size)).replace("{c}", color)


st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@1,700;1,800&family=Titillium+Web:wght@400;600;700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea {{ font-family: 'Titillium Web', system-ui, sans-serif; }}
.block-container {{ padding-top: 3.4rem; max-width: 1120px; }}
h1, h2, h3 {{ font-family: 'Barlow Condensed', sans-serif; font-style: italic; font-weight: 800; text-transform: uppercase; color: {INK}; letter-spacing: 0; }}
.stApp {{ background: radial-gradient(120% 90% at 60% 20%, #F6F3EE 0%, #E4DED5 100%); }}
.stButton > button[kind="primary"], .stDownloadButton > button {{ background: linear-gradient(180deg, #FF2A1A 0%, #E10600 55%, #B30500 100%); color: #fff; border: 0;
  border-radius: 4px; font-family: 'Barlow Condensed', sans-serif; font-style: italic; font-weight: 800; text-transform: uppercase; letter-spacing: .02em; font-size: 1.05rem;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.3), 0 6px 16px -4px rgba(225,6,0,.5); transform: skewX(-8deg); transition: transform .2s, box-shadow .2s; }}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button:hover {{ transform: skewX(-8deg) translateY(-2px); box-shadow: 0 10px 24px -4px rgba(225,6,0,.6); color: #fff; }}
[data-testid="stMetricValue"] {{ font-family: 'Barlow Condensed', sans-serif; font-style: italic; font-weight: 800; }}
[data-testid="stMetricLabel"] p {{ font-family: 'JetBrains Mono', monospace; text-transform: uppercase; letter-spacing: .12em; font-size: .72rem; }}
[data-testid="stSidebar"] {{ background: {PAPER}; border-right: 3px solid {INK}; }}
.gw-bar {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }}
.gw-brand {{ display: flex; align-items: center; gap: 8px; font: italic 800 1.7rem 'Barlow Condensed', sans-serif; color: {INK}; letter-spacing: .01em; text-transform: uppercase; }}
.gw-brand .dot {{ position: relative; }}
.gw-brand .dot::after {{ content: ""; position: absolute; left: 50%; top: .12em; width: .3em; height: .16em; background: {HIGHLIGHT};
  border-radius: 2px; transform: translateX(-50%) skewX(-12deg); }}
.gw-links a {{ color: {INK} !important; text-decoration: none; font-weight: 600; font-size: .9rem; margin-left: 18px;
  padding: 7px 14px; border-radius: 3px; border: 1px solid {INK}; background: #fff; }}
.gw-links a:hover {{ background: {INK}; color: #fff !important; }}
.gw-hero {{ position: relative; overflow: hidden; border-radius: 6px; padding: 44px 46px 40px; margin-bottom: 26px;
  background: radial-gradient(120% 140% at 80% 10%, #FFFFFF 0%, {PAPER} 50%, #E4DED5 100%); border: 1px solid #DDD6CC; border-top: 4px solid {TEAL};
  box-shadow: 0 1px 2px rgba(21,21,26,.06), 0 14px 30px -12px rgba(21,21,26,.18); }}
.gw-hero .eyebrow {{ font: 700 .78rem 'JetBrains Mono', monospace; letter-spacing: .2em; text-transform: uppercase; color: {ROSSO}; }}
.gw-hero h1 {{ font: italic 800 3.6rem/1 'Barlow Condensed', sans-serif; text-transform: uppercase; color: {INK}; letter-spacing: 0; margin: 12px 0 14px; max-width: 16ch; padding: 0; }}
.gw-hero mark {{ background: none; color: {TEAL}; padding: 0; }}
.gw-hero p {{ color: #3C3C44; font-size: 1.08rem; line-height: 1.55; max-width: 56ch; margin: 0; }}
.gw-hero .chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 20px; }}
.gw-hero .chips span {{ background: #fff; border: 1px solid {INK}; border-radius: 2px; padding: 5px 12px; transform: skewX(-8deg);
  font: 700 .74rem 'JetBrains Mono', monospace; text-transform: uppercase; letter-spacing: .08em; color: {INK}; }}
.gw-hero .art {{ position: absolute; right: 28px; top: 50%; transform: translateY(-50%); opacity: .95; }}
.gw-bubble {{ position: absolute; border-radius: 22px 22px 22px 6px; background: #C9D3D1; }}
.fp-title {{ display: none; }}
.fp-sub {{ color: {SLATE}; font-size: 1.05rem; max-width: 62ch; margin: .4rem 0 1.4rem; }}
.fp-steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 8px 0 18px; }}
.fp-step {{ border-top: 4px solid {TEAL}; padding: 14px 16px 14px; background: #fff; box-shadow: 0 10px 22px -12px rgba(21,21,26,.25); transition: transform .25s; }}
.fp-step:hover {{ transform: translateY(-4px); }}
.fp-step b {{ display: block; color: {INK}; font-size: 1.35rem; font-style: italic; font-weight: 800; text-transform: uppercase; margin-bottom: 4px; font-family: 'Barlow Condensed', sans-serif; }}
.fp-step span {{ color: {SLATE}; font-size: .92rem; }}
.fp-fix {{ background: radial-gradient(circle at top right, rgba(225,6,0,.22), transparent 55%), linear-gradient(145deg, #23232B 0%, #15151A 55%, #0D0D11 100%);
  color: #fff; border-radius: 6px; padding: 24px 28px; margin: 6px 0 18px; border-left: 8px solid {HIGHLIGHT};
  box-shadow: inset 0 1px 0 rgba(255,255,255,.08), 0 20px 40px -12px rgba(21,21,26,.5); }}
.fp-fix .lbl {{ color: {HIGHLIGHT}; font: 700 .78rem 'JetBrains Mono', monospace; letter-spacing: .16em; text-transform: uppercase; }}
.fp-fix .ttl {{ font: italic 800 2.2rem/1.05 'Barlow Condensed', sans-serif; text-transform: uppercase; margin: 6px 0 8px; }}
.fp-fix .why {{ color: #D2D2D8; font-size: 1rem; max-width: 70ch; }}
.fp-fix .step {{ margin-top: 12px; background: rgba(255,255,255,.08); border-radius: 10px; padding: 10px 14px; }}
.fp-head {{ font-size: 1.15rem; font-weight: 700; color: {INK}; margin: 0 0 12px; font-family: 'Barlow Condensed', sans-serif; }}
.fp-pain {{ border-left: 4px solid {INK}; padding: 6px 0 6px 14px; margin: 0 0 16px; }}
.fp-pain .t {{ font-weight: 800; color: {INK}; font-size: 1.05rem; }}
.fp-pain .m {{ color: {SLATE}; font-size: .9rem; margin: 2px 0 4px; }}
.fp-pain.p1 {{ border-left-color: {TEAL}; }}
.fp-pain .q {{ color: #3C3C44; font-style: italic; font-size: .93rem; }}
.fp-urgent {{ border-left: 4px solid {ALARM}; background: #FFF3F2; border-radius: 0 10px 10px 0; padding: 10px 14px; margin-bottom: 10px; }}
.fp-urgent .o {{ color: {ALARM}; font-weight: 700; font-size: .85rem; }}
.fp-note {{ color: {SLATE}; font-size: .88rem; }}
.fp-err {{ border-left: 4px solid {ALARM}; background: #FFF3F2; border-radius: 0 12px 12px 0; padding: 14px 18px; }}
.fp-err b {{ color: {ALARM}; display: block; font-size: 1.05rem; margin-bottom: 4px; }}
.fp-preview {{ border: 1px dashed #B5ADA2; border-radius: 6px; padding: 16px; margin: 14px 0 16px; background: #FCFBF8; }}
.fp-preview .tag {{ color: {SLATE}; font-weight: 700; font-size: .85rem; }}
.fp-mini {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }}
.fp-mini span {{ background: {PAPER}; border: 1px solid #D9D2C7; border-radius: 2px; padding: 4px 12px; font-size: .85rem; color: {INK}; }}
.gw-foot {{ margin-top: 40px; padding-top: 16px; border-top: 3px solid {INK}; color: {SLATE}; font-size: .85rem; }}
.gw-foot a {{ color: {ROSSO} !important; }}
@media (max-width: 760px) {{ .fp-steps {{ grid-template-columns: 1fr; }} .gw-hero {{ padding: 30px 24px; }}
  .gw-hero h1 {{ font-size: 2.1rem; }} .gw-hero .art {{ display: none; }} .gw-links {{ display: none; }} }}
</style>""", unsafe_allow_html=True)


def esc(s):
    return str(s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@st.cache_data(show_spinner=False)
def sample_bytes():
    with open("sample_reviews.csv", "rb") as f:
        return f.read()


@st.cache_resource
def result_cache():
    return {}   # shared across visitors: the same input is only analysed once (saves the free AI quota)


def show_error(msg, fix=""):
    st.markdown(f'<div class="fp-err"><b>{esc(msg)}</b>{esc(fix)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- header
st.markdown(f"""<div class="gw-bar"><div class="gw-brand">{logo(38)}<span>Gripewise</span></div>
<div class="gw-links"><a href="https://gripewise.vercel.app" target="_blank">Website</a><a href="https://rohandhall.substack.com" target="_blank">Newsletter</a></div></div>
<div class="gw-hero"><div class="art"><svg width="300" height="250" viewBox="0 0 320 267" xmlns="http://www.w3.org/2000/svg">
<path d="M277,40 282,38 283,40 283,44 278,44ZM306,24 306,32 300,46 290,60 277,76 255,96 246,101 226,110 212,114 194,116 172,116 170,115 149,114 146,114 142,117 137,117 131,114 120,111 91,107 72,102 61,102 56,104 44,118 36,136 34,147 36,154 38,160 38,173 36,184 34,188 30,194 26,204 26,214 30,230 35,241 42,248 43,254 41,256 27,255 20,250 19,240 17,234 14,212 14,193 16,170 24,136 26,126 32,115 38,106 42,96 46,92 70,96 90,98 113,98 125,101 140,101 153,99 168,99 182,102 200,101 210,96 214,91 217,86 217,70 212,58 211,52 212,50 222,41 258,16 266,13 272,14 273,15 271,23 270,34 274,38 274,44 280,48 284,48 286,45 286,40 284,36 284,31 282,28 282,26 284,24 289,22 300,22ZM308,22 300,18 290,18 282,20 278,26 275,26 274,22 276,18 276,13 274,11 271,10 266,10 256,13 221,37 208,50 208,58 214,74 214,85 210,92 205,96 200,98 186,98 168,96 154,96 141,98 124,98 106,94 80,94 46,88 43,90 40,94 36,104 32,108 24,125 20,138 14,167 10,194 10,212 14,234 16,240 16,252 22,256 32,259 42,259 46,254 46,248 38,238 32,226 30,214 30,204 32,196 38,188 42,176 42,160 38,147 39,136 44,123 56,108 61,106 69,106 88,110 124,116 137,120 142,120 148,117 156,117 172,120 194,120 212,117 229,112 244,106 259,97 268,89 284,73 298,56 310,34 310,26Z" fill="{INK}" fill-rule="evenodd"/><circle cx="277" cy="32" r="8" fill="{TEAL}"/></svg>
<div style="text-align:right;font:700 .62rem 'JetBrains Mono',monospace;letter-spacing:.2em;color:#5A5A63">CIRCUIT DE MONACO</div>
<div style="text-align:right;font:italic 800 1rem 'Barlow Condensed',sans-serif;color:{INK}">MONACO GRAND PRIX</div></div>
<div class="eyebrow">▶ Your race engineer for app reviews</div>
<h1>Hundreds of reviews. <mark>One call.</mark></h1>
<p>Gripewise reads every app review, ranks problems by how often and how badly they hurt, and flags where the app breaks its own promises. Then it makes one call: what to fix first.</p>
<div class="chips"><span>Fix-first ranking</span><span>Urgent case routing</span><span>Promise vs. reality</span><span>Competitor comparison</span></div>
</div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- sidebar inputs
with st.sidebar:
    st.markdown(f"<div class='gw-brand' style='font-size:1.2rem;margin-bottom:8px'>{logo(28)}<span>Gripewise</span></div>", unsafe_allow_html=True)
    st.header("Your reviews")
    source = st.radio("Which reviews should Gripewise read?",
                      ["Sample: PrizePicks vs. Underdog (Oct 2026)", "Upload my own CSV"],
                      help="The sample is 180 real App Store reviews of PrizePicks and its competitor Underdog, collected in October 2026.")
    st.caption("Start with the sample. Upload only if you have your own app’s reviews saved as a CSV file.")
    raw, fname = None, None
    if source.startswith("Sample"):
        raw, fname = sample_bytes(), "sample_reviews.csv"
    else:
        up = st.file_uploader("Reviews file (CSV)", type=None,
                              help="One review per row. Needs a review text column and a 1–5 star rating column. "
                                   "Optional: app name, date, title.")
        st.download_button("Download a blank template", "app,date,rating,title,text\n",
                           file_name="gripewise_template.csv", mime="text/csv")
        if up is not None:
            raw, fname = up.getvalue(), up.name

reviews, headlines, notes, load_error = None, [], [], None
if raw is not None:
    try:
        reviews, headlines, notes = fc.prepare(fc.load_csv(raw, fname))
    except fc.GripewiseError as e:
        load_error = e

with st.sidebar:
    if reviews is not None:
        apps = sorted(reviews["app"].unique().tolist(), key=lambda a: -int((reviews["app"] == a).sum()))
        my_app = st.selectbox("Your app", apps, help="The app you are responsible for. Problems are ranked for this app.")
        others = ["No competitor"] + [a for a in apps if a != my_app]
        comp = st.selectbox("Compare with (optional)", others, index=1 if len(others) > 1 else 0,
                            help="A competitor's reviews show whether a problem is yours or the whole industry's.")
        competitor = None if comp == "No competitor" else comp
        available = int((reviews["app"] == my_app).sum() + ((reviews["app"] == competitor).sum() if competitor else 0))
        top = min(fc.MAX_REVIEWS, available)
        limit = st.slider("How many reviews to read", min_value=min(fc.MIN_REVIEWS, top), max_value=top,
                          value=min(120, top), step=10 if top >= 20 else 1,
                          help="Drag to choose. A new number means a fresh analysis, which takes 1–2 minutes.")
        news = st.text_area("Headlines about your brand (optional)", "\n".join(headlines), height=140,
                            help="One per line. Gripewise compares what the brand promises in the news with what customers experience.")
        headlines = [h.strip() for h in news.splitlines() if h.strip()]
        go = st.button("Analyze reviews", type="primary", use_container_width=True)
    else:
        go = False

# ---------------------------------------------------------------- empty / error states
if load_error:
    show_error(load_error.message, " " + load_error.fix)
    st.stop()

key = None
if reviews is not None:
    key = hashlib.sha1(raw + f"|{my_app}|{competitor}|{limit}|{'|'.join(headlines)}".encode()).hexdigest()
cache = result_cache()

if go or st.session_state.pop("run_now", False):
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        api_key = ""
    if not api_key:
        show_error("The AI connection is not set up on this site.", " The site owner needs to add the AI key in the app settings.")
        st.stop()
    if key not in cache:
        sample = fc.pick_sample(reviews, my_app, competitor, limit)
        st.info(f"Reading {len(sample)} reviews. This takes about 1–2 minutes. Keep this tab open and don’t change any settings until it finishes.")
        bar = st.progress(0.0, text="Starting")
        _start = time.time()
        def progress(done, total, msg):
            bar.progress(min(done / max(total, 1), 1.0) * 0.85, text=f"{msg} ({int(time.time() - _start)}s)")
        try:
            cache[key] = fc.analyse(api_key, sample, headlines, my_app, competitor, progress)
        except fc.GripewiseError as e:
            bar.empty()
            show_error(e.message, " " + e.fix)
            st.stop()
        bar.empty()
    st.session_state["key"] = key

res = cache.get(st.session_state.get("key")) if st.session_state.get("key") == key else None

if res is None:
    st.markdown("""<div class="fp-steps">
      <div class="fp-step"><b>Lap 1 · Choose reviews</b><span>Use the sample, or upload a CSV of your own app’s reviews.</span></div>
      <div class="fp-step"><b>Lap 2 · Press Analyze</b><span>Gripewise reads every review, sorts it by where customers get stuck, and double-checks unsure calls.</span></div>
      <div class="fp-step"><b>Lap 3 · Get the call</b><span>The problem to fix first, with real quotes, urgent cases and who should own them.</span></div>
    </div>""", unsafe_allow_html=True)
    if reviews is None:
        st.info("Upload a CSV in the left panel to begin, or switch back to the sample.")
    else:
        st.markdown(f"<p class='fp-head'>{len(reviews)} real reviews are loaded and ready.</p>", unsafe_allow_html=True)
        st.button(f"Analyze {min(limit, len(reviews))} reviews now", type="primary",
                  on_click=lambda: st.session_state.update(run_now=True))
        st.caption("Takes about 1–2 minutes. You can change the app, competitor or number of reviews in the left panel first.")
        st.markdown("""<div class="fp-preview"><div class="tag">Example of what you will get</div>
          <div class="fp-fix" style="margin:8px 0 0"><div class="lbl">▶ Team radio · Box this lap · Fix this first</div><div class="ttl">Withdrawals slow or blocked</div>
          <div class="why">The top complaint by volume and severity: customers cannot get their money out, and many say they are leaving.</div>
          <div class="step"><b>Next step:</b> Audit the withdrawal queue and tell waiting customers how long it will take.</div></div>
          <div class="fp-mini"><span>Top 5 problems with real quotes</span><span>Urgent cases and who owns them</span><span>Brand promise vs. reality</span><span>You vs. a competitor</span><span>Tests to run next week</span></div>
        </div>""", unsafe_allow_html=True)
        with st.expander("Preview the reviews Gripewise will read"):
            st.dataframe(reviews[["app", "date", "rating", "title", "text"]].head(20), use_container_width=True, hide_index=True)
    for n in notes:
        st.caption(n)
    st.stop()

# ---------------------------------------------------------------- results
stats, rep, audit, table = res["stats"], res["report"], res["audit"], res["table"]
mine = stats["mine"]
ff = rep["fix_first"]
st.markdown(f"""<div class="fp-fix"><div class="lbl">▶ Team radio · Box this lap · Fix this first</div><div class="ttl">{esc(ff.get('title'))}</div>
<div class="why">{esc(ff.get('why'))}</div><div class="step"><b>Next step:</b> {esc(ff.get('first_step'))}</div></div>""",
            unsafe_allow_html=True)
st.markdown(f"**{esc(rep.get('headline'))}**")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Reviews read", f"{stats['tagged']}")
c2.metric(f"{stats['my_app']} rating", f"{mine['avg_rating']} ★",
          delta=(f"{round(mine['avg_rating'] - stats['comp']['avg_rating'], 2)} vs {stats['competitor']}" if stats["comp"] else None))
c3.metric("Negative reviews", f"{mine['pct_negative']}%")
c4.metric("Urgent cases", f"{len(stats['urgent'])}")

tabs = st.tabs(["Top problems", "Urgent cases", "Promise vs. reality", "Vs. competitor", "Next steps", "Checks & downloads"])

with tabs[0]:
    st.markdown('<p class="fp-head">Ranked by how many people it hurts, how badly, and how likely they are to leave</p>', unsafe_allow_html=True)
    for i, p in enumerate(stats["pains"], 1):
        quotes = "".join(f"<div class='q'>“{esc(q)}”</div>" for q in p["quotes"][:2])
        st.markdown(f"<div class='fp-pain{' p1' if i == 1 else ''}'><div class='t'>P{i} · {esc(p['label'])}</div>"
                    f"<div class='m'>{p['reviews']} reviews · severity {p['avg_severity']}/5 · {esc(p['stage'])} · owner: {esc(p['owner'])}</div>{quotes}</div>",
                    unsafe_allow_html=True)
    chart = pd.DataFrame({stats["my_app"]: mine["neg_by_stage"]}, index=fc.STAGES)
    if stats["comp"]:
        chart[stats["competitor"]] = pd.Series(stats["comp"]["neg_by_stage"])
    chart.index = [fc.STAGE_LABEL[s] for s in chart.index]
    st.markdown('<p class="fp-head">Where customers get stuck (% of each app’s reviews that are negative)</p>', unsafe_allow_html=True)
    st.bar_chart(chart, horizontal=True, stack=False, color=[TEAL, INK][:len(chart.columns)])

with tabs[1]:
    if not stats["urgent"]:
        st.success("No urgent cases this week.")
    for u in stats["urgent"]:
        st.markdown(f"<div class='fp-urgent'><div class='o'>Send to: {esc(u['owner'])} · severity {u['severity']}/5</div>"
                    f"<b>{esc(u['issue_summary'])}</b><div class='fp-note'>“{esc(u['evidence'])}” ({u['rating']}★ {esc(u['date'])})</div></div>",
                    unsafe_allow_html=True)

with tabs[2]:
    pv = rep.get("promise_vs_reality")
    if not pv:
        st.info("Add a few headlines about your brand in the left panel to see how the brand’s promises compare with customer experience.")
    else:
        a, b = st.columns(2)
        a.markdown(f"**What the brand promises**\n\n{pv.get('promise', '')}")
        b.markdown(f"**What customers experience**\n\n{pv.get('reality', '')}")
        st.markdown(f"**The gap:** {pv.get('gap', '')}\n\n**Recommendation:** {pv.get('recommendation', '')}")

with tabs[3]:
    cv = rep.get("competitor_view")
    if not cv:
        st.info("Pick a competitor in the left panel to see where you are winning and losing.")
    else:
        st.markdown(cv.get("summary", ""))
        a, b = st.columns(2)
        a.markdown("**Where you are losing**\n" + "".join(f"\n- {x}" for x in cv.get("losing_on", []) if x))
        b.markdown("**Where you are winning**\n" + "".join(f"\n- {x}" for x in cv.get("winning_on", []) if x))

with tabs[4]:
    if rep.get("ab_tests"):
        st.markdown('<p class="fp-head">Tests to run next week</p>', unsafe_allow_html=True)
        for t in rep["ab_tests"]:
            st.markdown(f"**{t.get('name', '')}**  \n{t.get('hypothesis', '')}  \n*Measure:* {t.get('metric', '')}")
    sr = rep.get("support_reply")
    if sr:
        st.markdown('<p class="fp-head">Ready-to-send support reply</p>', unsafe_allow_html=True)
        st.markdown(f"*For: {sr.get('issue', '')}*")
        st.code(sr.get("reply", ""), language=None, wrap_lines=True)

with tabs[5]:
    st.markdown(f"- **{stats['tagged']} of {stats['total']}** reviews were tagged by the AI.")
    if res["failed"]:
        st.markdown(f"- {len(res['failed'])} reviews could not be read by the AI ({res['failed'][0][1]}) and are marked for manual review.")
    st.markdown(f"- **Second opinion:** {audit['flagged']} unsure tags were re-checked by a second model; "
                f"{audit['override']} were corrected, {audit['agree']} confirmed.")
    for ex in audit["examples"][:5]:
        st.caption(f"{ex['id']}: changed from “{ex['before']}” to “{ex['after']}”. {ex['reason']}")
    for n in notes + res["notes"]:
        st.markdown(f"- {n}")
    st.markdown(f"- Finished in {res['seconds']} seconds.")
    out = table[["id", "app", "date", "rating", "title", "text", "funnel_stage", "theme", "sentiment", "severity",
                 "churn_risk", "urgent", "owner", "issue_summary", "evidence"]]
    d1, d2 = st.columns(2)
    d1.download_button("Download tagged reviews (CSV)", out.to_csv(index=False), "gripewise_tagged_reviews.csv", "text/csv",
                       use_container_width=True)
    d2.download_button("Download summary (Markdown)", fc.report_markdown(stats, rep, audit), "gripewise_summary.md",
                       "text/markdown", use_container_width=True)

st.markdown('<div class="gw-foot">Built by Rohan Dhall · <a href="https://gripewise.vercel.app" target="_blank">gripewise.vercel.app</a> · '
            '<a href="https://rohandhall.substack.com" target="_blank">Read the newsletter</a></div>', unsafe_allow_html=True)
