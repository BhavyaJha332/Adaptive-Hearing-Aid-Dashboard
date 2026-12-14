
import streamlit as st
import random
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import datetime

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Adaptive Hearing Aid",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    color: #173B65;
    font-weight: 700;
}

h2, h3 {
    color: #244B73;
}

div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E2EAF3;
    padding: 18px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #52677D;
}

div[data-testid="stMetricValue"] {
    color: #173B65;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. SQLITE DATABASE
# =====================================================

DB_PATH = Path(__file__).with_name("hearing_aid.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS patient_profiles (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT NOT NULL DEFAULT '',
                age INTEGER NOT NULL DEFAULT 20,
                affected_ear TEXT NOT NULL DEFAULT 'Left',
                hearing_loss TEXT NOT NULL DEFAULT 'Not specified',
                updated_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS audio_preferences (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                output_device TEXT NOT NULL DEFAULT 'Wired Speaker',
                volume INTEGER NOT NULL DEFAULT 50,
                updated_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS device_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                connection_status TEXT,
                classification TEXT,
                rms REAL,
                dsp_mode TEXT,
                audio_output TEXT
            )
        """)


def load_profile_from_db():
    with get_connection() as connection:
        row = connection.execute(
            "SELECT name, age, affected_ear, hearing_loss FROM patient_profiles WHERE id = 1"
        ).fetchone()
    if row:
        return {"name": row[0], "age": row[1], "ear": row[2], "severity": row[3]}
    return {}


def save_profile_to_db(profile):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO patient_profiles
                (id, name, age, affected_ear, hearing_loss, updated_at)
            VALUES (1, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,
                age=excluded.age,
                affected_ear=excluded.affected_ear,
                hearing_loss=excluded.hearing_loss,
                updated_at=excluded.updated_at
        """, (
            profile["name"], profile["age"], profile["ear"],
            profile["severity"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))


def load_preferences_from_db():
    with get_connection() as connection:
        row = connection.execute(
            "SELECT output_device, volume FROM audio_preferences WHERE id = 1"
        ).fetchone()
    if row:
        return {"output": row[0], "volume": row[1]}
    return {"output": "Wired Speaker", "volume": 50}


def save_preferences_to_db(output, volume):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO audio_preferences (id, output_device, volume, updated_at)
            VALUES (1, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                output_device=excluded.output_device,
                volume=excluded.volume,
                updated_at=excluded.updated_at
        """, (output, volume, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


def save_reading_to_db(reading):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO device_readings
                (timestamp, connection_status, classification, rms, dsp_mode, audio_output)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            reading["timestamp"], reading["connection"], reading["classification"],
            reading["rms"], reading["dsp"], reading["output"]
        ))


def load_readings_from_db():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT timestamp, connection_status, classification, rms, dsp_mode, audio_output
            FROM device_readings ORDER BY id DESC
        """).fetchall()
    return [
        {"timestamp": r[0], "connection": r[1], "classification": r[2],
         "rms": r[3], "dsp": r[4], "output": r[5]}
        for r in rows
    ]


def clear_readings_from_db():
    with get_connection() as connection:
        connection.execute("DELETE FROM device_readings")


initialize_database()


# =====================================================
# 4. SESSION STATE INITIALIZATION
# =====================================================

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Overview"

if "device_data" not in st.session_state:
    st.session_state.device_data = {
        "connection": "Offline",
        "classification": "Waiting",
        "rms": 0.000,
        "dsp": "Standby",
        "output": "Not Selected"
    }

if "profile" not in st.session_state:
    st.session_state.profile = load_profile_from_db()

if "audio_preferences" not in st.session_state:
    st.session_state.audio_preferences = load_preferences_from_db()

# Stores every generated reading during the current app session.
if "reading_history" not in st.session_state:
    st.session_state.reading_history = load_readings_from_db()

# =====================================================
# 4. NAVIGATION FUNCTIONS
# =====================================================

def navigate_to(page):
    st.session_state.nav_page = page


# =====================================================
# 5. SIDEBAR
# =====================================================

st.sidebar.title("🎧 Hearing Assist")
st.sidebar.caption("Adaptive Hearing Aid System")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Patient Panel", "Researcher Panel", "Database Reviewer"],
    key="nav_page"
)

st.sidebar.divider()

st.sidebar.subheader("Device Status")
st.sidebar.info("Demo Mode")
st.sidebar.caption("ESP32 hardware integration pending")

# =====================================================
# 6. OVERVIEW PAGE
# =====================================================

if page == "Overview":

    st.title("Adaptive Hearing Aid")

    st.write(
        "Welcome to your intelligent hearing assistance "
        "and monitoring platform."
    )

    st.caption("SYSTEM OVERVIEW | DEMONSTRATION MODE")

    st.divider()

    # -----------------------------------------------
    # SYSTEM MONITORING
    # -----------------------------------------------

    st.subheader("System Monitoring")

    # Generate new simulated device readings
    if st.button("Generate New Device Reading 🔄"):

        st.session_state.device_data = {
            "connection": random.choice(
                ["Connected", "Offline"]
            ),
            "classification": random.choice(
                ["Clean Speech", "Noise"]
            ),
            "rms": round(
                random.uniform(0.005, 0.080), 3
            ),
            "dsp": random.choice(
                ["Active", "Noise Reduction", "Standby"]
            ),
            "output": random.choice(
                ["Speaker", "Earphone"]
            ),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Add this reading to the session history.
        st.session_state.reading_history.append(
            st.session_state.device_data.copy()
        )
        save_reading_to_db(st.session_state.device_data)

    # Read current device data
    data = st.session_state.device_data

    # DISPLAY MONITORING CARDS
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "ESP32 Connection",
        data["connection"]
    )

    c2.metric(
        "Sound Classification",
        data["classification"]
    )

    c3.metric(
        "RMS Energy",
        f'{data["rms"]:.3f}'
    )

    c4.metric(
        "Audio Output",
        data["output"]
    )

    st.metric(
        "DSP Operating Mode",
        data["dsp"]
    )

    st.caption(
        "SIMULATED DATA — Actual ESP32 measurements "
        "are not connected yet."
    )

    # -----------------------------------------------
    # DEVICE READING HISTORY AND CSV EXPORT
    # -----------------------------------------------

    st.divider()
    st.subheader("Device Reading History")

    history = st.session_state.reading_history

    if history:
        history_df = pd.DataFrame(history)
        history_df = history_df[
            ["timestamp", "connection", "classification", "rms", "dsp", "output"]
        ]

        st.write(f"Recorded readings in this session: **{len(history_df)}**")
        st.dataframe(history_df, use_container_width=True, hide_index=True)

        csv_data = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Reading History (CSV)",
            data=csv_data,
            file_name="hearing_aid_reading_history.csv",
            mime="text/csv"
        )

        if st.button("Clear Reading History"):
            st.session_state.reading_history = []
            clear_readings_from_db()
            st.success("Reading history cleared from SQLite.")
            st.rerun()
    else:
        st.info(
            "No readings have been saved yet. Select "
            "'Generate New Device Reading' above to create your first entry."
        )

    st.divider()

    # -----------------------------------------------
    # SYSTEM MODULES
    # -----------------------------------------------

    st.subheader("System Modules")

    left, right = st.columns(2)

    with left:
        with st.container(border=True):

            st.markdown("### 👤 Patient Interface")

            st.write(
                "Manage personal hearing preferences, "
                "audio output and recording settings."
            )

            st.button(
                "Patient Panel →",
                key="patient_shortcut",
                on_click=navigate_to,
                args=("Patient Panel",)
            )

    with right:
        with st.container(border=True):

            st.markdown("### 🔬 Researcher Interface")

            st.write(
                "Monitor TinyML classification, DSP operation, "
                "audio signals and system performance."
            )

            st.button(
                "Researcher Panel →",
                key="researcher_shortcut",
                on_click=navigate_to,
                args=("Researcher Panel",)
            )

    st.divider()

    # -----------------------------------------------
    # SYSTEM READINESS
    # -----------------------------------------------

    st.subheader("System Readiness")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Dashboard Interface**")
        st.progress(100)
        st.caption("Completed")

    with col2:
        st.markdown("**ESP32 Hardware Integration**")
        st.progress(0)
        st.caption("Pending hardware integration")

    st.info(
        "The dashboard is currently operating in Demo Mode. "
        "All generated device readings are simulated."
    )


# =====================================================
# 7. PATIENT PANEL
# =====================================================

elif page == "Patient Panel":

    st.title("👤 Patient Panel")

    st.write(
        "Manage your personal hearing profile "
        "and audio preferences."
    )

    st.divider()

    # -----------------------------------------------
    # USER PROFILE
    # -----------------------------------------------

    st.subheader("User Profile")

    saved_profile = st.session_state.profile

    name = st.text_input(
        "User Name",
        value=saved_profile.get("name", "")
    )

    age = st.number_input(
        "Age",
        min_value=1,
        max_value=120,
        value=saved_profile.get("age", 20)
    )

    ear = st.selectbox(
        "Affected Ear",
        ["Left", "Right", "Both"],
        index=["Left", "Right", "Both"].index(
            saved_profile.get("ear", "Left")
        )
    )

    severity_options = [
        "Not specified",
        "Mild",
        "Moderate",
        "Severe"
    ]

    severity = st.selectbox(
        "Reported Hearing Loss",
        severity_options,
        index=severity_options.index(
            saved_profile.get("severity", "Not specified")
        )
    )

    st.caption(
        "These are user-reported details, not a clinical "
        "diagnosis or hearing prescription."
    )

    if st.button("Save Profile"):

        st.session_state.profile = {
            "name": name,
            "age": age,
            "ear": ear,
            "severity": severity
        }

        save_profile_to_db(st.session_state.profile)
        st.success("Profile saved permanently in the local SQLite database.")

    st.divider()

    # -----------------------------------------------
    # AUDIO PREFERENCES
    # -----------------------------------------------

    st.subheader("Audio Preferences")

    saved_preferences = st.session_state.audio_preferences

    output = st.selectbox(
        "Preferred Audio Output",
        ["Wired Speaker", "Bluetooth Earphones"],
        index=["Wired Speaker", "Bluetooth Earphones"].index(
            saved_preferences.get("output", "Wired Speaker")
        )
    )

    volume = st.slider(
        "Preferred Volume",
        min_value=0,
        max_value=100,
        value=int(saved_preferences.get("volume", 50))
    )

    st.write("Selected output:", output)
    st.write("Preferred volume:", f"{volume}%")

    if st.button("Save Audio Preferences"):
        save_preferences_to_db(output, volume)
        st.session_state.audio_preferences = {"output": output, "volume": volume}
        st.success("Audio preferences saved permanently in SQLite.")

    st.caption(
        "Actual audio routing and volume control require "
        "ESP32 firmware integration."
    )

    st.divider()

    # -----------------------------------------------
    # AUDIO RECORDING
    # -----------------------------------------------

    st.subheader("Audio Recording")

    st.warning(
        "Recording is not connected yet. No audio is "
        "currently being recorded or saved."
    )

    col1, col2, col3 = st.columns(3)

    col1.button("▶ Start Recording", disabled=True)
    col2.button("⏸ Pause Recording", disabled=True)
    col3.button("⏹ Stop Recording", disabled=True)


# =====================================================
# 8. RESEARCHER PANEL
# =====================================================

elif page == "Researcher Panel":

    st.title("🔬 Researcher Panel")

    st.write(
        "Technical monitoring and performance analysis "
        "of the Adaptive Hearing Aid."
    )

    st.divider()

    # -----------------------------------------------
    # DEVICE MONITORING
    # -----------------------------------------------

    st.subheader("Device Monitoring")

    data = st.session_state.device_data

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "ESP32 Connection",
        data["connection"]
    )

    c2.metric(
        "Classification",
        data["classification"]
    )

    c3.metric(
        "RMS Energy",
        f'{data["rms"]:.3f}'
    )

    c4.metric(
        "DSP Mode",
        data["dsp"]
    )

    st.caption(
        "Device information is simulated until ESP32 integration."
    )

    st.divider()

    # -----------------------------------------------
    # TINYML CLASSIFICATION
    # -----------------------------------------------

    st.subheader("TinyML Classification")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Clean Speech Confidence",
            "94%"
        )
        st.progress(94)

    with col2:
        st.metric(
            "Noise Confidence",
            "6%"
        )
        st.progress(6)

    st.caption(
        "Illustrative confidence values. These are not "
        "actual CNN inference results."
    )

    st.divider()

    # -----------------------------------------------
    # AUDIO SIGNAL VISUALIZATION
    # -----------------------------------------------

    st.subheader("Audio Signal Monitoring")

    waveform = [
        random.uniform(-1, 1)
        for _ in range(100)
    ]

    waveform_df = pd.DataFrame({
        "Amplitude": waveform
    })

    st.line_chart(waveform_df)

    st.caption(
        "Simulated waveform — INMP441 microphone data "
        "will be integrated later."
    )

    st.divider()

    # -----------------------------------------------
    # PROCESSING PERFORMANCE
    # -----------------------------------------------

    st.subheader("Processing Performance")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Inference Latency",
        "18 ms"
    )

    c2.metric(
        "Noise Gate",
        "Enabled"
    )

    c3.metric(
        "DSP Processing",
        "Active"
    )

    st.caption(
        "Performance figures are illustrative, not measured "
        "from the current ESP32 firmware."
    )

    st.divider()

    # -----------------------------------------------
    # RESEARCH DATA LOG
    # -----------------------------------------------

    st.subheader("Research Data Log")

    research_history = st.session_state.reading_history

    if research_history:
        research_df = pd.DataFrame(research_history)
        research_df = research_df[
            ["timestamp", "connection", "classification", "rms", "dsp", "output"]
        ]

        st.dataframe(
            research_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Export Research Data as CSV",
            data=research_df.to_csv(index=False).encode("utf-8"),
            file_name="adaptive_hearing_aid_research_log.csv",
            mime="text/csv",
            key="research_csv_download"
        )
    else:
        st.info(
            "The research log is empty. Generate readings from the Overview page."
        )



# =====================================================
# 9. DATABASE REVIEWER (RESEARCHER SECTION)
# =====================================================

elif page == "Database Reviewer":

    st.title("🗄️ Database Reviewer")
    st.write(
        "Review information stored locally by the Adaptive Hearing Aid dashboard. "
        "This section is intended for research and system monitoring."
    )

    st.info(
        "Database Reviewer is a researcher-facing view. It currently has no login "
        "or password protection, so anyone who can open this dashboard can access it."
    )

    st.divider()

    # -----------------------------------------------
    # DATABASE STATUS
    # -----------------------------------------------

    st.subheader("Database Health")

    try:
        with get_connection() as connection:
            integrity_result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            table_names = [
                row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
                    "ORDER BY name"
                ).fetchall()
            ]

            counts = {}
            for table_name in table_names:
                # Table names come from SQLite's own schema, not user input.
                counts[table_name] = connection.execute(
                    f'SELECT COUNT(*) FROM "{table_name}"'
                ).fetchone()[0]

        st.success("SQLite database connection successful.")
        st.write("**Database file:**", str(DB_PATH.resolve()))
        st.write("**Integrity check:**", integrity_result)

        if counts:
            count_columns = st.columns(len(counts))
            for column, (table_name, record_count) in zip(count_columns, counts.items()):
                column.metric(
                    table_name.replace("_", " ").title(),
                    record_count
                )
        else:
            st.warning("No application tables were found in the database.")

    except sqlite3.Error as error:
        st.error(f"Could not inspect the database: {error}")
        table_names = []

    st.divider()

    # -----------------------------------------------
    # PATIENT PROFILE REVIEW
    # -----------------------------------------------

    st.subheader("Patient Profile Records")

    with get_connection() as connection:
        profile_df = pd.read_sql_query(
            """
            SELECT id, name, age, affected_ear, hearing_loss, updated_at
            FROM patient_profiles
            ORDER BY id
            """,
            connection
        )

    if not profile_df.empty:
        st.dataframe(profile_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Export Patient Profile (CSV)",
            data=profile_df.to_csv(index=False).encode("utf-8"),
            file_name="patient_profile_database.csv",
            mime="text/csv",
            key="reviewer_profile_csv"
        )
    else:
        st.info("No patient profile has been saved yet.")

    st.divider()

    # -----------------------------------------------
    # AUDIO PREFERENCES REVIEW
    # -----------------------------------------------

    st.subheader("Audio Preferences Records")

    with get_connection() as connection:
        preferences_df = pd.read_sql_query(
            """
            SELECT id, output_device, volume, updated_at
            FROM audio_preferences
            ORDER BY id
            """,
            connection
        )

    if not preferences_df.empty:
        st.dataframe(preferences_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Export Audio Preferences (CSV)",
            data=preferences_df.to_csv(index=False).encode("utf-8"),
            file_name="audio_preferences_database.csv",
            mime="text/csv",
            key="reviewer_preferences_csv"
        )
    else:
        st.info("No audio preferences have been saved yet.")

    st.divider()

    # -----------------------------------------------
    # DEVICE READINGS REVIEW
    # -----------------------------------------------

    st.subheader("Device Reading Records")

    with get_connection() as connection:
        readings_df = pd.read_sql_query(
            """
            SELECT id, timestamp, connection_status, classification,
                   rms, dsp_mode, audio_output
            FROM device_readings
            ORDER BY id DESC
            """,
            connection
        )

    if not readings_df.empty:
        filter_col1, filter_col2 = st.columns(2)

        classification_values = ["All"] + sorted(
            readings_df["classification"].dropna().astype(str).unique().tolist()
        )
        selected_classification = filter_col1.selectbox(
            "Filter by classification",
            classification_values,
            key="reviewer_classification_filter"
        )

        date_values = readings_df["timestamp"].dropna().astype(str).str[:10]
        available_dates = sorted(date_values.unique().tolist(), reverse=True)
        selected_date = filter_col2.selectbox(
            "Filter by date",
            ["All"] + available_dates,
            key="reviewer_date_filter"
        )

        filtered_df = readings_df.copy()

        if selected_classification != "All":
            filtered_df = filtered_df[
                filtered_df["classification"].astype(str) == selected_classification
            ]

        if selected_date != "All":
            filtered_df = filtered_df[
                filtered_df["timestamp"].astype(str).str.startswith(selected_date)
            ]

        st.write(
            f"Showing **{len(filtered_df)}** of **{len(readings_df)}** device readings."
        )
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

        st.download_button(
            "Export Filtered Device Readings (CSV)",
            data=filtered_df.to_csv(index=False).encode("utf-8"),
            file_name="device_readings_database.csv",
            mime="text/csv",
            key="reviewer_readings_csv"
        )
    else:
        st.info("No device readings have been saved yet.")

    st.caption(
        "This reviewer displays records already stored in SQLite. "
        "It does not create device measurements or modify database records."
    )



# =====================================================
# 10. FOOTER
# =====================================================

st.divider()

st.caption(
    "Adaptive Hearing Aid | Research Prototype | "
    "ESP32 + DSP + TinyML"
)
