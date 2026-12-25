import html
import re
import sqlite3

import streamlit as st

import catalogue_v2 as catalogue

LABELS = {
    "ear_shape": "Ear shape", "ear_folds": "Ear folds",
    "left_ear_tear_hole": "Left ear cut, tear or hole",
    "right_ear_tear_hole": "Right ear cut, tear or hole",
    "scars": "Scars", "tail_condition": "Tail condition", "tusk_status": "Tusk status",
}
VIEWS = {"left_image": "LEFT", "right_image": "RIGHT", "front_image": "FRONT"}

st.set_page_config(page_title="INTELEX AI Elephant Catalogue", page_icon="🐘", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1040px; padding-top: 3rem;}
.head {background:#1f4235; color:#f7f5ec; padding:1.4rem 1.6rem; border-radius:8px;}
.head h1 {color:#f7f5ec; margin:0; padding:0; font-family:Georgia,serif;}
.head p {margin:.3rem 0 0;}
.badge {display:inline-block; margin:.8rem 0; padding:.35rem .9rem; border:2px solid #8a5a00;
        background:#fff1c7; color:#5c3c00; font-weight:700; border-radius:4px;}
.slot {border:2px dashed #8c928e; background:#ecebe4; border-radius:6px; height:150px;
       display:flex; flex-direction:column; align-items:center; justify-content:center;
       text-align:center; margin-bottom:1rem; color:#3f4642;}
.slot b {color:#1f4235; margin-bottom:.6rem;}
.attr {display:flex; justify-content:space-between; gap:1rem; padding:.55rem 0;
       border-bottom:1px solid #d5d6d0;}
.attr span:last-child {font-weight:600; text-align:right;}
</style>""", unsafe_allow_html=True)

BADGE = '<div class="badge">SIMULATED DATA</div>'


def image_slots(record=None):
    for column, (field, view) in zip(st.columns(3), VIEWS.items()):
        value = record[field] if record else "Not available"
        shown = "NOT AVAILABLE" if value.strip().lower() == "not available" else html.escape(value)
        column.markdown(f'<div class="slot"><b>{view} REFERENCE IMAGE</b>{shown}</div>',
                        unsafe_allow_html=True)


st.markdown('<div class="head"><h1>INTELEX AI</h1>'
            '<p>Individual Asian Elephant Identification — Elephant Catalogue</p>'
            '<p><small>Beyond Vision, Team 172, Milestone 2 Task 2</small></p></div>'
            + BADGE, unsafe_allow_html=True)

try:
    catalogue.create_catalogue()
except sqlite3.Error as error:
    st.error(f"The database could not be opened: {error}")
    st.stop()

add_tab, view_tab = st.tabs(["Add elephant record", "View elephant record"])

with add_tab:
    st.subheader("Reference image slots")
    image_slots()
    with st.form("entry"):
        elephant_id = st.text_input("Elephant ID", placeholder="ELE-SIM-001", key="new_id")
        st.subheader("Coded attributes")
        columns = st.columns(2)
        chosen = {}
        for position, (field, label) in enumerate(LABELS.items()):
            chosen[field] = columns[position % 2].selectbox(
                label, list(catalogue.CODES[field]), index=None,
                format_func=catalogue.CODES[field].get,
                placeholder="Choose a value", key=field)
        st.subheader("Sighting dates")
        dates = st.text_area("Fictional dates, YYYY-MM-DD, one per line",
                             placeholder="2026-12-20", key="dates")
        st.caption("Record type is fixed to SIMULATED DATA. Do not enter real sighting information.")
        saved = st.form_submit_button("Save record", type="primary")
    if saved:
        try:
            new_id = catalogue.add_elephant({
                "elephant_id": elephant_id, **chosen,
                **{field: "Not available" for field in VIEWS},
                "sighting_dates": [d for d in re.split(r"[,\s]+", dates) if d],
                "record_type": "SIMULATED DATA"})
            st.success(f"Record {new_id} saved. Open the View tab to check it.")
        except (ValueError, sqlite3.Error) as error:
            st.error(f"Record not saved. {error}")

with view_tab:
    try:
        ids = catalogue.list_ids()
        if not ids:
            st.info("No records yet. Add one in the Add elephant record tab.")
        else:
            picked = st.selectbox("Saved records", ids, key="picked")
            typed = st.text_input("Or retrieve by ID", key="lookup").strip()
            record = catalogue.get_elephant(typed or picked)
            if record is None:
                st.warning(f"No record found for {typed}.")
            else:
                st.header(record["elephant_id"])
                st.markdown(BADGE, unsafe_allow_html=True)
                image_slots(record)
                left, right = st.columns([3, 2], gap="large")
                left.subheader("Coded attributes")
                left.markdown("".join(
                    f'<div class="attr"><span>{label}</span>'
                    f'<span>{catalogue.CODES[field][record[field]]}</span></div>'
                    for field, label in LABELS.items()), unsafe_allow_html=True)
                right.subheader("Sighting dates")
                for day in record["sighting_dates"].split(","):
                    right.markdown(f"- {day}")
    except sqlite3.Error as error:
        st.error(f"Records could not be read: {error}")
