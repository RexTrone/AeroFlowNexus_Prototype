import streamlit as st


def apply_theme():
    st.markdown(
        """
        <style>
        /* Main application */
        .stApp {
            background-color: #0B1120;
            color: #E5E7EB;
        }

        /* Main content spacing */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1500px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #101827;
            border-right: 1px solid #1E293B;
        }

        /* Headings */
        h1, h2, h3, h4 {
            color: #F8FAFC !important;
        }

        p, label, span {
            color: inherit;
        }

        /* Metric styling */
        [data-testid="stMetric"] {
            background-color: #111C2E;
            border: 1px solid #23334A;
            padding: 16px;
            border-radius: 12px;
        }

        [data-testid="stMetricLabel"] {
            color: #94A3B8 !important;
        }

        [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
        }

        /* Buttons */
        .stButton > button {
            background: linear-gradient(
                90deg,
                #0891B2,
                #0E7490
            );
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.55rem 1rem;
            font-weight: 600;
        }

        .stButton > button:hover {
            border: 1px solid #67E8F9;
            color: white;
        }

        /* Input fields */
        input, textarea {
            background-color: #111C2E !important;
            color: #E5E7EB !important;
        }

        /* Tables */
        [data-testid="stDataFrame"] {
            border: 1px solid #23334A;
            border-radius: 10px;
        }

        /* Expanders */
        [data-testid="stExpander"] {
            background-color: #111C2E;
            border: 1px solid #23334A;
            border-radius: 10px;
        }

        /* Horizontal separator */
        hr {
            border-color: #23334A;
        }

        /* Hide default Streamlit header */
        header[data-testid="stHeader"] {
            background-color: transparent;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )