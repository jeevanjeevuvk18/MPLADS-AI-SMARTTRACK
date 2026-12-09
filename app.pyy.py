import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "MPLADS_Dashboard_Data.csv"

st.set_page_config(page_title="Karnataka MPLADS | AI Monitor", page_icon="🏛️", layout="wide")

st.markdown("""
<style>
.stApp {background:#f4f0df;color:#183b2b}
[data-testid="stHeader"] {background:rgba(244,240,223,0.95)}
.hero {background:linear-gradient(120deg,#123d2b,#1f6244);padding:28px 32px;border-radius:18px;color:#fff;border:2px solid #c7a85a}
.hero h1 {color:#fff;margin:0;font-size:34px}
.hero p {color:#f4edcf;margin:8px 0 0}
.section {color:#17452f;border-bottom:2px solid #c7a85a;padding-bottom:7px}
.metric {background:#fffdf5;border:1px solid #d8cda9;border-radius:12px;padding:15px}
.small {color:#665f4c;font-size:12px}
div[data-testid="stMetric"] {background:#fffdf5;border:1px solid #d8cda9;padding:14px;border-radius:12px}
</style>
""", unsafe_allow_html=True)

def load_data():
    if DATA.exists():
        return pd.read_csv(DATA)
    return pd.DataFrame()

st.markdown("""
<div class="hero">
  <div style="font-size:14px;letter-spacing:2px;color:#e6d39a">GOVERNMENT DEVELOPMENT MONITORING • KARNATAKA</div>
  <h1>ಕರ್ನಾಟಕ MPLADS | AI Monitor</h1>
  <p>Transparent • Data-driven • Citizen-focused development monitoring</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🏛️ MPLADS AI Monitor")
    page = st.radio("Navigate", ["Overview", "Project Explorer", "Financial Analysis", "AI Insights", "About & Data"])
    st.divider()
    st.caption("Prototype dashboard. Verify all figures against official MPLADS records before public use.")

df = load_data()
if not df.empty:
    for c in ["Sanctioned Amount (₹ lakh)", "Released Amount (₹ lakh)", "Expenditure (₹ lakh)", "Progress (%)"]:
        if c in df.columns: df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    if "Status" not in df: df["Status"]="Not specified"
    if "District" not in df: df["District"]="Not specified"

if page == "Overview":
    st.markdown('<h2 class="section">Karnataka Development Overview</h2>', unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    if not df.empty:
        a.metric("Projects listed", f"{len(df):,}")
        b.metric("Sanctioned (₹ lakh)", f"{df.get('Sanctioned Amount (₹ lakh)',pd.Series([0])).sum():,.1f}")
        c.metric("Expenditure (₹ lakh)", f"{df.get('Expenditure (₹ lakh)',pd.Series([0])).sum():,.1f}")
        avg=df["Progress (%)"].mean() if "Progress (%)" in df else 0
        d.metric("Average progress",f"{avg:.1f}%")
    else:
        for col,label in zip([a,b,c,d],["Projects listed","Sanctioned amount","Expenditure","Average progress"]):
            col.metric(label,"Upload data")
    st.markdown("### Karnataka leadership")
    l,r=st.columns(2)
    with l:
        st.info("Chief Minister of Karnataka\n\nAdd the current official portrait in the sidebar image uploader below.")
        cm=st.file_uploader("Upload CM official photograph",type=["png","jpg","jpeg"],key="cm")
        if cm: st.image(cm,width=190)
    with r:
        st.info("Minister / Department leadership\n\nAdd the relevant minister's official portrait.")
        minister=st.file_uploader("Upload Minister official photograph",type=["png","jpg","jpeg"],key="minister")
        if minister: st.image(minister,width=190)
    st.markdown("### Karnataka government visual identity")
    x,y=st.columns([1,2])
    with x:
        st.markdown("<div style='background:#f4d64e;color:#a20f20;padding:18px;border-radius:10px;text-align:center;font-weight:bold'>KARNATAKA<br/>STATE COLOURS</div>",unsafe_allow_html=True)
    with y:
        st.markdown("**Vidhana Soudha / Government infrastructure gallery**")
        gallery=st.file_uploader("Add Vidhana Soudha and infrastructure photographs",type=["png","jpg","jpeg"],accept_multiple_files=True)
        if gallery:
            cols=st.columns(min(3,len(gallery)))
            for i,img in enumerate(gallery): cols[i%len(cols)].image(img, use_container_width=True)
    if not df.empty and "District" in df:
        st.markdown("### Projects by district")
        st.plotly_chart(px.histogram(df,x="District",color="Status",title="Project distribution by district"),use_container_width=True)
    else:
        st.warning("No project dataset loaded yet. Use About & Data to upload the official CSV. The bundled CSV is clearly marked as illustrative demo data.")

elif page == "Project Explorer":
    st.markdown('<h2 class="section">Project Explorer</h2>',unsafe_allow_html=True)
    if df.empty: st.warning("Upload a CSV dataset in About & Data.")
    else:
        districts=sorted(df["District"].dropna().astype(str).unique())
        chosen=st.multiselect("Filter districts",districts,default=districts)
        view=df[df["District"].astype(str).isin(chosen)]
        if "Status" in view:
            statuses=sorted(view["Status"].dropna().astype(str).unique())
            s=st.multiselect("Filter status",statuses,default=statuses)
            view=view[view["Status"].astype(str).isin(s)]
        st.dataframe(view,use_container_width=True,hide_index=True)
        st.download_button("Download filtered projects",view.to_csv(index=False).encode(), "mplads_filtered.csv","text/csv")

elif page == "Financial Analysis":
    st.markdown('<h2 class="section">Financial Analysis</h2>',unsafe_allow_html=True)
    if df.empty: st.warning("Upload a CSV dataset in About & Data.")
    else:
        required=["Sanctioned Amount (₹ lakh)","Released Amount (₹ lakh)","Expenditure (₹ lakh)"]
        if all(c in df for c in required):
            sums=df[required].sum().reset_index()
            sums.columns=["Financial category","Amount (₹ lakh)"]
            st.plotly_chart(px.bar(sums,x="Financial category",y="Amount (₹ lakh)",title="Sanctioned vs released vs expenditure"),use_container_width=True)
            df["Unspent (₹ lakh)"]=(df[required[1]]-df[required[2]]).clip(lower=0)
            st.plotly_chart(px.bar(df,x="Project Name" if "Project Name" in df else df.columns[0],y="Unspent (₹ lakh)",title="Indicative unspent released amount"),use_container_width=True)
        else: st.error("CSV must contain the three financial columns shown in the data template.")

elif page == "AI Insights":
    st.markdown('<h2 class="section">AI-assisted Monitoring Insights</h2>',unsafe_allow_html=True)
    st.caption("Rule-based prototype insights, not an official audit or proof of irregularity.")
    if df.empty: st.warning("Upload a dataset to generate insights.")
    else:
        if "Progress (%)" in df:
            delayed=df[df["Progress (%)"]<40]
            st.metric("Projects below 40% reported progress",len(delayed))
            if len(delayed): st.dataframe(delayed,use_container_width=True,hide_index=True)
        if all(c in df for c in ["Released Amount (₹ lakh)","Expenditure (₹ lakh)"]):
            risk=df[(df["Released Amount (₹ lakh)"]>0)&(df["Expenditure (₹ lakh)"]/df["Released Amount (₹ lakh)"]<0.25)]
            st.metric("Projects with expenditure below 25% of release",len(risk))
            if len(risk): st.dataframe(risk,use_container_width=True,hide_index=True)
        st.info("These are screening indicators only. Validate dates, sanctioned scope, work status and official records before drawing conclusions.")

else:
    st.markdown('<h2 class="section">About & Data</h2>',unsafe_allow_html=True)
    st.write("This student prototype is designed to analyse MPLADS project and financial records. It is not an official Government of India or Government of Karnataka portal.")
    st.markdown("### Upload official data")
    uploaded=st.file_uploader("Upload your verified MPLADS CSV",type=["csv"])
    if uploaded:
        try:
            new=pd.read_csv(uploaded)
            st.success(f"Loaded {len(new)} records for this session.")
            st.dataframe(new.head(20),use_container_width=True)
            st.download_button("Download uploaded data copy",uploaded.getvalue(),"uploaded_mplads_data.csv","text/csv")
            st.caption("To use this data permanently, replace data/MPLADS_Dashboard_Data.csv with your verified CSV.")
        except Exception as e: st.error(f"Could not read CSV: {e}")
    st.markdown("### Required CSV columns")
    st.code("Project ID, Project Name, District, MP Name, Work Type, Sanctioned Amount (₹ lakh), Released Amount (₹ lakh), Expenditure (₹ lakh), Progress (%), Status")
    st.markdown("### Official portal")
    st.markdown("[MPLADS Government Portal](https://mplads.gov.in/)")
    st.markdown("[Ministry of Statistics and Programme Implementation](https://www.mospi.gov.in/)")
    st.warning("The included sample CSV is illustrative only. Do not present its figures as real government data.")
    st.markdown("### Design assets")
    st.write("Use approved, current official portraits and photographs. Upload them in Overview; this avoids displaying outdated or incorrectly identified public officials.")
