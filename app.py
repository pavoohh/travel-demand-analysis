import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import hashlib
import hmac
import os
from pathlib import Path

st.set_page_config(
    page_title="Travel Insights",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- COLOUR THEME: LAVENDER + ROYAL PURPLE + SKY BLUE + TURQUOISE ----------
st.markdown("""
<style>
:root {
    --ink: #28234f;
    --purple: #5140a5;
    --lavender: #8c7be8;
    --sky: #56a9e8;
    --teal: #42c1c5;
    --muted: #8583a2;
}
.stApp {
    background: linear-gradient(135deg, #f7f5ff 0%, #f0f7ff 55%, #effcfc 100%);
    color: var(--ink);
}
.block-container {
    max-width: 1550px;
    padding: 1.6rem 2.2rem 2.5rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(165deg, #30236f 0%, #5140a5 55%, #397eae 100%);
}
[data-testid="stSidebar"] * { color: #fff !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: rgba(255,255,255,.10);
    border: 1px solid rgba(255,255,255,.18);
    border-radius: 14px;
    padding: 10px;
}
[data-testid="stSidebar"] [role="radiogroup"] { gap: 7px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,.08);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 11px;
    padding: 8px 11px;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(255,255,255,.19);
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.2); }

.brand-row {
    display:flex; align-items:center; justify-content:space-between;
    margin: 0 0 18px 0;
}
.brand-name { color:#0F766E; font-size:17px; font-weight:850; letter-spacing:1.2px; }
.brand-tag { color:#8583a2; font-size:12px; }
.hero {
    position:relative; overflow:hidden;
    padding:32px 34px; border-radius:24px;
    color:white;
    background: linear-gradient(112deg, #38247f 0%, #6252c6 48%, #398fc9 100%);
    box-shadow:0 15px 38px rgba(67,56,150,.20);
    margin-bottom:25px;
}
.hero:after {
    content:""; position:absolute; width:260px; height:260px;
    border-radius:50%; right:-70px; top:-115px;
    background:rgba(255,255,255,.10);
    box-shadow: -100px 180px 0 20px rgba(255,255,255,.06);
}
.hero-kicker { color:#dcd8ff; font-size:11px; font-weight:800; letter-spacing:2px; }
.hero h1 { color:white !important; font-size:clamp(25px,3vw,37px); line-height:1.15; margin:9px 0; }
.hero p { color:#eeeaff !important; font-size:14px; margin:0; max-width:650px; }
.hero-emoji { font-size:32px; margin-bottom:5px; }
.page-heading { color:#33296f; font-size:27px; font-weight:850; margin:4px 0 3px; }
.page-sub { color:#8583a2; font-size:13px; margin-bottom:20px; }
.section-heading { color:#3b327b; font-size:18px; font-weight:800; margin:20px 0 10px; }
.metric {
    background:rgba(255,255,255,.94);
    border:1px solid #e7e4f7; border-radius:18px;
    padding:17px 17px 15px; min-height:132px;
    box-shadow:0 8px 24px rgba(60,54,120,.07);
}
.metric-top { display:flex; align-items:center; justify-content:space-between; gap:8px; }
.metric-icon {
    display:flex; align-items:center; justify-content:center;
    width:37px; height:37px; border-radius:12px;
    background:#f0edff; font-size:19px;
}
.metric-label { color:#8583a2; font-size:10px; font-weight:850; letter-spacing:.8px; white-space:nowrap; }
.metric-value { color:#342b79; font-size:clamp(20px,2vw,27px); font-weight:900; margin-top:13px; line-height:1.1; }
.metric-note { color:#9b98b2; font-size:10px; margin-top:7px; }
.panel {
    background:rgba(255,255,255,.92); border:1px solid #e8e5f5;
    border-radius:18px; padding:12px 14px 5px;
    box-shadow:0 7px 22px rgba(60,54,120,.055);
}
.insight {
    background:linear-gradient(110deg,#f0edff,#eaf7ff);
    border:1px solid #e3e4fa; border-radius:15px;
    padding:15px 17px; color:#443a88; font-size:13px;
}
.stButton button, .stDownloadButton button {
    background:linear-gradient(100deg,#5c49b5,#438fc9);
    color:white; border:0; border-radius:10px; font-weight:700;
}
.stButton button:hover, .stDownloadButton button:hover {
    color:white; border:0; filter:brightness(1.06);
}
[data-testid="stDataFrame"] { border:1px solid #e7e4f7; border-radius:13px; overflow:hidden; }
div[data-testid="stMetric"] {
    background:white; border:1px solid #e8e5f5; padding:14px;
    border-radius:15px; box-shadow:0 5px 18px rgba(60,54,120,.05);
}
.footer {
    text-align:center; color:#9692ae; font-size:11px;
    padding:25px 5px 5px; margin-top:22px;
}
@media (max-width: 900px) {
    .block-container { padding:1rem 1rem 2rem; }
    .hero { padding:24px 22px; }
}

.login-hero {
    padding: 30px 34px; border-radius: 22px; margin: 10px 0 24px;
    color: white; text-align: center;
    background: linear-gradient(112deg, #38247f 0%, #6252c6 48%, #398fc9 100%);
    box-shadow: 0 15px 38px rgba(67,56,150,.18);
}
.login-hero h1 { color: white !important; margin: 10px 0; }
.login-hero p { color: #eeeaff !important; margin-bottom: 0; }
.login-kicker { color: #dcd8ff; font-size: 11px; font-weight: 800; letter-spacing: 2px; }



/* ================= PREMIUM UI UPGRADE ================= */
:root {
  --ink: #25204d;
  --purple: #5946b8;
  --purple-dark: #33246f;
  --lavender: #9a8cf0;
  --sky: #62b6ed;
  --teal: #48c9c5;
  --muted: #777493;
  --glass: rgba(255,255,255,.82);
}
html, body, [class*="stApp"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
.stApp {
  background:
    radial-gradient(circle at 8% 4%, rgba(168,151,255,.20), transparent 27%),
    radial-gradient(circle at 92% 10%, rgba(89,185,237,.19), transparent 26%),
    linear-gradient(135deg,#f8f6ff 0%,#f2f7ff 52%,#effcfc 100%);
}
.block-container { max-width: 1580px; padding-top: 1.8rem; padding-bottom: 3rem; }

/* LOGIN PAGE */
.login-hero {
  position:relative; isolation:isolate; overflow:hidden;
  min-height:245px; padding:42px 38px 38px; margin:12px auto 26px;
  max-width:1040px; border:1px solid rgba(255,255,255,.32); border-radius:30px;
  text-align:left; color:#fff;
  background:linear-gradient(118deg,#302064 0%,#5542ad 48%,#398fc9 100%);
  box-shadow:0 24px 65px rgba(64,52,139,.23);
}
.login-hero:before,.login-hero:after {
  content:""; position:absolute; z-index:-1; border-radius:50%; pointer-events:none;
  background:rgba(255,255,255,.09); border:1px solid rgba(255,255,255,.10);
}
.login-hero:before { width:290px;height:290px;right:-58px;top:-150px; }
.login-hero:after { width:190px;height:190px;right:115px;bottom:-145px; }
.login-hero > div:first-child { font-size:48px !important; margin-bottom:12px; filter:drop-shadow(0 8px 12px rgba(0,0,0,.14)); }
.login-kicker { color:#dcd7ff; font-size:10px; letter-spacing:2.3px; font-weight:850; }
.login-hero h1 { font-size:clamp(30px,4vw,43px); font-weight:850; letter-spacing:-1.3px; margin:10px 0 8px; }
.login-hero p { color:#e9eaff; font-size:15px; line-height:1.65; max-width:640px; }
/* Center and frame the authentication controls without changing Python layout. */
.login-hero + div, .login-hero + div + div { max-width:760px; margin-left:auto; margin-right:auto; }
.stApp:has(.login-hero) [data-testid="stMainBlockContainer"] { max-width:1100px; }
.stApp:has(.login-hero) [data-testid="stRadio"] {
  max-width:760px; margin:0 auto 15px; padding:15px 18px;
  border:1px solid #e5e1fa; border-radius:18px; background:rgba(255,255,255,.72);
  box-shadow:0 8px 28px rgba(65,54,130,.07);
}
.stApp:has(.login-hero) [data-testid="stRadio"] > label { color:#51458f; font-size:13px; font-weight:800; }
.stApp:has(.login-hero) [data-testid="stRadio"] [role="radiogroup"] { gap:10px; }
.stApp:has(.login-hero) [data-testid="stRadio"] [role="radiogroup"] label {
  flex:1; min-height:48px; padding:11px 15px; justify-content:center;
  border:1px solid #e4e0f7; border-radius:13px; background:#f8f7ff;
  transition:all .22s ease;
}
.stApp:has(.login-hero) [data-testid="stRadio"] [role="radiogroup"] label:hover {
  border-color:#a79ae9; background:#f0edff; transform:translateY(-2px);
}
.stApp:has(.login-hero) [data-testid="stTabs"] {
  max-width:760px; margin:0 auto; padding:17px 22px 23px;
  background:rgba(255,255,255,.91); border:1px solid #e9e5f8;
  border-radius:22px; box-shadow:0 18px 48px rgba(58,48,125,.10);
}
.stApp:has(.login-hero) [data-testid="stTabs"] [role="tablist"] {
  gap:8px; border-bottom:1px solid #eeeafa; padding-bottom:8px;
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"] {
  border-radius:11px; padding:10px 15px; color:#777194; font-weight:750;
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
  color:#fff; background:linear-gradient(105deg,#5946b8,#499ed2);
}
.stApp:has(.login-hero) [data-testid="stForm"] {
  padding:19px 20px 17px; margin-top:12px; border:1px solid #eeeafa;
  border-radius:17px; background:linear-gradient(145deg,#fff,#fbfaff);
}
.stApp:has(.login-hero) [data-testid="stAlert"] { max-width:760px; margin:12px auto; border-radius:13px; }

/* INPUTS AND BUTTONS */
.stTextInput label,.stSelectbox label,.stMultiSelect label,.stDateInput label,.stNumberInput label,.stFileUploader label {
  color:#514b78 !important; font-size:12px !important; font-weight:750 !important;
}
.stTextInput input,.stNumberInput input,.stSelectbox div[data-baseweb="select"] > div {
  min-height:45px; border-radius:12px !important; border:1px solid #dedaf2 !important;
  background:#fff !important; color:#30295e !important; transition:all .2s ease;
}
.stTextInput input:focus,.stNumberInput input:focus {
  border-color:#8171d7 !important; box-shadow:0 0 0 3px rgba(129,113,215,.13) !important;
}
.stButton button,.stFormSubmitButton button,.stDownloadButton button {
  min-height:43px; border:0 !important; border-radius:12px !important;
  color:#fff !important; font-weight:800 !important; letter-spacing:.15px;
  background:linear-gradient(105deg,#5a46b6 0%,#438fc9 100%) !important;
  box-shadow:0 7px 17px rgba(79,67,172,.20); transition:transform .2s ease,box-shadow .2s ease,filter .2s ease;
}
.stButton button:hover,.stFormSubmitButton button:hover,.stDownloadButton button:hover {
  transform:translateY(-2px); filter:brightness(1.06); box-shadow:0 11px 23px rgba(79,67,172,.25);
}
.stButton button:active,.stFormSubmitButton button:active { transform:translateY(0); }

/* DASHBOARD HEADER AND SIDEBAR */
.brand-row {
  padding:13px 18px; margin:0 0 22px; border:1px solid rgba(224,221,245,.9);
  border-radius:16px; background:rgba(255,255,255,.78); backdrop-filter:blur(12px);
  box-shadow:0 7px 22px rgba(56,47,119,.055);
}
.brand-name { font-size:18px; letter-spacing:1.3px; }
.brand-tag { font-size:10px; font-weight:750; letter-spacing:.8px; }
[data-testid="stSidebar"] {
  background:linear-gradient(165deg,#261957 0%,#44318f 48%,#347ca8 100%);
  border-right:1px solid rgba(255,255,255,.12);
}
[data-testid="stSidebar"] > div:first-child { padding-top:1.1rem; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:8px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  padding:10px 12px; border:1px solid rgba(255,255,255,.09); border-radius:12px;
  background:rgba(255,255,255,.075); transition:all .2s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background:rgba(255,255,255,.17); border-color:rgba(255,255,255,.25); transform:translateX(3px);
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
  border:1px dashed rgba(255,255,255,.4); border-radius:14px; background:rgba(255,255,255,.09);
}
[data-testid="stSidebar"] [data-testid="stButton"] button {
  background:rgba(255,255,255,.15) !important; border:1px solid rgba(255,255,255,.25) !important;
  box-shadow:none; color:#fff !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover { background:rgba(255,255,255,.25) !important; }

/* DASHBOARD HERO, METRICS, PANELS */
.hero {
  padding:38px 40px; border-radius:27px; margin-bottom:27px;
  background:linear-gradient(112deg,#302064 0%,#5946b8 48%,#3998cc 100%);
  box-shadow:0 18px 42px rgba(67,56,150,.20); border:1px solid rgba(255,255,255,.20);
}
.hero h1 { font-weight:850; letter-spacing:-.8px; }
.page-heading { font-size:29px; letter-spacing:-.5px; }
.page-sub { font-size:14px; line-height:1.6; }
.section-heading { margin-top:27px; margin-bottom:14px; font-size:19px; }
.metric {
  position:relative; overflow:hidden; min-height:150px; padding:20px;
  border:1px solid rgba(224,220,246,.95); border-radius:20px;
  background:linear-gradient(145deg,rgba(255,255,255,.98),rgba(248,247,255,.94));
  box-shadow:0 10px 27px rgba(60,54,120,.075); transition:transform .22s ease,box-shadow .22s ease;
}
.metric:after { content:""; position:absolute; width:95px;height:95px;right:-43px;bottom:-50px;border-radius:50%;background:rgba(140,123,232,.09); }
.metric:hover { transform:translateY(-4px); box-shadow:0 16px 32px rgba(60,54,120,.12); }
.metric-icon { width:43px;height:43px;border-radius:14px;background:linear-gradient(145deg,#eeeaff,#e8f6ff); }
.metric-label { font-size:10px; letter-spacing:1px; }
.metric-value { font-size:clamp(22px,2.1vw,30px); }
.panel {
  padding:15px 16px 8px; border:1px solid #e7e3f5; border-radius:20px;
  background:rgba(255,255,255,.88); box-shadow:0 9px 26px rgba(60,54,120,.065);
}
.insight { border-radius:16px; box-shadow:0 7px 18px rgba(74,65,145,.06); }
[data-testid="stPlotlyChart"] {
  padding:8px; border:1px solid rgba(232,229,245,.85); border-radius:18px;
  background:rgba(255,255,255,.78); box-shadow:0 8px 24px rgba(60,54,120,.045);
}
div[data-testid="stMetric"] {
  border:1px solid #e7e3f5; border-radius:17px; padding:17px;
  background:linear-gradient(145deg,#fff,#f9f8ff); box-shadow:0 7px 20px rgba(60,54,120,.06);
}
[data-testid="stDataFrame"] { border:1px solid #e5e1f2; border-radius:15px; overflow:hidden; box-shadow:0 6px 20px rgba(60,54,120,.045); }
[data-testid="stExpander"] { border:1px solid #e7e3f5; border-radius:14px; background:rgba(255,255,255,.7); }
.footer { padding-top:30px; border-top:1px solid rgba(210,207,235,.65); }

@media (max-width:900px) {
  .block-container { padding:1rem 1rem 2rem; }
  .login-hero { padding:30px 24px; min-height:unset; }
  .login-hero + div,.login-hero + div + div { max-width:100%; }
  .stApp:has(.login-hero) [data-testid="stTabs"] { padding:12px; }
  .hero { padding:27px 23px; }
  .brand-tag { display:none; }
}


/* USER-ONLY AUTHENTICATION: polished sign-in and account creation */
.stApp:has(.login-hero) [data-testid="stTabs"] {
  max-width:790px; margin:0 auto 28px; padding:22px 25px 26px;
  background:rgba(255,255,255,.94); border:1px solid rgba(225,220,248,.95);
  border-radius:25px; box-shadow:0 22px 60px rgba(58,48,125,.12); backdrop-filter:blur(16px);
}
.stApp:has(.login-hero) [data-testid="stTabs"] [role="tablist"] {
  display:flex; gap:10px; padding:7px; border:0; border-radius:15px;
  background:#f2f0fc; margin-bottom:17px;
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"] {
  flex:1; justify-content:center; border-radius:11px; padding:12px 16px;
  color:#716b91; font-weight:800; transition:all .22s ease;
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"]:hover {
  color:#0F766E; background:#e9e5ff; transform:translateY(-1px);
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
  color:#fff !important; background:linear-gradient(105deg,#5140a5,#56a9e8);
  box-shadow:0 7px 18px rgba(81,64,165,.20);
}
.stApp:has(.login-hero) [data-testid="stForm"] {
  padding:20px; border:1px solid #eeeafa; border-radius:18px;
  background:linear-gradient(145deg,#fff,#faf9ff);
}
.stApp:has(.login-hero) [data-testid="stTextInput"] input {
  min-height:49px; border-radius:13px !important; background:#fff !important;
}
.stApp:has(.login-hero) .stFormSubmitButton button {
  min-height:49px; border-radius:13px !important; font-size:14px !important;
}
.stApp:has(.login-hero) [data-testid="stCaptionContainer"] p { color:#8583a2; line-height:1.6; }
.stApp:has(.login-hero) [data-testid="stAlert"] { border-radius:13px; }
[data-testid="stSidebar"] { box-shadow:8px 0 30px rgba(42,34,105,.12); }
[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
  border:1px dashed rgba(255,255,255,.55); border-radius:13px; background:rgba(255,255,255,.08);
}
[data-testid="stSidebar"] .stButton button {
  background:rgba(255,255,255,.16) !important; border:1px solid rgba(255,255,255,.30) !important; box-shadow:none;
}
[data-testid="stSidebar"] .stButton button:hover { background:rgba(255,255,255,.27) !important; transform:translateY(-1px); }
.metric,.panel,div[data-testid="stMetric"] {
  transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease;
}
.metric:hover,.panel:hover,div[data-testid="stMetric"]:hover {
  transform:translateY(-3px); border-color:#c9c0f2; box-shadow:0 14px 32px rgba(60,54,120,.12);
}
.stPlotlyChart {
  background:rgba(255,255,255,.72); border:1px solid #e8e5f5; border-radius:18px;
  padding:7px; box-shadow:0 7px 22px rgba(60,54,120,.045);
}
[data-testid="stDataFrame"] { box-shadow:0 7px 22px rgba(60,54,120,.055); }
.brand-row {
  padding:12px 17px; border:1px solid rgba(226,222,247,.8); border-radius:15px;
  background:rgba(255,255,255,.65); box-shadow:0 5px 18px rgba(60,54,120,.035);
}
@media (max-width:700px) {
  .login-hero { padding:28px 22px; border-radius:22px; }
  .stApp:has(.login-hero) [data-testid="stTabs"] { padding:13px; }
  .stApp:has(.login-hero) [data-testid="stForm"] { padding:13px; }
  .brand-row { display:block; } .brand-tag { margin-top:5px; }
}


/* =========================================================
   SIGNATURE TRAVEL THEME — DEEP OCEAN, JADE & WARM SAND
   Visual-only overrides; existing authentication and analysis remain unchanged.
   ========================================================= */
:root {
  --ink:#18323B;
  --purple:#0F766E;
  --purple-dark:#123B45;
  --lavender:#5BC0BE;
  --sky:#76B7C5;
  --teal:#2A9D8F;
  --muted:#71858A;
  --glass:rgba(255,255,255,.88);
}
.stApp {
  color:#18323B;
  background:
    radial-gradient(ellipse at 8% 3%,rgba(91,192,190,.16),transparent 28%),
    radial-gradient(ellipse at 95% 12%,rgba(224,122,95,.10),transparent 25%),
    linear-gradient(135deg,#F7F8F5 0%,#EEF5F2 52%,#F8F5EF 100%);
}
.block-container { max-width:1580px; padding-top:1.7rem; padding-bottom:3rem; }

/* Image-led login welcome panel */
.login-hero {
  min-height:300px; display:flex; flex-direction:column; justify-content:center;
  padding:48px 46px; border-radius:28px; overflow:hidden;
  background:
    linear-gradient(90deg,rgba(10,43,50,.93) 0%,rgba(15,76,78,.82) 53%,rgba(15,76,78,.22) 100%),
    url("https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1800&q=90") center 48%/cover no-repeat;
  border:1px solid rgba(255,255,255,.45);
  box-shadow:0 22px 55px rgba(20,66,67,.18);
}
.login-hero:before { background:rgba(255,255,255,.07); }
.login-hero:after { background:rgba(255,255,255,.05); }
.login-kicker { color:#BDE9E1 !important; letter-spacing:2.4px; }
.login-hero h1 { color:#fff !important; text-shadow:0 2px 15px rgba(0,0,0,.16); }
.login-hero p { color:#F0F7F4 !important; }

/* Calm, high-contrast sign-in and registration panel */
.stApp:has(.login-hero) [data-testid="stTabs"] {
  background:rgba(255,255,255,.94); border:1px solid #DCE9E4;
  box-shadow:0 20px 55px rgba(25,67,65,.10); border-radius:23px;
}
.stApp:has(.login-hero) [data-testid="stTabs"] [role="tablist"] {
  background:#EEF5F1; border-radius:14px; padding:7px;
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"] {
  color:#587078; border-radius:10px; font-weight:750;
}
.stApp:has(.login-hero) [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
  color:#fff !important; background:linear-gradient(105deg,#0F766E,#2A9D8F);
  box-shadow:0 7px 18px rgba(15,118,110,.20);
}
.stApp:has(.login-hero) [data-testid="stForm"] {
  background:linear-gradient(145deg,#fff,#F8FBF9);
  border:1px solid #E2ECE7; border-radius:17px;
}
.stTextInput input,.stNumberInput input,.stSelectbox div[data-baseweb="select"] > div {
  border:1px solid #D5E3DE !important; border-radius:11px !important;
  color:#18323B !important; background:#fff !important;
}
.stTextInput input:focus,.stNumberInput input:focus {
  border-color:#2A9D8F !important; box-shadow:0 0 0 3px rgba(42,157,143,.13) !important;
}
.stButton button,.stFormSubmitButton button,.stDownloadButton button {
  background:linear-gradient(105deg,#0F766E,#2A9D8F) !important;
  border:0 !important; border-radius:11px !important;
  box-shadow:0 7px 17px rgba(15,118,110,.18);
}
.stButton button:hover,.stFormSubmitButton button:hover,.stDownloadButton button:hover {
  filter:brightness(1.06); box-shadow:0 11px 23px rgba(15,118,110,.24);
}

/* Dashboard identity and navigation */
.brand-row {
  background:rgba(255,255,255,.82); border:1px solid #DFEAE5;
  border-radius:15px; box-shadow:0 7px 20px rgba(28,66,63,.045);
}
.brand-name { color:#0F766E !important; }
.brand-tag { color:#71858A !important; }
[data-testid="stSidebar"] {
  background:linear-gradient(165deg,#123B45 0%,#0F766E 58%,#2A817C 100%);
  border-right:1px solid rgba(255,255,255,.13);
}
[data-testid="stSidebar"] [role="radiogroup"] label {
  background:rgba(255,255,255,.075); border:1px solid rgba(255,255,255,.11);
  border-radius:11px; transition:all .2s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background:rgba(255,255,255,.18); border-color:rgba(255,255,255,.25);
  transform:translateX(3px);
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
  border:1px dashed rgba(255,255,255,.48); border-radius:13px;
  background:rgba(255,255,255,.09);
}
[data-testid="stSidebar"] .stButton button {
  background:rgba(255,255,255,.15) !important;
  border:1px solid rgba(255,255,255,.30) !important; box-shadow:none;
}

/* Wide photographic dashboard banner */
.hero {
  min-height:250px; display:flex; flex-direction:column; justify-content:center;
  padding:38px 42px; border-radius:25px; overflow:hidden;
  background:
    linear-gradient(90deg,rgba(10,43,50,.92) 0%,rgba(15,76,78,.78) 55%,rgba(15,76,78,.18) 100%),
    url("https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=1800&q=90") center 52%/cover no-repeat;
  box-shadow:0 18px 42px rgba(20,66,67,.17);
  border:1px solid rgba(255,255,255,.28);
}
.hero h1 { color:#fff !important; font-weight:850; }
.hero p { color:#F1F8F5 !important; }
.hero-kicker { color:#BDE9E1 !important; }

/* Destination image gallery */
.destination-gallery {
  display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
  gap:16px; margin:0 0 27px;
}
.destination-photo {
  height:205px; position:relative; overflow:hidden; border-radius:18px;
  background:#DCE9E4; box-shadow:0 9px 25px rgba(25,67,65,.11);
}
.destination-photo img {
  width:100%; height:100%; object-fit:cover; display:block;
  transition:transform .45s ease; filter:saturate(.92);
}
.destination-photo:hover img { transform:scale(1.055); }
.destination-photo:after {
  content:""; position:absolute; inset:35% 0 0;
  background:linear-gradient(transparent,rgba(8,35,39,.82));
}
.destination-photo-caption {
  position:absolute; z-index:1; left:17px; right:14px; bottom:15px;
  display:flex; flex-direction:column; gap:4px; color:#fff;
}
.destination-photo-caption strong { font-size:16px; letter-spacing:.1px; }
.destination-photo-caption span { color:#E1F0EB; font-size:11px; }

/* Cards, charts, tables and typography */
.page-heading,.section-heading { color:#164B4D !important; }
.page-sub,.metric-note { color:#71858A !important; }
.metric {
  background:linear-gradient(145deg,#fff,#F5F9F6);
  border:1px solid #DDE9E3; border-radius:18px;
  box-shadow:0 9px 24px rgba(25,67,65,.065);
}
.metric-icon { background:linear-gradient(145deg,#E3F2EC,#E7F3F5); }
.metric-value { color:#0F5D59 !important; }
.metric-label { color:#71858A !important; }
.panel,[data-testid="stPlotlyChart"] {
  background:rgba(255,255,255,.91); border:1px solid #E0EAE5;
  border-radius:18px; box-shadow:0 8px 23px rgba(25,67,65,.05);
}
.insight {
  color:#164B4D; background:linear-gradient(110deg,#E7F3EE,#EDF5F5);
  border:1px solid #D8E8E0; border-radius:15px;
}
div[data-testid="stMetric"] {
  background:linear-gradient(145deg,#fff,#F5F9F6);
  border:1px solid #DDE9E3; border-radius:15px;
}
[data-testid="stDataFrame"] { border:1px solid #DDE9E3; border-radius:14px; }
.footer { color:#71858A; border-top:1px solid #DCE7E1; }
.footer b { color:#0F766E !important; }

@media (max-width:850px) {
  .destination-gallery { grid-template-columns:1fr; }
  .destination-photo { height:190px; }
  .login-hero { min-height:250px; padding:30px 24px; }
  .hero { min-height:220px; padding:28px 24px; }
}

</style>
""", unsafe_allow_html=True)


# ---------- AUTHENTICATION ----------
DB_PATH = Path("travel_users.db")
DATA_PATH = Path("travel_data.csv")

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("""CREATE TABLE IF NOT EXISTS users (
        email TEXT PRIMARY KEY, name TEXT NOT NULL, password_hash TEXT NOT NULL
    )""")
    return connection

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + ":" + digest.hex()

def verify_password(password, stored_hash):
    try:
        salt_hex, digest_hex = stored_hash.split(":", 1)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), 200_000
        ).hex()
        return hmac.compare_digest(digest, digest_hex)
    except (ValueError, TypeError):
        return False

def register_user(name, email, password):
    connection = get_db()
    try:
        connection.execute(
            "INSERT INTO users VALUES (?, ?, ?)",
            (email.strip().lower(), name.strip(), hash_password(password))
        )
        connection.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        connection.close()

def check_user(email, password):
    connection = get_db()
    row = connection.execute(
        "SELECT name, password_hash FROM users WHERE email = ?",
        (email.strip().lower(),)
    ).fetchone()
    connection.close()
    return row[0] if row and verify_password(password, row[1]) else None

def show_login():
    st.markdown("""
    <div class="login-hero">
      <div style="font-size:42px">✈️ 🌍</div>
      <div class="login-kicker">TRAVEL DEMAND ANALYSIS & DESTINATION INSIGHTS</div>
      <h1>Your next journey starts here</h1>
      <p>Create your personal account or sign in to explore destinations, travel demand and traveller preferences.</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, register_tab = st.tabs(["Sign in", "Create account"])

    with login_tab:
        st.markdown("### Welcome back")
        st.caption("Sign in with the email address and password you registered with.")
        with st.form("user_login_form", clear_on_submit=False):
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign in to Travel Insights", use_container_width=True)
        if submitted:
            if not email.strip() or not password:
                st.warning("Please enter your email address and password.")
            else:
                name = check_user(email, password)
                if name:
                    st.session_state.authenticated = True
                    st.session_state.display_name = name
                    st.rerun()
                else:
                    st.error("Email or password is incorrect. Please try again or create an account.")

    with register_tab:
        st.markdown("### Create your account")
        st.caption("New here? Register once to access your travel insights dashboard.")
        with st.form("user_register_form", clear_on_submit=False):
            name = st.text_input("Full name", placeholder="Enter your name")
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Create password", type="password", placeholder="At least 8 characters")
            confirm = st.text_input("Confirm password", type="password", placeholder="Re-enter your password")
            submitted = st.form_submit_button("Create my account", use_container_width=True)
        if submitted:
            if not name.strip() or not email.strip() or not password:
                st.warning("Please fill in all fields.")
            elif "@" not in email or "." not in email.rsplit("@", 1)[-1]:
                st.warning("Please enter a valid email address.")
            elif len(password) < 8:
                st.warning("Password must contain at least 8 characters.")
            elif password != confirm:
                st.error("Passwords do not match.")
            elif register_user(name, email, password):
                st.success("Your account has been created. Please open the Sign in tab to log in.")
            else:
                st.error("An account with this email already exists. Please sign in instead.")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "display_name" not in st.session_state:
    st.session_state.display_name = ""

if not st.session_state.authenticated:
    show_login()
    st.stop()

# ---------- SAMPLE DATA ----------
sample = pd.DataFrame({
    "Destination": ["Goa","Kerala","Bangalore","Manali","Ooty","Mysore",
                    "Goa","Kerala","Manali","Bangalore","Ooty","Mysore"],
    "Month": ["January","February","March","April","May","June",
              "July","August","September","October","November","December"],
    "Visitors": [450,430,440,290,290,280,200,180,160,150,140,130],
    "Budget": [8000,9000,4000,12000,6000,5000,8500,9500,11000,4500,6500,5500],
    "Transport": ["Bus","Train","Car","Flight","Bus","Train",
                  "Flight","Car","Bus","Train","Car","Flight"],
    "Rating": [4.5,4.6,4.0,4.8,4.2,4.4,4.5,4.3,4.7,4.1,4.2,4.4]
})
df = sample.copy()

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:15px 4px 19px">
      <div style="font-size:43px">✈️</div>
      <div style="font-size:20px;font-weight:900;letter-spacing:.8px">TRAVEL INSIGHTS</div>
      <div style="font-size:10px;opacity:.8;letter-spacing:1px;margin-top:5px">
        DEMAND & DESTINATION INTELLIGENCE
      </div>
    </div>
    <hr>
    <div style="font-size:11px;font-weight:800;letter-spacing:1.5px;margin:10px 0">
      NAVIGATION
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["Overview", "Destination Insights", "Travel Demand",
         "Budget Analysis", "Transport Analysis", "Tourist Ratings", "Data Explorer"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown(f"**Welcome, {st.session_state.display_name} 👋**")
    st.caption("You are signed in to your travel account.")

    st.markdown("### 📂 Upload your dataset")
    upload = st.file_uploader("Choose a CSV file", type=["csv"])

    if st.button("Log out", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.display_name = ""
        st.rerun()

    st.markdown("---")
    st.markdown("### 🔎 Dashboard filters")
    # Filters are populated after the dataset is loaded below.

if DATA_PATH.exists():
    try:
        df = pd.read_csv(DATA_PATH)
    except Exception as e:
        st.error(f"Could not read the saved dataset: {e}")
        st.stop()

if upload is not None:
    try:
        uploaded_df = pd.read_csv(upload)
        uploaded_df.to_csv(DATA_PATH, index=False)
        df = uploaded_df
        st.sidebar.success("CSV uploaded and saved successfully")
    except Exception as e:
        st.error(f"Could not read this CSV file: {e}")
        st.stop()

required = ["Destination", "Month", "Visitors", "Budget", "Transport", "Rating"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error("Your CSV is missing these required columns: " + ", ".join(missing))
    st.info("Required headings: Destination, Month, Visitors, Budget, Transport, Rating")
    st.stop()

for col in ["Visitors", "Budget", "Rating"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna(subset=required).copy()
if df.empty:
    st.warning("There are no valid rows in this dataset.")
    st.stop()

with st.sidebar:
    destination_options = ["All destinations"] + sorted(df["Destination"].astype(str).unique())
    month_order = ["January","February","March","April","May","June",
                   "July","August","September","October","November","December"]
    existing_months = [m for m in month_order if m in df["Month"].astype(str).unique()]
    other_months = sorted(set(df["Month"].astype(str)) - set(existing_months))
    month_options = ["All months"] + existing_months + other_months
    chosen_destination = st.selectbox("Destination", destination_options)
    chosen_month = st.selectbox("Month", month_options)

filtered = df.copy()
if chosen_destination != "All destinations":
    filtered = filtered[filtered["Destination"].astype(str) == chosen_destination]
if chosen_month != "All months":
    filtered = filtered[filtered["Month"].astype(str) == chosen_month]
if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

palette = ["#0F766E", "#2A9D8F", "#5BC0BE", "#E07A5F", "#D6A85F", "#547A9B"]
month_sort = {m:i for i,m in enumerate(month_order)}

def heading(title, subtitle):
    st.markdown(f'<div class="page-heading">{title}</div><div class="page-sub">{subtitle}</div>',
                unsafe_allow_html=True)

def chart_style(fig, height=350):
    fig.update_layout(
        height=height, template="plotly_white",
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        margin=dict(l=15,r=15,t=55,b=20),
        font=dict(family="Arial", color="#334E68"),
        title_font=dict(size=16, color="#123B45"),
        legend_title_text=""
    )
    return fig

def metric_card(icon, label, value, note):
    st.markdown(f"""
    <div class="metric">
      <div class="metric-top">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
      </div>
      <div class="metric-value">{value}</div>
      <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- BRAND STRIP ----------
st.markdown(f"""
<div class="brand-row">
  <div class="brand-name">✈ TRAVEL INSIGHTS</div>
  <div class="brand-tag">TRAVEL DEMAND ANALYSIS & DESTINATION INTELLIGENCE</div>
</div>
""", unsafe_allow_html=True)

# ---------- OVERVIEW ----------
if page == "Overview":
    st.markdown("""
    <div class="hero">
      <div class="hero-emoji">🌍 ✈️</div>
      <div class="hero-kicker">TRAVEL ANALYTICS PLATFORM</div>
      <h1>Discover Your Next Destination</h1>
      <p>Explore travel trends, popular destinations, tourism demand and traveller preferences — all in one place.</p>
    </div>
    """, unsafe_allow_html=True)


    st.markdown("""
    <div class="destination-gallery">
      <div class="destination-photo">
        <img src="https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=900&q=85" alt="Tropical beach destination">
        <div class="destination-photo-caption"><strong>Coastal escapes</strong><span>Beaches · Sunsets · Relaxation</span></div>
      </div>
      <div class="destination-photo">
        <img src="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=900&q=85" alt="Kerala backwaters">
        <div class="destination-photo-caption"><strong>Backwater journeys</strong><span>Nature · Culture · Slow travel</span></div>
      </div>
      <div class="destination-photo">
        <img src="https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=900&q=85" alt="Snow-covered mountain destination">
        <div class="destination-photo-caption"><strong>Mountain retreats</strong><span>Adventure · Views · Fresh air</span></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    heading("Dashboard Overview", "A visual summary of travel patterns and destination performance.")

    total_visitors = int(filtered["Visitors"].sum())
    destination_count = filtered["Destination"].nunique()
    avg_budget = filtered["Budget"].mean()
    avg_rating = filtered["Rating"].mean()

    cols = st.columns(4, gap="medium")
    values = [
        ("👥","TOTAL VISITORS",f"{total_visitors:,}","Visitors in the selected records"),
        ("🌐","DESTINATIONS",f"{destination_count}","Unique destinations"),
        ("💳","AVERAGE BUDGET",f"₹{avg_budget:,.0f}","Average spend per travel record"),
        ("⭐","AVERAGE RATING",f"{avg_rating:.1f}/5","Average tourist rating")
    ]
    for col, item in zip(cols, values):
        with col:
            metric_card(*item)

    st.markdown('<div class="section-heading">📊 Explore travel patterns</div>', unsafe_allow_html=True)
    left, right = st.columns([1.35, 1], gap="large")

    dest = filtered.groupby("Destination", as_index=False)["Visitors"].sum().sort_values("Visitors", ascending=False)
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        fig = px.bar(dest, x="Destination", y="Visitors", color="Destination",
                     text="Visitors", color_discrete_sequence=palette, title="Popular destinations")
        fig.update_traces(textposition="outside", marker_line_width=0)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Visitors")
        st.plotly_chart(chart_style(fig, 345), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        transport = filtered["Transport"].value_counts().rename_axis("Transport").reset_index(name="Trips")
        fig = px.pie(transport, names="Transport", values="Trips", hole=.62,
                     color_discrete_sequence=palette, title="Transport preferences")
        fig.update_traces(textinfo="percent", textposition="inside")
        st.plotly_chart(chart_style(fig, 345), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-heading">📈 Monthly travel demand</div>', unsafe_allow_html=True)
    monthly = filtered.groupby("Month", as_index=False)["Visitors"].sum()
    monthly["_order"] = monthly["Month"].astype(str).map(month_sort).fillna(99)
    monthly = monthly.sort_values("_order")
    fig = px.area(monthly, x="Month", y="Visitors", markers=True,
                  color_discrete_sequence=["#0F766E"], title="Visitor demand by month")
    fig.update_traces(line=dict(width=3), fill="tozeroy", fillcolor="rgba(91,192,190,.20)")
    st.plotly_chart(chart_style(fig, 320), use_container_width=True)

    st.markdown('<div class="section-heading">🏆 Destination leaderboard</div>', unsafe_allow_html=True)
    leaderboard = dest.head(5).reset_index(drop=True)
    leaderboard.index = leaderboard.index + 1
    leaderboard.index.name = "Rank"
    st.dataframe(leaderboard, use_container_width=True)

# ---------- DESTINATION INSIGHTS ----------
elif page == "Destination Insights":
    heading("🌍 Destination Insights", "Compare locations and identify the most visited destinations.")
    dest = filtered.groupby("Destination", as_index=False).agg(
        Visitors=("Visitors","sum"), Average_Budget=("Budget","mean"), Average_Rating=("Rating","mean")
    ).sort_values("Visitors", ascending=False)
    fig = px.bar(dest, x="Destination", y="Visitors", color="Visitors", text="Visitors",
                 color_continuous_scale=["#D9EEE9","#2A9D8F","#0F766E"], title="Destination popularity")
    fig.update_traces(textposition="outside")
    st.plotly_chart(chart_style(fig, 390), use_container_width=True)
    st.markdown("### Destination comparison")
    st.dataframe(dest.round(2), use_container_width=True, hide_index=True)
    if not dest.empty:
        top = dest.iloc[0]
        st.markdown(f'<div class="insight">🏆 <b>{top["Destination"]}</b> is the most visited destination in the selected data, with <b>{int(top["Visitors"]):,}</b> visitors.</div>', unsafe_allow_html=True)

# ---------- TRAVEL DEMAND ----------
elif page == "Travel Demand":
    heading("📈 Travel Demand Analysis", "Study how visitor numbers vary across the months.")
    monthly = filtered.groupby("Month", as_index=False)["Visitors"].sum()
    monthly["_order"] = monthly["Month"].astype(str).map(month_sort).fillna(99)
    monthly = monthly.sort_values("_order")
    fig = px.line(monthly, x="Month", y="Visitors", markers=True,
                  color_discrete_sequence=["#0F766E"], title="Monthly visitor demand")
    fig.update_traces(line=dict(width=4), marker=dict(size=10))
    st.plotly_chart(chart_style(fig, 390), use_container_width=True)
    if not monthly.empty:
        peak = monthly.loc[monthly["Visitors"].idxmax()]
        low = monthly.loc[monthly["Visitors"].idxmin()]
        a,b = st.columns(2)
        a.metric("🔥 Highest demand month", str(peak["Month"]), f'{int(peak["Visitors"]):,} visitors')
        b.metric("🌙 Lowest demand month", str(low["Month"]), f'{int(low["Visitors"]):,} visitors')
    st.dataframe(monthly.drop(columns="_order"), use_container_width=True, hide_index=True)

# ---------- BUDGET ANALYSIS ----------
elif page == "Budget Analysis":
    heading("💳 Budget Analysis", "Understand and compare average travel spending by destination.")
    budget = filtered.groupby("Destination", as_index=False)["Budget"].mean().sort_values("Budget", ascending=False)
    fig = px.bar(budget, x="Destination", y="Budget", color="Destination",
                 text_auto=".0f", color_discrete_sequence=palette, title="Average budget by destination")
    fig.update_layout(showlegend=False, yaxis_title="Average budget (₹)")
    st.plotly_chart(chart_style(fig, 390), use_container_width=True)
    st.metric("Overall average budget", f'₹{filtered["Budget"].mean():,.2f}')
    st.dataframe(budget.round(2), use_container_width=True, hide_index=True)

# ---------- TRANSPORT ANALYSIS ----------
elif page == "Transport Analysis":
    heading("🚌 Transport Analysis", "Explore which transport options appear most often in the travel records.")
    transport = filtered["Transport"].value_counts().rename_axis("Transport").reset_index(name="Trips")
    left,right = st.columns([1.15,1], gap="large")
    with left:
        fig = px.pie(transport, names="Transport", values="Trips", hole=.58,
                     color_discrete_sequence=palette, title="Transport mode share")
        fig.update_traces(textinfo="label+percent")
        st.plotly_chart(chart_style(fig, 380), use_container_width=True)
    with right:
        fig = px.bar(transport, x="Transport", y="Trips", color="Transport",
                     text="Trips", color_discrete_sequence=palette, title="Number of records by transport")
        fig.update_layout(showlegend=False)
        st.plotly_chart(chart_style(fig, 380), use_container_width=True)
    st.dataframe(transport, use_container_width=True, hide_index=True)

# ---------- TOURIST RATINGS ----------
elif page == "Tourist Ratings":
    heading("⭐ Tourist Ratings", "Compare average traveller ratings for each destination.")
    ratings = filtered.groupby("Destination", as_index=False)["Rating"].mean().sort_values("Rating", ascending=False)
    fig = px.bar(ratings, x="Destination", y="Rating", color="Rating", text_auto=".2f",
                 range_y=[0,5], color_continuous_scale=["#F4EBDD","#2A9D8F","#0F766E"],
                 title="Average destination rating")
    st.plotly_chart(chart_style(fig, 390), use_container_width=True)
    st.dataframe(ratings.round(2), use_container_width=True, hide_index=True)
    if not ratings.empty:
        top = ratings.iloc[0]
        st.markdown(f'<div class="insight">⭐ Highest average rating: <b>{top["Destination"]}</b> ({top["Rating"]:.2f}/5).</div>', unsafe_allow_html=True)

# ---------- DATA EXPLORER ----------
elif page == "Data Explorer":
    heading("📋 Data Explorer", "Inspect the selected travel dataset and export it as a CSV file.")
    a,b,c = st.columns(3)
    a.metric("Travel records", f"{len(filtered):,}")
    b.metric("Destinations", f'{filtered["Destination"].nunique():,}')
    c.metric("Total visitors", f'{int(filtered["Visitors"].sum()):,}')
    st.markdown("### Travel dataset")
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered dataset", csv, "travel_insights_data.csv", "text/csv")

st.markdown("""
<div class="footer">
  <div style="font-size:24px">✈️ 🌍</div>
  <b style="color:#0F766E;letter-spacing:1px">TRAVEL DEMAND ANALYSIS & DESTINATION INSIGHTS</b><br>
  Discover · Analyse · Explore · Travel<br>
  <span>Academic Data Analytics Project</span>
</div>
""", unsafe_allow_html=True)
