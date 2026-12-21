import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

from triage import classify, draft_reply, THRESHOLD, ROOT

DB_PATH = ROOT / "data" / "enquiries.db"
LOG_PATH = ROOT / "logs" / "triage_log.jsonl"
KB_PATH = ROOT / "data" / "knowledge_sheet.json"

st.set_page_config(page_title="Ilm Academy Dashboard", page_icon="🎓", layout="wide")


def connect_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS enquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT,
        message TEXT NOT NULL,
        category TEXT NOT NULL,
        urgency TEXT NOT NULL,
        spam_flag INTEGER NOT NULL,
        confidence REAL NOT NULL,
        draft_reply TEXT,
        disposition TEXT NOT NULL,
        approval_status TEXT NOT NULL DEFAULT 'Pending',
        created_at TEXT NOT NULL
    )""")
    con.commit()
    return con


def add_log(item):
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    import json
    record = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "event": "dashboard_enquiry_triaged", **item}
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def save_enquiry(name, email, message):
    result = classify(message)
    with KB_PATH.open(encoding="utf-8") as f:
        import json
        kb = json.load(f)
    reply = draft_reply(result, kb) if result["confidence"] >= THRESHOLD else None
    if result["confidence"] < THRESHOLD:
        disposition = "human_review_untouched"
    elif result["spam_flag"]:
        disposition = "spam_quarantine_no_reply"
    elif reply is None:
        disposition = "human_review_no_reply"
    else:
        disposition = "draft_for_human_approval"
    created_at = datetime.now(timezone.utc).isoformat()
    con = connect_db()
    cur = con.execute("""INSERT INTO enquiries
        (name,email,message,category,urgency,spam_flag,confidence,draft_reply,disposition,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (name.strip(), email.strip(), message.strip(), result["category"], result["urgency"],
         int(result["spam_flag"]), result["confidence"], reply, disposition, created_at))
    con.commit()
    enquiry_id = cur.lastrowid
    con.close()
    add_log({"id": enquiry_id, "name": name.strip(), "email": email.strip(), "message": message.strip(), **result,
             "draft_reply": reply, "disposition": disposition})
    return result, disposition


con = connect_db()
rows = con.execute("SELECT * FROM enquiries ORDER BY id DESC").fetchall()
con.close()

st.title("🎓 Ilm Academy")
st.subheader("Enquiry Triage Dashboard")
st.caption("Enquiries submitted through this dashboard are classified and saved in a local SQLite database. Replies are drafts only; nothing is sent automatically.")

# New enquiry intake
with st.expander("➕ Add a new enquiry", expanded=True):
    with st.form("new_enquiry_form", clear_on_submit=True):
        name = st.text_input("Customer name")
        email = st.text_input("Email (optional)")
        message = st.text_area("Enquiry message", placeholder="Example: What is the monthly fee?")
        submitted = st.form_submit_button("Process enquiry", type="primary")
        if submitted:
            if not name.strip() or not message.strip():
                st.error("Please enter the customer's name and enquiry message.")
            else:
                result, disposition = save_enquiry(name, email, message)
                st.success(f"Enquiry saved. Category: {result['category']} · Urgency: {result['urgency']} · Confidence: {result['confidence']:.0%}")
                if result["spam_flag"]:
                    st.warning("Flagged as spam. No reply drafted.")
                elif disposition.startswith("human_review"):
                    st.warning("Sent to human review. No reply drafted.")
                else:
                    st.info("A reply draft is ready for human approval. It has not been sent.")
                st.rerun()

# Refresh data after a new form submission or manual refresh
if st.button("🔄 Refresh dashboard"):
    st.rerun()

con = connect_db()
data = [dict(r) for r in con.execute("SELECT * FROM enquiries ORDER BY id DESC").fetchall()]
con.close()
df = pd.DataFrame(data)

if df.empty:
    total = spam = urgent = 0
else:
    total = len(df)
    spam = int(df["spam_flag"].sum())
    urgent = int((df["urgency"] == "high").sum())

c1, c2, c3 = st.columns(3)
c1.metric("Total Enquiries", total)
c2.metric("Spam Detected", spam)
c3.metric("Urgent Enquiries", urgent)

if not df.empty:
    st.markdown("### Enquiry overview")
    counts = df["category"].value_counts().rename_axis("Category").reset_index(name="Count")
    st.bar_chart(counts.set_index("Category"))

    st.markdown("### All enquiries")
    view = df[["id", "name", "email", "message", "category", "urgency", "spam_flag", "confidence", "disposition", "approval_status", "created_at"]].copy()
    view["spam_flag"] = view["spam_flag"].map({1: "Yes", 0: "No"})
    view["confidence"] = view["confidence"].map(lambda x: f"{x:.0%}")
    st.dataframe(view, use_container_width=True, hide_index=True)

    st.markdown("### Human review and reply drafts")
    pending = df[(df["draft_reply"].notna()) | (df["disposition"].str.startswith("human_review"))]
    if pending.empty:
        st.info("No enquiries currently need review.")
    else:
        for _, item in pending.iterrows():
            label = f"#{item['id']} · {item['name']} · {item['category']} · {item['approval_status']}"
            with st.expander(label):
                st.write("**Customer message:**", item["message"])
                if item["draft_reply"]:
                    st.write("**Draft reply (not sent):**")
                    st.write(item["draft_reply"])
                    st.caption("A human must review and send this reply outside this demo system.")
                else:
                    st.warning("No reply drafted. Human must handle this enquiry.")
                st.write("**Disposition:**", item["disposition"])
else:
    st.info("No enquiries yet. Add an enquiry above to populate the dashboard.")

st.caption("Demo note: the knowledge sheet contains fictional placeholder academy details. Replace them with verified institute information before using this with real customers.")
