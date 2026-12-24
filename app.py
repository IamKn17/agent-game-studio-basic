from pathlib import Path
import json
import socket
import subprocess
import sys
import time
from uuid import uuid4

import streamlit as st
from langgraph.types import Command

from studio_tools import PRESETS, build_package, compare_versions, load_versions, save_version
from workflow import MAX_ATTEMPTS, graph

PROJECT_ROOT = Path(__file__).parent
VERSIONS_DIR = PROJECT_ROOT / "accepted_games"
GAME_PORT = 8000
GAME_URL = f"http://localhost:{GAME_PORT}"

st.set_page_config(page_title="Avengers Game Studio", page_icon=":material/bolt:", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
    --hq-ink: #070b10;
    --hq-panel: #101820;
    --hq-line: #263544;
    --hq-red: #d32932;
    --hq-gold: #f1b943;
    --hq-cyan: #55c7da;
}
.stApp {
    background-color: var(--hq-ink);
    background-image: linear-gradient(rgba(85,199,218,.025) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(85,199,218,.025) 1px, transparent 1px),
                      radial-gradient(ellipse at 80% 0%, #18232b 0, transparent 42%);
    background-size: 36px 36px, 36px 36px, auto;
}
.stAppHeader {background: rgba(7,11,16,.86);}
.block-container {padding-top: 2rem; max-width: 1600px;}
h1, h2, h3 {font-family: 'Barlow Condensed', Impact, sans-serif !important; letter-spacing: .035em;}
h1 {font-size: 4.1rem !important; line-height: .96 !important;}
h2, h3 {color: var(--hq-gold) !important;}
p, label, [data-testid="stCaptionContainer"] {color: #c4d0d9;}
code, pre, [data-testid="stCode"] {font-family: 'IBM Plex Mono', monospace !important;}

.avengers-hero {
    isolation: isolate; position: relative; overflow: hidden; min-height: 235px;
    display: flex; align-items: center; justify-content: space-between; gap: 2rem;
    padding: clamp(1.5rem, 4vw, 3.2rem); margin: .3rem 0 2rem;
    border: 1px solid #354452; border-top: 3px solid var(--hq-red);
    background: linear-gradient(105deg, rgba(17,25,33,.98) 0%, rgba(12,18,24,.95) 58%, rgba(35,20,23,.95) 100%);
    box-shadow: 0 22px 70px rgba(0,0,0,.32), inset 0 1px rgba(255,255,255,.04);
    animation: command-arrive .8s cubic-bezier(.2,.8,.2,1) both;
}
.avengers-hero:before {
    content: ''; position: absolute; z-index: -1; inset: 0;
    background: linear-gradient(115deg, transparent 20%, rgba(241,185,67,.035) 50%, transparent 74%);
    transform: translateX(-100%); animation: scan-pass 7s 1s ease-in-out infinite;
}
.hero-copy {max-width: 720px;}
.hero-kicker, .hero-code, .hero-status, .section-kicker {
    font: 500 .72rem 'IBM Plex Mono', monospace; letter-spacing: .16em; text-transform: uppercase;
}
.hero-kicker {color: var(--hq-gold); margin: 0 0 .75rem;}
.hero-title {margin: 0 0 .65rem; color: #f5f7f8; font-family: 'Barlow Condensed', Impact, sans-serif; font-size: 4.1rem; font-weight: 700; line-height: .96; text-transform: uppercase;}
.hero-title span {color: var(--hq-red);}
.hero-copy p {font-size: 1rem; margin: 0; max-width: 40rem;}
.hero-readout {display: flex; align-items: center; gap: 1rem; flex: 0 0 auto;}
.reactor {
    width: 108px; aspect-ratio: 1; position: relative; display: grid; place-items: center;
    border: 1px solid rgba(85,199,218,.5); border-radius: 50%; color: var(--hq-cyan);
    font: 600 .65rem 'IBM Plex Mono', monospace; letter-spacing: .1em;
    box-shadow: 0 0 28px rgba(85,199,218,.12), inset 0 0 24px rgba(85,199,218,.08);
    animation: reactor-breathe 3.4s ease-in-out infinite;
}
.reactor:before, .reactor:after {content: ''; position: absolute; inset: 8px; border: 1px dashed rgba(241,185,67,.7); border-radius: 50%;}
.reactor:before {animation: reactor-spin 18s linear infinite;}
.reactor:after {inset: 21px; border-style: solid; border-color: rgba(85,199,218,.32);}
.hero-status {color: #aab9c4; line-height: 1.8; white-space: nowrap;}
.hero-status strong {display: block; color: #e8f0f4; font-size: .78rem;}
.hero-status i {display: inline-block; width: 7px; height: 7px; margin-right: .45rem; border-radius: 50%; background: #77d69b; box-shadow: 0 0 12px #77d69b;}
.section-kicker {color: var(--hq-cyan); margin: -.6rem 0 1rem;}

[data-testid="stVerticalBlockBorderWrapper"] {border-color: var(--hq-line); background: rgba(16,24,32,.7);}
[data-testid="stMetric"] {background: rgba(16,24,32,.8); border-color: var(--hq-line) !important;}
[data-testid="stMetricLabel"] {font-family: 'IBM Plex Mono', monospace; text-transform: uppercase; letter-spacing: .08em;}
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    border-radius: 2px; border-color: #8a3437; transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px); border-color: var(--hq-gold); box-shadow: 0 6px 20px rgba(211,41,50,.18);
}
[data-testid="stTextInput"] input, [data-testid="stSelectbox"] > div > div {
    border-color: #354452; background: #0d141b;
}
[data-testid="stTabs"] button[role="tab"] {font-family: 'IBM Plex Mono', monospace; text-transform: uppercase; font-size: .78rem;}
[data-testid="stExpander"] {border-color: var(--hq-line); background: rgba(16,24,32,.42);}
[data-testid="stGraphVizChart"] {filter: saturate(.9);}

@keyframes command-arrive {from {opacity: 0; transform: translateY(12px);} to {opacity: 1; transform: translateY(0);}}
@keyframes scan-pass {0%, 18% {transform: translateX(-100%);} 42%, 100% {transform: translateX(100%);}}
@keyframes reactor-spin {to {transform: rotate(360deg);}}
@keyframes reactor-breathe {50% {box-shadow: 0 0 42px rgba(85,199,218,.23), inset 0 0 32px rgba(85,199,218,.16);}}
@media (max-width: 650px) {
    .block-container {padding-top: 1rem;}
    .avengers-hero {min-height: 0; padding: 1.4rem;}
    .hero-readout {display: none;}
    .hero-title, h1 {font-size: 2.5rem !important;}
}
@media (prefers-reduced-motion: reduce) {
    *, *:before, *:after {scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important;}
}
</style>
<section class="avengers-hero" aria-label="Avengers Game Studio command center">
  <div class="hero-copy">
    <p class="hero-kicker">Avengers initiative // interactive division</p>
    <div class="hero-title" role="heading" aria-level="1">Assemble your <span>next game.</span></div>
    <p>Brief the agents. Shape the plan. Send a playable build into the field.</p>
  </div>
  <div class="hero-readout" aria-hidden="true">
    <div class="reactor">A.I. CORE</div>
    <div class="hero-status"><strong><i></i>Systems online</strong>DESIGN / BUILD / REVIEW<br>EARTH-616 // GAME LAB</div>
  </div>
</section>
""", unsafe_allow_html=True)

for key, default in {
    "thread_id": None, "active_request": "", "active_preferences": "",
    "revision_of": None, "plan_revision": 0, "saved_thread": None,
    "game_server": None, "game_name": "", "error": "",
}.items():
    st.session_state.setdefault(key, default)
ss = st.session_state


def config() -> dict:
    return {"configurable": {"thread_id": ss.thread_id}}


def snapshot() -> tuple[dict, tuple]:
    if not ss.thread_id:
        return {}, ()
    state = graph.get_state(config())
    return state.values, state.next


def show_state(values: dict, active: str) -> None:
    """Draw the graph and its state in the side panel."""
    nodes = {"design": "Designer", "approval": "Your approval",
             "develop": "Developer", "review": "Reviewer", "done": "Finished"}
    dot = ['digraph { bgcolor="transparent"; node [shape=box style="rounded,filled" '
           'fontcolor=white color="#4cc9f0" fillcolor="#15244a" width=1.7]; '
           'edge [color="#9fb0d8" fontcolor="#9fb0d8" fontsize=10];']
    for node, label in nodes.items():
        extra = ' fillcolor="#d7263d" color="#ffc845" penwidth=3' if node == active else ""
        dot.append(f'{node} [label="{label}"{extra}];')
    dot.append('design->approval; approval->develop [label="approve"]; '
               'approval->design [label="revise"]; develop->review; '
               'review->develop [label="fix"]; review->done; }')
    with panel.container(border=True):
        st.subheader("Graph state")
        st.graphviz_chart("".join(dot))
        if not values:
            st.caption("No mission yet. Create a game plan to start.")
            return
        st.write(f"**Current step:** {nodes.get(active, 'Idle')}")
        st.write(f"**Plan approved:** {'Yes' if values.get('human_approved') else 'No'}")
        st.write(f"**Attempt:** {values.get('attempt', 0)} of {MAX_ATTEMPTS}")
        st.write(f"**Accepted:** {'Yes' if values.get('accepted') else 'No'}")
        with st.expander("Full state"):
            trimmed = {k: v for k, v in values.items()
                       if k not in ("code", "review_history", "__interrupt__")}
            trimmed["code_characters"] = len(values.get("code", ""))
            trimmed["reviews"] = len(values.get("review_history", []))
            st.code(json.dumps(trimmed, indent=2, default=str), language="json", wrap_lines=True)


def run_graph(payload, running: str) -> None:
    """Start, resume or retry the graph, updating the panel after each node."""
    ss.error = ""
    try:
        with st.spinner("Agents are working..."):
            values, _ = snapshot()
            show_state(values or payload, running)
            for update in graph.stream(payload, config=config(), stream_mode="updates"):
                node = next(iter(update))
                values, pending = snapshot()
                if node != "__interrupt__":
                    show_state(values, pending[0] if pending else "done")
        values, pending = snapshot()
        if not pending and values.get("accepted") and ss.saved_thread != ss.thread_id:
            save_version(VERSIONS_DIR, values["code"], values, ss.active_request,
                         ss.active_preferences, ss.revision_of)
            ss.saved_thread = ss.thread_id
    except Exception as error:
        ss.error = f"The run stopped: {error}"


def start_mission(request: str, preferences: str, revision_of=None) -> None:
    ss.thread_id = uuid4().hex
    ss.active_request, ss.active_preferences = request, preferences
    ss.revision_of, ss.plan_revision = revision_of, 0
    run_graph({
        "game_request": request, "preferences": preferences, "spec": {},
        "design_feedback": "", "human_approved": False, "code": "",
        "accepted": False, "feedback": [], "attempt": 0, "review_history": [],
    }, "design")


def title_of(version: dict) -> str:
    return version["metadata"].get("spec", {}).get("title", version["id"])


def port_open() -> bool:
    with socket.socket() as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", GAME_PORT)) == 0


def stop_game_server() -> None:
    process = ss.game_server
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    ss.game_server = None


def launch(version: dict) -> None:
    stop_game_server()
    time.sleep(0.5)
    if port_open():
        st.error(f"Port {GAME_PORT} is already in use. Close the other server, then launch again.")
        return
    log_path = PROJECT_ROOT / "pygbag.log"
    with log_path.open("w", encoding="utf-8") as log:
        # -u writes output immediately, so the log is current if Pygbag fails.
        process = subprocess.Popen(
            [sys.executable, "-u", "-m", "pygbag", str(version["path"])],
            cwd=PROJECT_ROOT, stdout=log, stderr=subprocess.STDOUT,
        )
    ss.game_server, ss.game_name = process, title_of(version)

    def show_log() -> None:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        st.code("\n".join(lines[-25:]) or "Pygbag printed nothing.", language="text")

    with st.spinner("Starting the game server..."):
        for _ in range(120):
            if process.poll() is not None:
                st.error("Pygbag stopped early. Its last output:")
                show_log()
                return
            if port_open():
                st.success("Game server is running")
                return
            time.sleep(0.5)
    st.warning("The server has not answered after 60 seconds. Its last output:")
    show_log()


main_col, state_col = st.columns([2.3, 1], gap="large")
with state_col:
    panel = st.empty()
values, pending = snapshot()
show_state(values, pending[0] if pending else ("done" if values else ""))

with main_col:
    st.header("New mission")
    preset_name = st.selectbox("Game starter", list(PRESETS))
    preset = PRESETS[preset_name]
    game_request = st.text_input("What casual game should the agents build?",
                                 value=preset["request"], key=f"request-{preset_name}")
    preferences = st.text_input("How should the game feel and play?",
                                value=preset["preferences"], key=f"preferences-{preset_name}")
    if st.button("Create game plan", type="primary",
                 disabled=not game_request.strip() or not preferences.strip()):
        start_mission(game_request.strip(), preferences.strip())
        st.rerun()

    if ss.error:
        st.error(ss.error)

    if values.get("spec"):
        spec = values["spec"]
        st.header(spec.get("title", "Game plan"))
        with st.expander("Designer specification", expanded="approval" in pending):
            for field, content in spec.items():
                st.markdown(f"**{field.replace('_', ' ').capitalize()}**")
                if isinstance(content, list):
                    st.markdown("\n".join(f"- {item}" for item in content))
                else:
                    st.write(content)

    if "approval" in pending:
        revision = ss.plan_revision
        with st.form("plan_review"):
            change = st.text_input("What should the Designer change?",
                                   key=f"feedback_{ss.thread_id}_{revision}").strip()
            # Revise comes first so that pressing Enter never approves by accident.
            revise = st.form_submit_button("Revise plan")
            approve = st.form_submit_button("Approve plan", type="primary")
        if revise and not change:
            st.warning("Type what you want changed first.")
        elif revise:
            ss.plan_revision += 1
            run_graph(Command(resume={"approved": False, "feedback": change}), "design")
            st.rerun()
        elif approve and change:
            st.warning("Click Revise plan, or clear the box to approve.")
        elif approve:
            run_graph(Command(resume={"approved": True, "feedback": ""}), "develop")
            st.rerun()
    elif pending:
        if st.button("Retry from the last completed step"):
            run_graph(None, pending[0])
            st.rerun()
    elif values:
        if values["accepted"]:
            st.success("Accepted by Reviewer")
        else:
            st.warning(f"Not accepted after {MAX_ATTEMPTS} attempts")

    for review in values.get("review_history", []):
        outcome = "accepted" if review["accepted"] else "rejected"
        with st.expander(f"Attempt {review['attempt']}: {outcome}"):
            st.code(review["code"], language="python", line_numbers=True)
            for fix in review["feedback"]:
                st.write(f"- {fix}")

    versions = sorted(load_versions(VERSIONS_DIR),
                      key=lambda v: str(v["metadata"]["created_at"]), reverse=True)
    by_id = {v["id"]: v for v in versions}

    def label(version_id: str) -> str:
        return f"{title_of(by_id[version_id])} ({version_id})"

    def game_key(version_id: str) -> str:
        """Follow revision_of back to the first version of this game."""
        seen = set()
        while version_id in by_id and version_id not in seen:
            seen.add(version_id)
            parent = by_id[version_id]["metadata"].get("revision_of")
            if not parent:
                break
            version_id = parent
        return version_id

    if versions:
        st.header("Armory")
        gallery_tab, compare_tab = st.tabs(["Your games", "Compare versions"])

        with gallery_tab:
            selected_id = st.selectbox("Selected game version", list(by_id), format_func=label)
            selected = by_id[selected_id]
            metadata = selected["metadata"]
            st.caption(f"Created {metadata['created_at']}")

            scores = metadata.get("quality_scores", {})
            if scores:
                for column, (name, score) in zip(st.columns(len(scores)), scores.items()):
                    column.metric(name, f"{score}/5", border=True)
            for name, passed in metadata.get("checks", {}).items():
                st.write(f"{'✅' if passed else '⚠️'} {name}")

            left, middle, right = st.columns(3)
            if left.button("Launch game", type="primary"):
                launch(selected)
            middle.download_button("Download source", selected["code"],
                                   f"{selected_id}.py", "text/x-python", on_click="ignore")
            right.download_button("Download package", build_package(selected),
                                  f"{selected_id}.zip", "application/zip", on_click="ignore")

            change_request = st.text_input("What should change in this version?",
                                           key=f"revise_{selected_id}")
            if st.button("Create revision plan", disabled=not change_request.strip()):
                start_mission(f"{metadata['request']}\nRevision request: {change_request.strip()}",
                              metadata["preferences"], selected_id)
                st.rerun()

        with compare_tab:
            games = {}
            for version in versions:
                games.setdefault(game_key(version["id"]), []).append(version["id"])
            comparable = {key: ids for key, ids in games.items() if len(ids) > 1}
            if not comparable:
                st.info("Create a revision of a game to compare two of its versions.")
            else:
                key = st.selectbox("Game", list(comparable),
                                   format_func=lambda k: title_of(by_id[comparable[k][-1]]))
                ids = comparable[key]
                first, second = st.columns(2)
                old_id = first.selectbox("First version", ids, index=1,
                                         format_func=label, key=f"old_{key}")
                new_id = second.selectbox("Second version", [i for i in ids if i != old_id],
                                          format_func=label, key=f"new_{key}_{old_id}")
                older, newer = sorted([old_id, new_id])  # ids are timestamps
                diff = compare_versions(by_id[older], by_id[newer])
                st.code(diff or "No source changes.", language="diff")

    process = ss.game_server
    if process is not None and process.poll() is None:
        st.header(f"Now playing: {ss.game_name}")
        st.caption("The first load can take longer while the runtime is cached.")
        st.iframe(GAME_URL, height=720)
        if st.button("Stop game server"):
            stop_game_server()
            st.rerun()