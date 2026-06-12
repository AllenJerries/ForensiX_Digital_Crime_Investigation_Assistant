import streamlit as st

def inject_forensix_styles():
    css = """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
    
    <style>
    /* Global Background and Typography */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #020617 !important;
        color: #F8FAFC !important;
        font-family: 'Outfit', sans-serif !important;
    }
    
    /* Code blocks */
    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stDecoration"] {
        background-image: linear-gradient(90deg, #00D4FF, #10B981) !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #0F172A !important;
        border-right: 1px solid rgba(0, 212, 255, 0.15) !important;
    }
    [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] p {
        color: #F8FAFC !important;
    }
    
    /* Input fields and selectboxes */
    .stTextInput>div>div>input, .stSelectbox>div>div>div>select, .stTextArea>div>div>textarea {
        background-color: #111827 !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(0, 212, 255, 0.2) !important;
        border-radius: 8px !important;
    }
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: #00D4FF !important;
        box-shadow: 0 0 8px rgba(0, 212, 255, 0.3) !important;
    }
    
    /* Buttons & Download Buttons styling */
    div.stButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, #00D4FF 0%, #0099BC 100%) !important;
        color: #020617 !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.5rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 12px rgba(0, 212, 255, 0.2) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 18px rgba(0, 212, 255, 0.4) !important;
        color: #020617 !important;
    }
    div.stButton > button:active, div.stDownloadButton > button:active {
        transform: translateY(0px) !important;
    }
    
    /* Custom Sidebar Navigation Button Styles */
    .nav-btn {
        display: flex;
        align-items: center;
        width: 100%;
        padding: 12px 16px;
        margin: 6px 0;
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 8px;
        color: #94A3B8;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.2s ease-in-out;
        text-align: left;
    }
    .nav-btn:hover {
        background-color: rgba(0, 212, 255, 0.05);
        color: #00D4FF;
        border-color: rgba(0, 212, 255, 0.1);
    }
    .nav-btn.active {
        background: rgba(0, 212, 255, 0.1);
        color: #00D4FF;
        border-left: 4px solid #00D4FF;
        font-weight: 600;
    }
    
    /* Metric / Stats Overrides */
    div[data-testid="metric-container"] {
        background-color: #111827 !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        padding: 15px !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2) !important;
    }
    div[data-testid="metric-container"] label {
        color: #94A3B8 !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
    }
    div[data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #00D4FF !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }
    
    /* Tab overrides (if standard tabs are used during transition) */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #0F172A;
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        height: auto;
        padding: 8px 16px !important;
        background-color: transparent !important;
        border: none !important;
        color: #94A3B8 !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #111827 !important;
        color: #00D4FF !important;
        box-shadow: 0 2px 8px rgba(0, 212, 255, 0.15) !important;
    }
    
    /* Card Container */
    .forensix-card {
        background-color: #111827;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px);
        transition: transform 0.2s, border-color 0.2s;
    }
    .forensix-card:hover {
        transform: translateY(-2px);
        border-color: rgba(0, 212, 255, 0.2);
    }
    
    /* Loading stages styles */
    .stage-container {
        background-color: #111827;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
    }
    .stage-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.03);
    }
    .stage-row:last-child {
        border-bottom: none;
    }
    .stage-name {
        font-weight: 500;
        color: #F8FAFC;
    }
    .stage-status {
        font-size: 0.85rem;
        padding: 2px 8px;
        border-radius: 4px;
    }
    .status-pending {
        background-color: rgba(255, 255, 255, 0.05);
        color: #94A3B8;
    }
    .status-running {
        background-color: rgba(0, 212, 255, 0.1);
        color: #00D4FF;
        animation: pulse 1.5s infinite;
    }
    .status-completed {
        background-color: rgba(16, 185, 129, 0.1);
        color: #10B981;
    }
    .status-failed {
        background-color: rgba(239, 68, 68, 0.1);
        color: #EF4444;
    }
    
    @keyframes pulse {
        0% { opacity: 0.6; }
        50% { opacity: 1; }
        100% { opacity: 0.6; }
    }
    
    /* KPI Card styling */
    .kpi-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
    }
    .kpi-card-custom {
        background: #111827;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.15);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .kpi-card-custom::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 4px;
        background: transparent;
        transition: background-color 0.3s;
    }
    .kpi-card-custom:hover {
        transform: translateY(-4px);
        border-color: rgba(0, 212, 255, 0.2);
        box-shadow: 0 8px 16px rgba(0, 212, 255, 0.1);
    }
    .kpi-card-custom.blue::before { background: #00D4FF; }
    .kpi-card-custom.red::before { background: #EF4444; }
    .kpi-card-custom.green::before { background: #10B981; }
    .kpi-card-custom.orange::before { background: #F97316; }
    .kpi-card-custom.yellow::before { background: #F59E0B; }
    .kpi-card-custom.purple::before { background: #8B5CF6; }
    .kpi-card-custom.cyan::before { background: #06B6D4; }
    
    .kpi-info {
        display: flex;
        flex-direction: column;
    }
    .kpi-label {
        font-size: 0.8rem;
        color: #94A3B8;
        font-weight: 500;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .kpi-val {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    .kpi-trend {
        font-size: 0.75rem;
        display: flex;
        align-items: center;
        gap: 3px;
        margin-top: 4px;
    }
    .trend-up { color: #10B981; }
    .trend-down { color: #EF4444; }
    .trend-neutral { color: #94A3B8; }
    
    .kpi-icon-container {
        width: 44px;
        height: 44px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.35rem;
    }
    .kpi-card-custom.blue .kpi-icon-container { background: rgba(0, 212, 255, 0.1); color: #00D4FF; }
    .kpi-card-custom.red .kpi-icon-container { background: rgba(239, 68, 68, 0.1); color: #EF4444; }
    .kpi-card-custom.green .kpi-icon-container { background: rgba(16, 185, 129, 0.1); color: #10B981; }
    .kpi-card-custom.orange .kpi-icon-container { background: rgba(249, 115, 22, 0.1); color: #F97316; }
    .kpi-card-custom.yellow .kpi-icon-container { background: rgba(245, 158, 11, 0.1); color: #F59E0B; }
    .kpi-card-custom.purple .kpi-icon-container { background: rgba(139, 92, 246, 0.1); color: #8B5CF6; }
    .kpi-card-custom.cyan .kpi-icon-container { background: rgba(6, 182, 212, 0.1); color: #06B6D4; }
    
    /* Progress Bars styling */
    .confidence-card {
        background-color: #111827;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 8px;
    }
    .confidence-label {
        font-size: 0.85rem;
        color: #94A3B8;
        display: flex;
        justify-content: space-between;
        margin-bottom: 4px;
    }
    .progress-track {
        height: 8px;
        background-color: #1E293B;
        border-radius: 4px;
        overflow: hidden;
    }
    .progress-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.5s ease-in-out;
    }
    .fill-cyan { background-color: #00D4FF; }
    .fill-green { background-color: #10B981; }
    .fill-amber { background-color: #F59E0B; }
    .fill-red { background-color: #EF4444; }
    
    /* Timeline styling */
    .timeline-path {
        position: relative;
        border-left: 2px solid rgba(0, 212, 255, 0.2);
        padding-left: 24px;
        margin-left: 12px;
    }
    .timeline-node {
        position: relative;
        margin-bottom: 24px;
    }
    .timeline-node::before {
        content: '';
        position: absolute;
        left: -31px;
        top: 4px;
        width: 12px;
        height: 12px;
        background-color: #020617;
        border: 2px solid #00D4FF;
        border-radius: 50%;
        box-shadow: 0 0 8px #00D4FF;
    }
    .timeline-node.recent::before {
        border-color: #EF4444;
        box-shadow: 0 0 8px #EF4444;
    }
    .timeline-meta {
        font-size: 0.78rem;
        color: #00D4FF;
        font-weight: 600;
        margin-bottom: 4px;
        font-family: 'JetBrains Mono', monospace;
    }
    .timeline-desc {
        background-color: #0F172A;
        border: 1px solid rgba(255, 255, 255, 0.03);
        border-radius: 8px;
        padding: 12px;
        color: #F8FAFC;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def render_kpi_card(label, count, trend_text, trend_direction, color_class, icon):
    """
    trend_direction: 'up', 'down', 'neutral'
    color_class: 'blue', 'red', 'green', 'orange', 'yellow', 'purple', 'cyan'
    """
    trend_arrow = "↑" if trend_direction == "up" else "↓" if trend_direction == "down" else "→"
    trend_class = "trend-up" if trend_direction == "up" else "trend-down" if trend_direction == "down" else "trend-neutral"
    
    card_html = f"""
    <div class="kpi-card-custom {color_class}">
        <div class="kpi-info">
            <span class="kpi-label">{label}</span>
            <span class="kpi-val">{count}</span>
            <span class="kpi-trend {trend_class}">
                <span>{trend_arrow}</span> {trend_text}
            </span>
        </div>
        <div class="kpi-icon-container">
            {icon}
        </div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

def render_confidence_bar(label, pct, color_class="cyan"):
    """
    color_class: 'cyan', 'green', 'amber', 'red'
    """
    bar_html = f"""
    <div class="confidence-card">
        <div class="confidence-label">
            <span>{label}</span>
            <span style="font-weight: 600;">{pct}%</span>
        </div>
        <div class="progress-track">
            <div class="progress-fill fill-{color_class}" style="width: {pct}%;"></div>
        </div>
    </div>
    """
    st.markdown(bar_html, unsafe_allow_html=True)
