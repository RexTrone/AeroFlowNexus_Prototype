import os
import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from ui.components import render_section_header


# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

AUDIT_LOG_PATH = PROJECT_DIR / "logs" / "simulation_audit.json"


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_value(data, *keys, default=None):

    if not isinstance(data, dict):
        return default

    for key in keys:
        if key in data:
            return data[key]

    lower_data = {
        str(key).lower(): value
        for key, value in data.items()
    }

    for key in keys:
        if str(key).lower() in lower_data:
            return lower_data[str(key).lower()]

    return default


def get_report_text(result):

    if isinstance(result, str):
        return result

    if isinstance(result, dict):

        report = get_value(
            result,
            "report",
            "response",
            "analysis",
            "message",
            "content",
            default=None
        )

        if report is not None:
            return str(report)

    return None


def get_tool_activity(result):

    if not isinstance(result, dict):
        return []

    activity = get_value(
        result,
        "tool_activity",
        "tools_used",
        "activity",
        "tool_calls",
        default=[]
    )

    if isinstance(activity, list):
        return activity

    return []


def get_tool_name(activity, index):

    if isinstance(activity, dict):

        return get_value(
            activity,
            "tool",
            "tool_name",
            "name",
            default=f"Tool {index}"
        )

    return f"Tool {index}"


def get_tool_arguments(activity):

    if isinstance(activity, dict):

        return get_value(
            activity,
            "arguments",
            "input",
            "args",
        default={}
        )

    return {}


def get_tool_result(activity):

    if isinstance(activity, dict):

        return get_value(
            activity,
            "result",
            "output",
            "response",
            default=None
        )

    return activity


def load_audit_log():

    if not AUDIT_LOG_PATH.exists():
        return []

    try:

        with open(
            AUDIT_LOG_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, list):
            return data

        if isinstance(data, dict):

            for key in [
                "logs",
                "records",
                "activity",
                "data"
            ]:

                if isinstance(data.get(key), list):
                    return data[key]

            return [data]

        return []

    except Exception:
        return []


def format_timestamp(timestamp=None):

    if timestamp:
        return str(timestamp)

    return datetime.now().strftime(
        "%d %b %Y • %H:%M:%S"
    )


# =========================================================
# STATUS CARDS
# =========================================================

def render_status_card(
    title,
    value,
    subtitle,
    accent="#38BDF8"
):

    st.html(
        f"""
        <div style="
            background: #111C2E;
            border: 1px solid #23334A;
            border-left: 4px solid {accent};
            border-radius: 12px;
            padding: 18px;
            min-height: 110px;
        ">

            <div style="
                color: #94A3B8;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 1px;
            ">
                {title}
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 25px;
                font-weight: 800;
                margin-top: 8px;
            ">
                {value}
            </div>

            <div style="
                color: #94A3B8;
                font-size: 12px;
                margin-top: 5px;
            ">
                {subtitle}
            </div>
        </div>
        """
    )


# =========================================================
# TOOL TRACE
# =========================================================

def render_tool_trace(tool_activity):

    if not tool_activity:

        st.info(
            "No tool activity was returned for this investigation."
        )

        return

    st.markdown("### Tool Execution Trace")

    st.caption(
        "The following tools were used during the investigation. "
        "This trace displays tool activity, not hidden model reasoning."
    )

    for index, activity in enumerate(
        tool_activity,
        start=1
    ):

        tool_name = get_tool_name(
            activity,
            index
        )

        arguments = get_tool_arguments(
            activity
        )

        tool_result = get_tool_result(
            activity
        )

        with st.expander(
            f"STEP {index}  |  {tool_name}",
            expanded=(index == 1)
        ):

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Tool Input**")

                st.json(arguments)

            with col2:

                st.markdown("**Tool Output**")

                if tool_result is None:
                    st.caption("No output available.")

                elif isinstance(
                    tool_result,
                    (dict, list)
                ):
                    st.json(tool_result)

                else:
                    st.write(tool_result)


# =========================================================
# INVESTIGATION HISTORY
# =========================================================

def render_session_history():

    history = st.session_state.get(
        "agent_investigation_history",
        []
    )

    st.markdown("### Session Investigation History")

    if not history:

        st.caption(
            "No investigations have been run in this session yet."
        )

        return

    for index, entry in enumerate(
        reversed(history),
        start=1
    ):

        request = entry.get(
            "request",
            "Investigation"
        )

        timestamp = entry.get(
            "timestamp",
            "Unknown time"
        )

        with st.expander(
            f"{index}. {request[:100]}  |  {timestamp}"
        ):

            st.markdown("**Investigation report**")

            st.markdown(
                entry.get(
                    "report",
                    "No report was saved."
                )
            )

            st.markdown("**Tool activity**")

            render_tool_trace(
                entry.get(
                    "tool_activity",
                    []
                )
            )


# =========================================================
# AUDIT LOG VIEWER
# =========================================================

def render_audit_log():

    st.markdown("### Simulation Audit Log")

    st.caption(
        "This section reads the simulation audit file, "
        "if it exists. These records are generated by the "
        "prototype's tool activity."
    )

    audit_records = load_audit_log()

    if not audit_records:

        st.info(
            "No audit records found yet. "
            "The audit file may not exist or may currently be empty."
        )

        return

    st.metric(
        "Audit Records Available",
        len(audit_records)
    )

    for index, record in enumerate(
        reversed(audit_records),
        start=1
    ):

        if isinstance(record, dict):

            tool_name = get_value(
                record,
                "tool_name",
                "tool",
                "action",
                default="Audit Event"
            )

            timestamp = get_value(
                record,
                "timestamp",
                "time",
                "created_at",
                default="Unknown time"
            )

        else:

            tool_name = "Audit Event"
            timestamp = "Unknown time"

        with st.expander(
            f"{index}. {tool_name}  |  {timestamp}"
        ):

            st.json(record)


# =========================================================
# MAIN AI AGENT CENTER
# =========================================================

def render_agent_center(
    investigate_operations
):

    # -----------------------------------------------------
    # HEADER
    # -----------------------------------------------------

    st.html(
        """
        <div style="
            padding: 20px 24px;
            background: linear-gradient(
                135deg,
                #111C2E,
                #172B43
            );
            border: 1px solid #263B55;
            border-radius: 16px;
            margin-bottom: 20px;
        ">

            <div style="
                color: #67E8F9;
                font-size: 12px;
                font-weight: bold;
                letter-spacing: 3px;
            ">
                INTELLIGENCE & ORCHESTRATION
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 32px;
                font-weight: 800;
                margin-top: 5px;
            ">
                AI Agent Center
            </div>

            <div style="
                color: #94A3B8;
                font-size: 14px;
                margin-top: 6px;
            ">
                Investigate operational events, monitor AI tool activity,
                and review investigation history.
            </div>
        </div>
        """
    )

    # -----------------------------------------------------
    # SYSTEM INFORMATION
    # -----------------------------------------------------

    api_key_available = bool(
        os.getenv("GROQ_API_KEY")
    )

    model_name = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    history = st.session_state.get(
        "agent_investigation_history",
        []
    )

    total_investigations = len(history)

    total_tool_calls = sum(
        len(entry.get("tool_activity", []))
        for entry in history
    )

    # -----------------------------------------------------
    # STATUS CARDS
    # -----------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        render_status_card(
            "ORCHESTRATOR",
            "READY",
            "Investigation engine",
            "#34D399"
        )

    with col2:

        render_status_card(
            "GROQ CONNECTION",
            "CONFIGURED" if api_key_available else "MISSING KEY",
            "API key configuration",
            "#34D399" if api_key_available else "#F87171"
        )

    with col3:

        render_status_card(
            "MODEL",
            model_name,
            "Configured language model",
            "#38BDF8"
        )

    with col4:

        render_status_card(
            "SESSION INVESTIGATIONS",
            total_investigations,
            f"{total_tool_calls} tool calls this session",
            "#A78BFA"
        )

    st.markdown("---")

    # -----------------------------------------------------
    # AI CAPABILITIES
    # -----------------------------------------------------

    render_section_header(
        "Orchestrator Capabilities",
        "Functions available to the AI investigation workflow."
    )

    capability_columns = st.columns(3)

    capabilities = [
        (
            "Flight Investigation",
            "Retrieve flight-level operational information."
        ),
        (
            "Task Analysis",
            "Identify tasks, delays and dependencies."
        ),
        (
            "Resource Investigation",
            "Review available operational resources."
        ),
        (
            "Incident Investigation",
            "Retrieve disruption and incident information."
        ),
        (
            "Department Investigation",
            "Review department-specific resources."
        ),
        (
            "Tool Orchestration",
            "Select and execute approved tools."
        ),
    ]

    for index, capability in enumerate(
        capabilities
    ):

        with capability_columns[index % 3]:

            st.html(
                f"""
                <div style="
                    background: #111C2E;
                    border: 1px solid #23334A;
                    border-radius: 10px;
                    padding: 15px;
                    margin-bottom: 10px;
                    min-height: 95px;
                ">
                    <div style="
                        color: #67E8F9;
                        font-weight: 700;
                        font-size: 14px;
                    ">
                        {capability[0]}
                    </div>

                    <div style="
                        color: #94A3B8;
                        font-size: 12px;
                        margin-top: 7px;
                    ">
                        {capability[1]}
                    </div>
                </div>
                """
            )

    st.markdown("---")

    # -----------------------------------------------------
    # INVESTIGATION WORKSPACE
    # -----------------------------------------------------

    render_section_header(
        "Investigation Workspace",
        "Submit an operational request for AI analysis."
    )

    with st.form(
        "agent_center_investigation_form"
    ):

        investigation_request = st.text_area(
            "Investigation request",
            value=(
                "Investigate the disruption affecting AX218. "
                "Review the flight, delayed tasks, available resources, "
                "dependencies and possible recovery options. "
                "Do not execute any operational actions."
            ),
            height=150,
            placeholder=(
                "Example: Investigate AX218 and determine "
                "what is causing the turnaround delay."
            )
        )

        run_button = st.form_submit_button(
            "Run Investigation",
            use_container_width=True
        )

    # -----------------------------------------------------
    # RUN INVESTIGATION
    # -----------------------------------------------------

    if run_button:

        if not investigation_request.strip():

            st.warning(
                "Please enter an investigation request."
            )

        elif not api_key_available:

            st.error(
                "GROQ_API_KEY was not found in your environment. "
                "Check your .env file."
            )

        else:

            with st.spinner(
                "Orchestrator is investigating the request..."
            ):

                try:

                    result = investigate_operations(
                        investigation_request.strip()
                    )

                    report = get_report_text(
                        result
                    )

                    tool_activity = get_tool_activity(
                        result
                    )

                    if report is None:

                        if isinstance(result, dict):

                            report = json.dumps(
                                result,
                                indent=2,
                                ensure_ascii=False
                            )

                        else:

                            report = str(result)

                    # Save to session history
                    history = st.session_state.get(
                        "agent_investigation_history",
                        []
                    )

                    history.append({
                        "request": investigation_request.strip(),
                        "timestamp": format_timestamp(),
                        "report": report,
                        "tool_activity": tool_activity,
                    })

                    st.session_state[
                        "agent_investigation_history"
                    ] = history

                    # Save latest result
                    st.session_state[
                        "agent_center_latest_report"
                    ] = report

                    st.session_state[
                        "agent_center_latest_tools"
                    ] = tool_activity

                    st.session_state[
                        "agent_center_latest_request"
                    ] = investigation_request.strip()

                    st.session_state[
                        "agent_center_success"
                    ] = True

                except Exception as error:

                    st.session_state[
                        "agent_center_success"
                    ] = False

                    st.error(
                        "Investigation failed."
                    )

                    st.exception(error)

    # -----------------------------------------------------
    # DISPLAY LATEST INVESTIGATION
    # -----------------------------------------------------

    if st.session_state.get(
        "agent_center_success",
        False
    ):

        st.markdown("---")

        st.markdown("## Latest Investigation")

        latest_request = st.session_state.get(
            "agent_center_latest_request",
            ""
        )

        st.markdown("**Request**")

        st.info(latest_request)

        st.markdown("### AI Investigation Report")

        latest_report = st.session_state.get(
            "agent_center_latest_report",
            ""
        )

        st.markdown(latest_report)

        latest_tools = st.session_state.get(
            "agent_center_latest_tools",
            []
        )

        render_tool_trace(
            latest_tools
        )

    st.markdown("---")

    # -----------------------------------------------------
    # SESSION HISTORY
    # -----------------------------------------------------

    render_session_history()

    st.markdown("---")

    # -----------------------------------------------------
    # AUDIT LOG
    # -----------------------------------------------------

    render_audit_log()