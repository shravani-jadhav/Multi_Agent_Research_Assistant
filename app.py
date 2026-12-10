import re
import time

import streamlit as st

from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain


# Page setup

st.set_page_config(page_title="Research Mind", page_icon="🧠", layout="wide")

# name, description, icon, accent color
STEPS = [
    ("Search", "Finds recent sources on the web", "🔎", "#22D3EE"),
    ("Read", "Scrapes the best page in depth", "📖", "#A3E635"),
    ("Write", "Drafts the structured report", "✍️", "#FBBF24"),
    ("Critique", "Scores and reviews the draft", "🧐", "#F472B6"),
]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;700;800&family=DM+Sans:wght@400;500;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'DM Sans', sans-serif; }
.stApp {
    background:
        radial-gradient(900px 500px at 8% -10%, rgba(139, 92, 246, .45), transparent 60%),
        radial-gradient(800px 500px at 100% 0%, rgba(236, 72, 153, .30), transparent 60%),
        radial-gradient(700px 500px at 50% 110%, rgba(34, 211, 238, .22), transparent 60%),
        #140A2E;
    color: #F3EEFF;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 1050px; padding-top: 2.5rem; }

/* Hero */
.hero { text-align: center; margin-bottom: 1.6rem; }
.hero h1 {
    font-family: 'Sora', sans-serif; font-weight: 800; font-size: 3.6rem; margin: 0;
    background: linear-gradient(90deg, #22D3EE, #A78BFA 45%, #F472B6 80%, #FBBF24);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p { color: #C9BDEB; font-size: 1.1rem; margin-top: .4rem; }

/* Input + button */
.stTextInput input {
    background: rgba(255,255,255,.07); color: #fff; border: 1.5px solid rgba(167,139,250,.55);
    border-radius: 14px; padding: .85rem 1rem; font-size: 1.05rem;
}
.stTextInput input:focus { border-color: #22D3EE; box-shadow: 0 0 0 3px rgba(34,211,238,.25); }
.stTextInput label { color: #C9BDEB !important; }
.stButton > button {
    width: 100%; border: 0; border-radius: 14px; padding: .8rem 1rem; font-weight: 700; font-size: 1.05rem;
    color: #140A2E; background: linear-gradient(90deg, #22D3EE, #A78BFA, #F472B6);
}
.stButton > button:hover { filter: brightness(1.1); color: #140A2E; }
.stDownloadButton > button {
    border-radius: 12px; border: 1.5px solid #22D3EE; background: transparent; color: #22D3EE; font-weight: 700;
}

/* Progress bar */
.bar { height: 8px; background: rgba(255,255,255,.1); border-radius: 99px; overflow: hidden; margin: 1.2rem 0 1rem; }
.bar > div { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #22D3EE, #A3E635, #FBBF24, #F472B6); transition: width .5s ease; }

/* Pipeline */
.pipeline { display: flex; align-items: stretch; gap: 0; flex-wrap: wrap; }
.step {
    flex: 1 1 190px; padding: 1rem; border-radius: 18px; background: rgba(255,255,255,.05);
    border: 1.5px solid rgba(255,255,255,.12); opacity: .6; min-width: 170px;
}
.step .icon { font-size: 1.7rem; }
.step .name { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.15rem; margin-top: .3rem; }
.step .desc { color: #BDB0E0; font-size: .88rem; min-height: 2.5rem; }
.step .badge {
    display: inline-block; margin-top: .5rem; padding: .2rem .7rem; border-radius: 99px; font-size: .8rem;
    font-weight: 700; background: rgba(255,255,255,.12); color: #E5DCFF;
}
.step.running { opacity: 1; border-color: var(--c); box-shadow: 0 0 24px var(--c); animation: pulse 1.4s ease-in-out infinite; }
.step.running .badge { background: var(--c); color: #140A2E; }
.step.done { opacity: 1; border-color: var(--c); background: rgba(255,255,255,.08); }
.step.done .badge { background: var(--c); color: #140A2E; }
.step.error { opacity: 1; border-color: #FB7185; }
.step.error .badge { background: #FB7185; color: #140A2E; }
.link { flex: 0 0 22px; align-self: center; height: 3px; background: rgba(255,255,255,.18); }
.link.on { background: linear-gradient(90deg, #22D3EE, #F472B6); }
@keyframes pulse { 50% { box-shadow: 0 0 6px var(--c); } }
@media (prefers-reduced-motion: reduce) { .step.running { animation: none; } }
@media (max-width: 800px) { .link { display: none; } .step { margin-bottom: .6rem; } }

/* Results */
.stTabs [data-baseweb="tab"] { font-weight: 700; color: #C9BDEB; }
.stTabs [aria-selected="true"] { color: #22D3EE; }
.score {
    display: inline-block; padding: .6rem 1.4rem; border-radius: 16px; font-family: 'Sora', sans-serif;
    font-size: 2.2rem; font-weight: 800; color: #140A2E; background: linear-gradient(90deg, #FBBF24, #F472B6);
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# Helpers

def to_text(content) -> str:
    """Agent messages can be a string or a list of content blocks."""
    if isinstance(content, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


def pipeline_html(status, times) -> str:
    done = status.count("done")
    html = f'<div class="bar"><div style="width:{done / len(STEPS) * 100}%"></div></div>'
    html += '<div class="pipeline">'
    labels = {"waiting": "Waiting", "running": "Working...", "error": "Failed"}
    for i, (name, desc, icon, color) in enumerate(STEPS):
        s = status[i]
        label = f"Done in {times[i]:.1f}s" if s == "done" else labels[s]
        html += (
            f'<div class="step {s}" style="--c:{color}">'
            f'<div class="icon">{icon}</div><div class="name">{name}</div>'
            f'<div class="desc">{desc}</div><div class="badge">{label}</div></div>'
        )
        if i < len(STEPS) - 1:
            html += f'<div class="link {"on" if s == "done" else ""}"></div>'
    return html + "</div>"


# State
if "status" not in st.session_state:
    st.session_state.status = ["waiting"] * 4
    st.session_state.times = [0.0] * 4
    st.session_state.result = None

status = st.session_state.status
times = st.session_state.times


# Header + input

st.markdown(
    '<div class="hero"><h1>Research Mind</h1>'
    "<p>Type a topic. Four AI agents search, read, write and review it for you.</p></div>",
    unsafe_allow_html=True,
)

topic = st.text_input(
    "Research topic", placeholder="e.g. How AI is used in medical imaging, 2026")
start = st.button("Start research")

pipeline_box = st.empty()
message_box = st.empty()


def draw():
    pipeline_box.markdown(pipeline_html(status, times), unsafe_allow_html=True)


def run_step(i, fn):
    """Run one pipeline step and update the UI before and after it."""
    status[i] = "running"
    draw()
    t0 = time.time()
    try:
        out = fn()
    except Exception:
        status[i] = "error"
        draw()
        raise
    times[i] = time.time() - t0
    status[i] = "done"
    draw()
    return out


# Run the pipeline
if start:
    if not topic.strip():
        st.warning("Enter a research topic to begin.")
        draw()
    else:
        status[:] = ["waiting"] * 4
        times[:] = [0.0] * 4
        st.session_state.result = None
        try:
            search = run_step(0, lambda: to_text(build_search_agent().invoke({
                "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
            })["messages"][-1].content))

            scraped = run_step(1, lambda: to_text(build_reader_agent().invoke({
                "messages": [("user",
                              f"Based on the following search results about '{topic}', "
                              f"pick the most relevant URL and scrape it for deeper content.\n\n"
                              f"Search Results:\n{search}")]
            })["messages"][-1].content))

            research = f"SEARCH RESULTS : \n {search} \n\nDETAILED SCRAPED CONTENT : \n {scraped}"
            report = run_step(2, lambda: writer_chain.invoke(
                {"topic": topic, "research": research}))
            feedback = run_step(
                3, lambda: critic_chain.invoke({"report": report}))

            with open("report.md", "w", encoding="utf-8") as f:
                f.write(report)

            st.session_state.result = {
                "topic": topic, "search": search, "scraped": scraped,
                "report": report, "feedback": feedback,
            }
        except Exception as e:
            message_box.error(
                f"The pipeline stopped at the failed step: {e}\n\n"
                "Check your API keys in .env. If the message mentions a rate limit, wait a minute and try again."
            )
else:
    draw()


# Show results
res = st.session_state.result
if res:
    st.markdown("---")
    tab_report, tab_sources, tab_scraped, tab_critic = st.tabs(
        ["📄 Report", "🔎 Search results", "📖 Scraped content", "🧐 Critic review"]
    )

    with tab_report:
        st.markdown(res["report"])
        st.download_button("Download report (.md)",
                           res["report"], file_name="report.md", mime="text/markdown")

    with tab_sources:
        st.markdown(res["search"])

    with tab_scraped:
        st.markdown(res["scraped"])

    with tab_critic:
        match = re.search(
            r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", res["feedback"])
        if match:
            st.markdown(
                f'<div class="score">{match.group(1)} / 10</div>', unsafe_allow_html=True)
        st.markdown(res["feedback"])
