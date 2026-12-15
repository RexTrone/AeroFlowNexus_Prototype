import streamlit as st


def render_brand_header():
    st.html(
        """
        <div style="
            padding: 18px 24px;
            background: linear-gradient(135deg, #111C2E, #172B43);
            border: 1px solid #263B55;
            border-radius: 16px;
            margin-bottom: 20px;
        ">
            <div style="
                color: #67E8F9;
                font-size: 13px;
                font-weight: bold;
                letter-spacing: 3px;
            ">
                AIRPORT OPERATIONS INTELLIGENCE
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 32px;
                font-weight: 800;
                margin-top: 5px;
            ">
                AeroFlow <span style="color: #22D3EE;">Nexus</span>
            </div>

            <div style="
                color: #94A3B8;
                font-size: 14px;
                margin-top: 5px;
            ">
                AI-powered airport operations coordination and recovery
            </div>
        </div>
        """
    )


def render_section_header(title, subtitle=None):
    st.markdown(f"### {title}")

    if subtitle:
        st.caption(subtitle)