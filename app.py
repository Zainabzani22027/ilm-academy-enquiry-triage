
import sqlite3
import json
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from triage import classify, draft_reply, THRESHOLD, ROOT


# =====================================================
# PATHS AND CONFIGURATION
# =====================================================

DB_PATH = ROOT / "data" / "enquiries.db"
LOG_PATH = ROOT / "logs" / "triage_log.jsonl"
KB_PATH = ROOT / "data" / "knowledge_sheet.json"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="Ilm Academy Enquiry Triage",
    page_icon="🎓",
    layout="wide"
)


# =====================================================
# DATABASE
# =====================================================

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    conn.execute("""
        CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            category TEXT,
            urgency TEXT,
            spam_flag INTEGER,
            confidence REAL,
            draft_reply TEXT,
            disposition TEXT,
            approval_status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)

    conn.commit()
    return conn


def add_log(event):
    event["timestamp"] = datetime.now(
        timezone.utc
    ).isoformat()

    with open(LOG_PATH, "a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")


def load_knowledge():
    try:
        with open(KB_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


# =====================================================
# ENQUIRY PROCESSING
# =====================================================

def save_enquiry(name, email, message):
    result = classify(message)

    knowledge = load_knowledge()
    reply = draft_reply(result, knowledge)

    category = result.get("category", "other")
    urgency = result.get("urgency", "normal")
    spam_flag = int(bool(result.get("spam_flag", False)))
    confidence = float(result.get("confidence", 0))

    if confidence < THRESHOLD:
        disposition = "human_review_untouched"
        reply = None

    elif spam_flag:
        disposition = "spam_quarantine_no_reply"
        reply = None

    elif not reply:
        disposition = "human_review_no_reply"

    else:
        disposition = "draft_for_human_approval"

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    conn = connect_db()

    cursor = conn.execute("""
        INSERT INTO enquiries (
            name,
            email,
            message,
            category,
            urgency,
            spam_flag,
            confidence,
            draft_reply,
            disposition,
            approval_status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
    """, (
        name,
        email,
        message,
        category,
        urgency,
        spam_flag,
        confidence,
        reply,
        disposition,
        created_at
    ))

    enquiry_id = cursor.lastrowid
    conn.commit()
    conn.close()

    add_log({
        "event": "dashboard_enquiry_triaged",
        "enquiry_id": enquiry_id,
        "name": name,
        "category": category,
        "urgency": urgency,
        "spam_flag": spam_flag,
        "confidence": confidence,
        "disposition": disposition,
        "approval_status": "Pending"
    })

    return result, reply, disposition


# =====================================================
# HUMAN APPROVAL
# =====================================================

def update_approval(enquiry_id, status):
    conn = connect_db()

    conn.execute("""
        UPDATE enquiries
        SET approval_status = ?
        WHERE id = ?
        AND approval_status = 'Pending'
    """, (status, enquiry_id))

    conn.commit()
    conn.close()

    add_log({
        "event": "human_review_decision",
        "enquiry_id": enquiry_id,
        "decision": status
    })


# =====================================================
# LOAD ENQUIRIES
# =====================================================

def get_enquiries():
    conn = connect_db()

    df = pd.read_sql_query("""
        SELECT *
        FROM enquiries
        ORDER BY id DESC
    """, conn)

    conn.close()
    return df


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("🎓 Ilm Academy")
st.sidebar.caption("AI Enquiry Triage System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "New Enquiry",
        "Human Review",
        "Action Logs"
    ]
)


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":

    st.title("📊 Enquiry Triage Dashboard")
    st.write(
        "Monitor incoming enquiries, spam detections "
        "and urgent admission requests."
    )

    df = get_enquiries()

    total = len(df)

    spam_count = (
        int(df["spam_flag"].sum())
        if total else 0
    )

    urgent_count = (
        int((df["urgency"].str.lower() == "high").sum())
        if total else 0
    )

    pending_count = (
        int((df["approval_status"] == "Pending").sum())
        if total else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Enquiries", total)
    col2.metric("Spam Detected", spam_count)
    col3.metric("Urgent Enquiries", urgent_count)
    col4.metric("Pending Review", pending_count)

    st.divider()

    st.subheader("Enquiry Categories")

    if total:
        category_counts = (
            df["category"]
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Count")
        )

        st.bar_chart(
            category_counts.set_index("Category")
        )

        st.subheader("Recent Enquiries")

        display_columns = [
            "id",
            "name",
            "category",
            "urgency",
            "spam_flag",
            "confidence",
            "approval_status",
            "created_at"
        ]

        st.dataframe(
            df[display_columns],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No enquiries received yet. "
            "Add an enquiry to see live dashboard data."
        )


# =====================================================
# NEW ENQUIRY
# =====================================================

elif page == "New Enquiry":

    st.title("📝 Submit New Enquiry")

    with st.form("enquiry_form"):

        name = st.text_input("Student Name")
        email = st.text_input("Email Address")
        message = st.text_area(
            "Enquiry Message",
            placeholder="Write the student's enquiry here..."
        )

        submitted = st.form_submit_button(
            "Submit and Analyse Enquiry",
            type="primary"
        )

    if submitted:

        if not name.strip() or not message.strip():
            st.error("Please enter student name and message.")

        else:
            try:
                result, reply, disposition = save_enquiry(
                    name.strip(),
                    email.strip(),
                    message.strip()
                )

                st.success("Enquiry successfully analysed!")

                st.subheader("Classification Results")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Category",
                    result.get("category", "other")
                )

                col2.metric(
                    "Urgency",
                    result.get("urgency", "normal")
                )

                col3.metric(
                    "Confidence",
                    f"{float(result.get('confidence', 0)):.0%}"
                )

                if result.get("spam_flag", False):
                    st.warning("Spam detected. No reply generated.")

                st.write("**Disposition:**", disposition)

                if reply:
                    st.subheader("Draft Reply")
                    st.info(reply)
                    st.warning(
                        "This reply requires human approval. "
                        "It has not been sent."
                    )

                elif not result.get("spam_flag", False):
                    st.warning(
                        "This enquiry requires manual human handling."
                    )

            except Exception as error:
                st.error(f"Enquiry processing error: {error}")


# =====================================================
# HUMAN REVIEW
# =====================================================

elif page == "Human Review":

    st.title("👤 Human Review and Approval")

    df = get_enquiries()

    if df.empty:
        st.info("No enquiries available for review.")

    else:

        pending = df[
            (df["approval_status"] == "Pending")
            &
            (
                df["draft_reply"].notna()
                |
                df["disposition"].astype(str).str.startswith(
                    "human_review"
                )
            )
        ]

        if pending.empty:
            st.success("No pending enquiries for human review.")

        else:

            st.write(
                f"Pending enquiries: **{len(pending)}**"
            )

            for _, item in pending.iterrows():

                with st.container(border=True):

                    st.subheader(
                        f"#{item['id']} · {item['name']}"
                    )

                    st.write(
                        f"**Category:** {item['category']}"
                    )

                    st.write(
                        f"**Urgency:** {item['urgency']}"
                    )

                    st.write(
                        f"**Student Message:** {item['message']}"
                    )

                    if item["draft_reply"]:

                        st.markdown("**Suggested Reply:**")
                        st.info(item["draft_reply"])

                        st.warning(
                            "Approval only changes the review status. "
                            "It does not send an email."
                        )

                        col1, col2 = st.columns(2)

                        with col1:
                            if st.button(
                                "Approve Draft",
                                key=f"approve_{item['id']}",
                                type="primary"
                            ):
                                update_approval(
                                    item["id"],
                                    "Approved"
                                )

                                st.success("Draft approved.")
                                st.rerun()

                        with col2:
                            if st.button(
                                "Reject Draft",
                                key=f"reject_{item['id']}"
                            ):
                                update_approval(
                                    item["id"],
                                    "Rejected"
                                )

                                st.warning("Draft rejected.")
                                st.rerun()

                    else:

                        st.warning(
                            "No automatic reply is available. "
                            "A human team member must handle this enquiry."
                        )


# =====================================================
# ACTION LOGS
# =====================================================

elif page == "Action Logs":

    st.title("📁 System Action Logs")

    if LOG_PATH.exists():

        try:
            logs = []

            with open(
                LOG_PATH,
                "r",
                encoding="utf-8"
            ) as file:

                for line in file:
                    if line.strip():
                        logs.append(json.loads(line))

            if logs:
                log_df = pd.DataFrame(logs)

                st.dataframe(
                    log_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No log entries available.")

        except (json.JSONDecodeError, OSError) as error:
            st.error(f"Could not read logs: {error}")

    else:
        st.info("No action log file found yet.")


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Ilm Academy Enquiry Triage System | "
    "Human approval required before sending replies. "
    "Knowledge sheet values are demonstration placeholders "
    "and must be verified before real-world use."
)
