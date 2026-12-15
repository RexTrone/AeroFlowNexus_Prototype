import json
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from ui.theme import apply_theme
from ui.dashboard import render_dashboard

from agents.orchestrator import investigate_operations
from ui.agent_center import render_agent_center


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AeroFlow Nexus",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parent

DATA_DIR = PROJECT_DIR / "data"


# =========================================================
# APPLY UI THEME
# =========================================================

apply_theme()


# =========================================================
# JSON DATA LOADER
# =========================================================

def load_json_data(filename):

    file_path = DATA_DIR / filename

    if not file_path.exists():

        st.warning(
            f"Data file not found: {filename}"
        )

        return []

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        # If JSON contains a list, return it
        if isinstance(data, list):
            return data

        # If JSON contains a dictionary with a data list
        if isinstance(data, dict):

            for possible_key in [
                "data",
                "records",
                "items"
            ]:

                if isinstance(
                    data.get(possible_key),
                    list
                ):
                    return data[possible_key]

            # Single dictionary record
            return [data]

        return []

    except json.JSONDecodeError:

        st.error(
            f"Invalid JSON format in {filename}"
        )

        return []

    except Exception as error:

        st.error(
            f"Unable to load {filename}: {error}"
        )

        return []


# =========================================================
# LOAD SIMULATION DATABASE
# =========================================================

flights = load_json_data("flights.json")

tasks = load_json_data("tasks.json")

resources = load_json_data("resources.json")

incidents = load_json_data("incidents.json")


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.html(
        """
        <div style="padding: 10px 5px 20px 5px;">
            <div style="
                color: #67E8F9;
                font-size: 12px;
                letter-spacing: 2px;
                font-weight: bold;
            ">
                AEROFLOW NEXUS
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 22px;
                font-weight: 800;
                margin-top: 4px;
            ">
                Operations Hub
            </div>
        </div>
        """
    )

    st.markdown("### Navigation")

    selected_page = st.radio(
        "Select a module",
        [
            "Command Center",
            "Flight Operations",
            "Resource Management",
            "AI Agent Center",
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    # System status panel
    st.markdown("### System Status")

    st.success("Simulation Engine: Active")

    st.info("AI Orchestrator: Available")

    st.caption(
        "Prototype environment • Simulated airport data"
    )


# =========================================================
# PAGE ROUTING
# =========================================================

if selected_page == "Command Center":

    render_dashboard(
        flights=flights,
        tasks=tasks,
        resources=resources,
        incidents=incidents,
        investigate_operations=investigate_operations
    )


elif selected_page == "Flight Operations":

    st.title("Flight Operations")

    st.caption(
        "Flight monitoring, schedule tracking and "
        "flight-level operational coordination."
    )

    if flights:

        st.dataframe(
            flights,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No flight data available.")


elif selected_page == "Resource Management":

    st.title("Resource Management")

    st.caption(
        "Airport resource allocation and availability."
    )

    if resources:

        st.dataframe(
            resources,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No resource data available.")


elif selected_page == "AI Agent Center":

    render_agent_center(
        investigate_operations=investigate_operations
    )