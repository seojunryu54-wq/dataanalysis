import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import norm

# ---------------------------------------------------------
# 0. Page Configuration & Helper Functions
# ---------------------------------------------------------
st.set_page_config(
    page_title="Production Quality Control Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

def apply_dark_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FFFFFF", size=12),
        legend=dict(font=dict(color="#FFFFFF"))
    )
    return fig

def guess_column(df_cols, keywords):
    for kw in keywords:
        for col in df_cols:
            col_clean = str(col).lower().replace("_", "").replace(" ", "").replace("-", "")
            if kw.lower() in col_clean:
                return col
    return None

if "active_category" not in st.session_state:
    st.session_state["active_category"] = "1. Production Yield Dashboard"
if "active_param" not in st.session_state:
    st.session_state["active_param"] = None

# ---------------------------------------------------------
# 1. Sidebar - File Upload & Column Mapping
# ---------------------------------------------------------
st.sidebar.title("Quality Dashboard")

uploaded_file = st.sidebar.file_uploader(
    "Upload Production Data (CSV, XLSX)", 
    type=["csv", "xlsx", "xls"]
)

if uploaded_file is None:
    st.title("Production Quality Control Dashboard")
    st.info("Please upload a CSV or XLSX file using the sidebar menu on the left to start.")
else:
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            xl = pd.ExcelFile(uploaded_file)
            sheet_name = "ProductionData" if "ProductionData" in xl.sheet_names else xl.sheet_names[0]
            df = pd.read_excel(uploaded_file, sheet_name=sheet_name)
        st.sidebar.success(f"Loaded {len(df):,} records successfully!")
    except Exception as e:
        st.error(f"Failed to load file: {e}")
        st.stop()

    cols = list(df.columns)
    st.sidebar.markdown("---")

    with st.sidebar.expander("Column Mapping Settings", expanded=False):
        default_unit = guess_column(cols, ["serial", "sn", "unit", "meter", "barcode", "id"])
        default_ts = guess_column(cols, ["time", "date", "timestamp"])
        default_stn = guess_column(cols, ["station", "ate", "line", "tester", "stn"])
        default_res = guess_column(cols, ["result", "status", "pass", "judge", "outcome"])
        default_fail = guess_column(cols, ["fail", "reason", "symptom", "error", "item", "failed"])
        default_time = guess_column(cols, ["duration", "testtime", "sec", "time_sec", "elapsed"])
        default_retry = guess_column(cols, ["retry", "attempt", "try", "count"])

        col_unit = st.selectbox("Unit / Serial No. Column", [None] + cols, index=(cols.index(default_unit) + 1) if default_unit in cols else 0, key="map_unit")
        col_ts = st.selectbox("Timestamp Column", [None] + cols, index=(cols.index(default_ts) + 1) if default_ts in cols else 0, key="map_ts")
        col_stn = st.selectbox("Station Column", [None] + cols, index=(cols.index(default_stn) + 1) if default_stn in cols else (1 if len(cols) > 0 else 0), key="map_stn")
        col_res = st.selectbox("Result Status Column", [None] + cols, index=(cols.index(default_res) + 1) if default_res in cols else (2 if len(cols) > 1 else 0), key="map_res")
        col_fail = st.selectbox("Failure Reason Column", [None] + cols, index=(cols.index(default_fail) + 1) if default_fail in cols else 0, key="map_fail")
        col_ttime = st.selectbox("Test Duration Column", [None] + cols, index=(cols.index(default_time) + 1) if default_time in cols else 0, key="map_time")
        col_retry = st.selectbox("Retry Count Column", [None] + cols, index=(cols.index(default_retry) + 1) if default_retry in cols else 0, key="map_retry")

    all_numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    exclude_keywords = ["station", "stn", "ate", "id", "index", "serial", "retry", "attempt", "unnamed"]
    clean_param_cols = [c for c in all_numeric_cols if not any(kw in str(c).lower() for kw in exclude_keywords)]
    if not clean_param_cols:
        clean_param_cols = all_numeric_cols

    if st.session_state["active_param"] not in clean_param_cols and clean_param_cols:
        st.session_state["active_param"] = clean_param_cols[0]

    if col_ts and col_ts in df.columns:
        try:
            df[col_ts] = pd.to_datetime(df[col_ts], errors='coerce')
            df = df.sort_values(col_ts).reset_index(drop=True)
        except Exception:
            pass

    # Build a reliable attempt number for retry analysis.
    # A column named "retry" usually stores the number of retries:
    # 0 retries = passed on attempt 1, 1 retry = passed on attempt 2.
    # A column named "attempt" or "try" usually stores the attempt number directly.
    if col_retry and col_retry in df.columns:
        retry_values = pd.to_numeric(df[col_retry], errors="coerce")
        retry_column_name = str(col_retry).lower()

        if "retry" in retry_column_name:
            df["Attempt_Number"] = retry_values + 1
        else:
            df["Attempt_Number"] = retry_values

        df.loc[df["Attempt_Number"] < 1, "Attempt_Number"] = np.nan

    elif col_unit and col_unit in df.columns:
        # When no retry field exists, infer the attempt number from repeated
        # serial numbers in chronological order.
        df["Attempt_Number"] = df.groupby(col_unit, dropna=False).cumcount() + 1

    else:
        # Retry distribution cannot be determined without either a retry field
        # or a unit identifier.
        df["Attempt_Number"] = np.nan

    if col_res and col_res in df.columns:
        res_upper = df[col_res].astype(str).str.upper()
        df["Pass_Fail_Group"] = np.where(res_upper.str.contains("PASS|OK|1|SUCCESS", na=False), "PASSED", "FAILED")
    else:
        df["Pass_Fail_Group"] = "PASSED"

    # ---------------------------------------------------------
    # Sidebar Navigation Menu
    # ---------------------------------------------------------
    st.sidebar.markdown("---")
    st.sidebar.subheader("Navigation")

    if st.sidebar.button("1. Production Yield Dashboard", use_container_width=True, key="nav_1"):
        st.session_state["active_category"] = "1. Production Yield Dashboard"

    with st.sidebar.expander("2. Operator Performance", expanded=(st.session_state["active_category"] == "2. Operator Performance Monitoring")):
        selected_p2 = st.selectbox("Select Parameter", clean_param_cols if clean_param_cols else [""], key="sb_p2")
        if st.button("Confirm", key="btn_p2", use_container_width=True):
            st.session_state["active_category"] = "2. Operator Performance Monitoring"
            st.session_state["active_param"] = selected_p2

    if st.sidebar.button("3. Manufacturing Line Monitoring", use_container_width=True, key="nav_3"):
        st.session_state["active_category"] = "3. Manufacturing Line Monitoring"

    with st.sidebar.expander("4. Control Charts & Histograms", expanded=(st.session_state["active_category"] == "4. Control Charts & Histograms")):
        selected_p4 = st.selectbox("Select Parameter", clean_param_cols if clean_param_cols else [""], key="sb_p4")
        if st.button("Confirm", key="btn_p4", use_container_width=True):
            st.session_state["active_category"] = "4. Control Charts & Histograms"
            st.session_state["active_param"] = selected_p4

    with st.sidebar.expander("5. Compare Station", expanded=(st.session_state["active_category"] == "5. Compare Station")):
        selected_p5 = st.selectbox("Select Parameter", clean_param_cols if clean_param_cols else [""], key="sb_p5")
        if st.button("Confirm", key="btn_p5", use_container_width=True):
            st.session_state["active_category"] = "5. Compare Station"
            st.session_state["active_param"] = selected_p5

    with st.sidebar.expander("6. Trend / Tendency Monitoring", expanded=(st.session_state["active_category"] == "6. Trend / Tendency Monitoring")):
        selected_p6 = st.selectbox("Select Parameter", clean_param_cols if clean_param_cols else [""], key="sb_p6")
        if st.button("Confirm", key="btn_p6", use_container_width=True):
            st.session_state["active_category"] = "6. Trend / Tendency Monitoring"
            st.session_state["active_param"] = selected_p6

    with st.sidebar.expander("7. PASS vs FAIL Comparison", expanded=(st.session_state["active_category"] == "7. PASS vs FAIL Comparison")):
        selected_p7 = st.selectbox("Select Parameter", clean_param_cols if clean_param_cols else [""], key="sb_p7")
        if st.button("Confirm", key="btn_p7", use_container_width=True):
            st.session_state["active_category"] = "7. PASS vs FAIL Comparison"
            st.session_state["active_param"] = selected_p7

    active_cat = st.session_state["active_category"]
    active_p = st.session_state["active_param"]

    # ---------------------------------------------------------
    # Views Implementation
    # ---------------------------------------------------------
    if active_cat == "1. Production Yield Dashboard":
        st.title("Production Yield Dashboard")
        
        total_units = len(df)
        passed_df = df[df["Pass_Fail_Group"] == "PASSED"]
        failed_df = df[df["Pass_Fail_Group"] == "FAILED"]
        
        passed_count = len(passed_df)
        failed_count = len(failed_df)
        pass_rate = (passed_count / total_units * 100) if total_units > 0 else 0
        fail_rate = (failed_count / total_units * 100) if total_units > 0 else 0
        
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Tested Units", f"{total_units:,} pcs")
        m2.metric("PASSED Units", f"{passed_count:,} pcs", delta=f"{pass_rate:.1f}%", delta_color="off")
        m3.metric("FAILED Units", f"{failed_count:,} pcs", delta=f"{fail_rate:.1f}%", delta_color="off")
        
        st.markdown("---")
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Yield Rate Breakdown")
            fig_yield = px.pie(
                names=["PASSED", "FAILED"], values=[passed_count if passed_count > 0 else 1, failed_count],
                color=["PASSED", "FAILED"], color_discrete_map={"PASSED": "#2ECC71", "FAILED": "#E74C3C"}, hole=0.4
            )
            fig_yield.update_traces(textinfo="label+percent+value", textfont=dict(color="#FFFFFF", size=13))
            st.plotly_chart(apply_dark_theme(fig_yield), use_container_width=True)
            
            sc1, sc2 = st.columns(2)
            sc1.metric("Passed Devices", f"{passed_count:,} pcs", delta=f"{pass_rate:.1f}%", delta_color="off")
            sc2.metric("Failed Devices", f"{failed_count:,} pcs", delta=f"{fail_rate:.1f}%", delta_color="off")
            
        with c2:
            st.subheader("Passed Units by Final Attempt")

            retry_series = pd.to_numeric(
                passed_df["Attempt_Number"], errors="coerce"
            ).dropna()

            if retry_series.empty:
                st.info(
                    "Retry data is unavailable. Map a retry/attempt column or "
                    "a unit serial number column in Column Mapping Settings."
                )
            else:
                retry_series = retry_series.round().astype(int)

                attempt_breakdown = pd.DataFrame(
                    {
                        "Final Attempt": [
                            "Passed on Attempt 1",
                            "Passed on Attempt 2",
                            "Passed on Attempt 3 or Later",
                        ],
                        "Units": [
                            int((retry_series == 1).sum()),
                            int((retry_series == 2).sum()),
                            int((retry_series >= 3).sum()),
                        ],
                    }
                )

                # Keep all categories visible, including categories with zero units.
                fig_retry = px.pie(
                    attempt_breakdown,
                    names="Final Attempt",
                    values="Units",
                    color="Final Attempt",
                    color_discrete_map={
                        "Passed on Attempt 1": "#27AE60",
                        "Passed on Attempt 2": "#F1C40F",
                        "Passed on Attempt 3 or Later": "#E67E22",
                    },
                )
                fig_retry.update_traces(
                    textinfo="label+percent+value",
                    textposition="inside",
                    hovertemplate="<b>%{label}</b><br>Units: %{value}<br>Share: %{percent}<extra></extra>",
                )
                fig_retry.update_layout(
                    showlegend=True,
                    legend_title_text=None,
                )
                st.plotly_chart(
                    apply_dark_theme(fig_retry),
                    use_container_width=True,
                )

                try1, try2, try3_plus = attempt_breakdown["Units"].tolist()
                valid_retry_total = int(attempt_breakdown["Units"].sum())

                rc1, rc2, rc3 = st.columns(3)
                rc1.metric(
                    "First-Attempt Pass",
                    f"{try1:,} units",
                    delta=f"{try1 / valid_retry_total * 100:.1f}%"
                    if valid_retry_total else "0.0%",
                    delta_color="off",
                )
                rc2.metric(
                    "Second-Attempt Pass",
                    f"{try2:,} units",
                    delta=f"{try2 / valid_retry_total * 100:.1f}%"
                    if valid_retry_total else "0.0%",
                    delta_color="off",
                )
                rc3.metric(
                    "Third-or-Later Pass",
                    f"{try3_plus:,} units",
                    delta=f"{try3_plus / valid_retry_total * 100:.1f}%"
                    if valid_retry_total else "0.0%",
                    delta_color="off",
                )

                missing_retry_count = passed_count - valid_retry_total
                if missing_retry_count > 0:
                    st.caption(
                        f"Retry information is missing for "
                        f"{missing_retry_count:,} passed units."
                    )

    elif active_cat == "2. Operator Performance Monitoring":
        st.title("Operator Performance Monitoring")
        if active_p and active_p in df.columns:
            st.subheader(f"Station Distribution & Quartile Breakdown: {active_p}")
            df_plot = df.copy()
            df_plot[active_p] = pd.to_numeric(df_plot[active_p], errors='coerce')
            stn_col = col_stn if (col_stn and col_stn in df.columns) else cols[0]
            df_plot[stn_col] = df_plot[stn_col].astype(str)
            df_plot = df_plot.dropna(subset=[active_p])
            
            if len(df_plot) > 0:
                fig_box = px.box(
                    df_plot, x=stn_col, y=active_p, color=stn_col,
                    points="all", title=f"{active_p} Distribution by Station"
                )
                fig_box.update_layout(height=450, xaxis_title="Station", yaxis_title=active_p)
                st.plotly_chart(apply_dark_theme(fig_box), use_container_width=True)
                
                s_min = df_plot[active_p].min()
                s_q1 = df_plot[active_p].quantile(0.25)
                s_med = df_plot[active_p].median()
                s_q3 = df_plot[active_p].quantile(0.75)
                s_max = df_plot[active_p].max()
                total_n = len(df_plot)
                
                cnt_min = int((df_plot[active_p] == s_min).sum())
                cnt_q1 = int((df_plot[active_p] <= s_q1).sum())
                cnt_med = int((df_plot[active_p] <= s_med).sum())
                cnt_q3 = int((df_plot[active_p] >= s_q3).sum())
                cnt_max = int((df_plot[active_p] == s_max).sum())
                
                st.markdown("### Device Count per Quartile Range")
                mc1, mc2, mc3, mc4, mc5 = st.columns(5)
                mc1.metric("Min Count", f"{cnt_min} pcs", delta=f"Val: {s_min:.2f}", delta_color="off")
                mc2.metric("Q1 or Lower Count", f"{cnt_q1:,} pcs", delta=f"{cnt_q1/total_n*100:.1f}%", delta_color="off")
                mc3.metric("Median Count", f"{cnt_med:,} pcs", delta=f"Med: {s_med:.2f}", delta_color="off")
                mc4.metric("Q3 or Higher Count", f"{cnt_q3:,} pcs", delta=f"{cnt_q3/total_n*100:.1f}%", delta_color="off")
                mc5.metric("Max Count", f"{cnt_max} pcs", delta=f"Val: {s_max:.2f}", delta_color="off")
            else:
                st.warning("No valid numeric data found for the selected parameter.")
        else:
            st.warning("Please select a valid parameter.")

    elif active_cat == "3. Manufacturing Line Monitoring":
        st.title("Manufacturing Line Monitoring")
        st.subheader("Failure Reason Pareto Chart & Device Count Highlights")
        
        target_fail_col = col_fail if (col_fail and col_fail in df.columns) else guess_column(cols, ["fail", "reason", "error", "symptom"])
        
        if target_fail_col and target_fail_col in df.columns:
            fail_df = df[
                df[target_fail_col].notna() & 
                (df[target_fail_col].astype(str).str.strip() != "") & 
                (~df[target_fail_col].astype(str).str.upper().isin(["N/A", "NONE", "PASSED", "PASS", "OK", "0", "NAN", "TRUE", "FALSE"]))
            ]
        else:
            fail_df = pd.DataFrame()
            
        if len(fail_df) > 0:
            pareto = fail_df[target_fail_col].value_counts().reset_index()
            pareto.columns = ["Failure Reason", "Count"]
            total_fails = len(fail_df)
            pareto["Percentage"] = (pareto["Count"] / total_fails) * 100
            
            fig_pareto = px.bar(
                pareto.sort_values(by="Count", ascending=True), x="Count", y="Failure Reason",
                orientation="h", text="Count", color="Count", color_continuous_scale="Reds"
            )
            fig_pareto.update_traces(textposition="outside")
            fig_pareto.update_layout(height=max(400, len(pareto) * 45), coloraxis_showscale=False)
            st.plotly_chart(apply_dark_theme(fig_pareto), use_container_width=True)
            
            st.markdown("### Device Count by Failure Type")
            cols_list = st.columns(min(len(pareto), 4) if len(pareto) > 0 else 1)
            for idx, row in pareto.iterrows():
                col_idx = idx % 4
                with cols_list[col_idx]:
                    st.metric(f"{row['Failure Reason']}", f"{row['Count']:,} pcs", delta=f"{row['Percentage']:.1f}%", delta_color="off")
        else:
            st.info("No failure records found or failure column not mapped.")

    elif active_cat == "4. Control Charts & Histograms":
        st.title("Control Charts & Histograms")
        
        if active_p and active_p in df.columns:
            param_series = pd.to_numeric(df[active_p], errors='coerce').dropna()
            total_p4 = len(param_series)
            
            if total_p4 > 0:
                mean_val = param_series.mean()
                std_val = param_series.std() if total_p4 > 1 else 0.0
                ucl = mean_val + 3 * std_val
                lcl = mean_val - 3 * std_val
                
                low_15 = mean_val - 1.5 * std_val
                high_15 = mean_val + 1.5 * std_val
                cnt_low = int((param_series < low_15).sum())
                cnt_mid = int(((param_series >= low_15) & (param_series <= high_15)).sum())
                cnt_high = int((param_series > high_15).sum())
                in_bound = int((param_series.between(lcl, ucl)).sum())
                out_bound = total_p4 - in_bound
                
                m1, m2, m3, m4, m5 = st.columns(5)
                m1.metric("Mean", f"{mean_val:.3f}")
                m2.metric("Std Dev (sigma)", f"{std_val:.3f}")
                m3.metric("UCL (+3sigma)", f"{ucl:.3f}")
                m4.metric("LCL (-3sigma)", f"{lcl:.3f}")
                m5.metric("Total Samples", f"{total_p4:,} pcs")
                
                st.markdown("---")
                c_left, c_right = st.columns(2)
                
                with c_left:
                    st.subheader(f"1. Control Chart: {active_p}")
                    fig_cc = go.Figure()
                    fig_cc.add_trace(go.Scatter(y=param_series, mode="markers", name="Value", marker=dict(color="#3498DB", size=7)))
                    fig_cc.add_hline(y=mean_val, line_color="#2ECC71", annotation_text=f"Mean ({mean_val:.2f})")
                    fig_cc.add_hline(y=ucl, line_dash="dash", line_color="#E74C3C", annotation_text=f"UCL ({ucl:.2f})")
                    fig_cc.add_hline(y=lcl, line_dash="dash", line_color="#E74C3C", annotation_text=f"LCL ({lcl:.2f})")
                    st.plotly_chart(apply_dark_theme(fig_cc), use_container_width=True)
                    
                    cc1, cc2 = st.columns(2)
                    cc1.metric("Inside +/-3sigma Range", f"{in_bound:,} pcs", delta=f"{in_bound/total_p4*100:.1f}%", delta_color="off")
                    cc2.metric("Outside +/-3sigma (Outlier)", f"{out_bound:,} pcs", delta=f"{out_bound/total_p4*100:.1f}%", delta_color="off")
                    
                with c_right:
                    st.subheader(f"2. Histogram & Sigma Tiers: {active_p}")
                    fig_hist = go.Figure()
                    fig_hist.add_trace(go.Histogram(x=param_series, histnorm="probability density", name="Histogram", marker_color="#8E44AD", opacity=0.65))
                    if std_val > 0:
                        x_n = np.linspace(param_series.min() - std_val, param_series.max() + std_val, 200)
                        fig_hist.add_trace(go.Scatter(x=x_n, y=norm.pdf(x_n, mean_val, std_val), mode="lines", name="Normal Fit", line=dict(color="#E74C3C", width=2)))
                    st.plotly_chart(apply_dark_theme(fig_hist), use_container_width=True)
                    
                    hc1, hc2, hc3 = st.columns(3)
                    hc1.metric("Low Tier (< -1.5sigma)", f"{cnt_low:,} pcs", delta=f"{cnt_low/total_p4*100:.1f}%", delta_color="off")
                    hc2.metric("Core Tier (+/-1.5sigma)", f"{cnt_mid:,} pcs", delta=f"{cnt_mid/total_p4*100:.1f}%", delta_color="off")
                    hc3.metric("High Tier (> +1.5sigma)", f"{cnt_high:,} pcs", delta=f"{cnt_high/total_p4*100:.1f}%", delta_color="off")
        else:
            st.warning("Please select a valid parameter.")

    elif active_cat == "5. Compare Station":
        st.title("Compare Station Analysis")
        if active_p and active_p in df.columns:
            stn_col_used = col_stn if (col_stn and col_stn in df.columns) else cols[0]
            fig_comp = px.box(df, x=stn_col_used, y=active_p, color=stn_col_used, points="all", title=f"Station Distribution — {active_p}")
            st.plotly_chart(apply_dark_theme(fig_comp), use_container_width=True)
            
            st.subheader("Station Summary Statistics Table")
            stn_summary = df.groupby(stn_col_used)[active_p].agg(
                Count="count", Mean="mean", Std="std", Min="min", 
                Q1=lambda x: x.quantile(0.25), Median="median", 
                Q3=lambda x: x.quantile(0.75), Max="max"
            ).reset_index()
            st.dataframe(stn_summary.style.format({
                "Mean": "{:.3f}", "Std": "{:.3f}", "Min": "{:.3f}", 
                "Q1": "{:.3f}", "Median": "{:.3f}", "Q3": "{:.3f}", "Max": "{:.3f}"
            }), use_container_width=True)
        else:
            st.warning("Please select a valid parameter.")

    elif active_cat == "6. Trend / Tendency Monitoring":
        st.title("Trend / Tendency Monitoring")
        if active_p and active_p in df.columns and col_ts in df.columns:
            stn_col_used = col_stn if (col_stn and col_stn in df.columns) else None
            fig_trend = px.line(df, x=col_ts, y=active_p, color=stn_col_used, markers=True, title=f"Trend for {active_p}")
            st.plotly_chart(apply_dark_theme(fig_trend), use_container_width=True)
            valid_p6 = df[active_p].notna().sum()
            st.metric("Total Analyzed Samples for Trend", f"{valid_p6:,} pcs")
        else:
            st.warning("Please select a valid parameter and timestamp column.")

    elif active_cat == "7. PASS vs FAIL Comparison":
        st.title("PASS vs FAIL Unit Comparison")
        if active_p and active_p in df.columns:
            df_comp = df.copy()
            df_comp[active_p] = pd.to_numeric(df_comp[active_p], errors='coerce')
            df_comp = df_comp.dropna(subset=[active_p])

            pass_n = len(df_comp[df_comp["Pass_Fail_Group"] == "PASSED"])
            fail_n = len(df_comp[df_comp["Pass_Fail_Group"] == "FAILED"])

            c1, c2 = st.columns(2)
            with c1:
                fig_box_pf = px.violin(df_comp, x="Pass_Fail_Group", y=active_p, color="Pass_Fail_Group", box=True, points="all", color_discrete_map={"PASSED": "#2ECC71", "FAILED": "#E74C3C"})
                st.plotly_chart(apply_dark_theme(fig_box_pf), use_container_width=True)
            with c2:
                fig_hist_pf = px.histogram(df_comp, x=active_p, color="Pass_Fail_Group", barmode="overlay", histnorm="probability density", color_discrete_map={"PASSED": "#2ECC71", "FAILED": "#E74C3C"}, opacity=0.6)
                st.plotly_chart(apply_dark_theme(fig_hist_pf), use_container_width=True)

            st.metric("PASSED vs FAILED Sample Breakdown", f"Pass: {pass_n:,} pcs | Fail: {fail_n:,} pcs")

            st.subheader("Detailed Statistical Comparison Table")
            pf_summary = df_comp.groupby("Pass_Fail_Group")[active_p].agg(
                Count="count", Mean="mean", Std="std", Min="min", 
                Q1=lambda x: x.quantile(0.25), Median="median", 
                Q3=lambda x: x.quantile(0.75), Max="max"
            ).reset_index()
            st.dataframe(pf_summary.style.format({
                "Mean": "{:.3f}", "Std": "{:.3f}", "Min": "{:.3f}", 
                "Q1": "{:.3f}", "Median": "{:.3f}", "Q3": "{:.3f}", "Max": "{:.3f}"
            }), use_container_width=True)
        else:
            st.warning("Please select a valid parameter.")
