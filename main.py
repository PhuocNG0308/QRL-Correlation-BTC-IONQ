import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import date, timedelta
import json

st.set_page_config(layout="wide")

@st.cache_data
def load_translations(file_path="languages.json"):
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

@st.cache_data
def fetch_data(tickers, period='365d'):
    try:
        data = yf.download(tickers, period=period, progress=False)['Close']
        if data.empty:
            return None
        return data.rename(columns={'QRL-USD': 'QRL', 'BTC-USD': 'BTC'})
    except Exception:
        return None

translations = load_translations()
TICKERS = ['IONQ', 'QRL-USD', 'BTC-USD']
all_data = fetch_data(TICKERS)

if all_data is None or all_data.empty:
    st.error(translations["vi"]["error_loading"])
else:
    st.sidebar.header("Settings / Cài đặt")
    
    lang_choice = st.sidebar.selectbox(
        label="Language / Ngôn ngữ",
        options=["Tiếng Việt", "English"]
    )
    
    lang_key = "vi" if lang_choice == "Tiếng Việt" else "en"
    lang = translations[lang_key]

    st.sidebar.header(lang["sidebar_header"])
    
    min_date = all_data.index.min().date()
    max_date = all_data.index.max().date()
    
    selected_dates = st.sidebar.date_input(
        label=lang["date_range_label"],
        value=(max_date - timedelta(days=89), max_date),
        min_value=min_date,
        max_value=max_date,
    )

    chart_type = st.sidebar.radio(
        label=lang["chart_type_label"],
        options=lang["chart_type_options"]
    )
    
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
        data_period = all_data.loc[str(start_date):str(end_date)].copy().dropna()
        
        st.title(lang["title"])

        if data_period.empty or len(data_period) < 2:
            st.warning(lang["warning_no_data"])
        else:
            daily_returns = data_period.pct_change().dropna()
            corr_ionq_qrl = daily_returns['IONQ'].corr(daily_returns['QRL'])
            corr_btc_qrl = daily_returns['BTC'].corr(daily_returns['QRL'])

            st.subheader(lang["correlation_header"])
            col1, col2 = st.columns(2)
            col1.metric(label=lang["metric_ionq_qrl"], value=f"{corr_ionq_qrl:.4f}")
            col2.metric(label=lang["metric_btc_qrl"], value=f"{corr_btc_qrl:.4f}")
            st.info(lang["correlation_explanation"])
            
            st.subheader(lang["chart_header"])
            fig_col1, fig_col2 = st.columns(2)

            if chart_type == lang["chart_type_options"][0]:
                normalized_data = (data_period / data_period.iloc[0] - 1) * 100
                
                with fig_col1:
                    fig1 = go.Figure()
                    fig1.add_trace(go.Scatter(x=normalized_data.index, y=normalized_data['IONQ'], name='IONQ', line=dict(color='blue')))
                    fig1.add_trace(go.Scatter(x=normalized_data.index, y=normalized_data['QRL'], name='QRL', line=dict(color='orange')))
                    fig1.update_layout(title=lang["chart_title_ionq_qrl"], yaxis_title=lang["yaxis_pct"])
                    st.plotly_chart(fig1, use_container_width=True)

                with fig_col2:
                    fig2 = go.Figure()
                    fig2.add_trace(go.Scatter(x=normalized_data.index, y=normalized_data['BTC'], name='BTC', line=dict(color='green')))
                    fig2.add_trace(go.Scatter(x=normalized_data.index, y=normalized_data['QRL'], name='QRL', line=dict(color='orange')))
                    fig2.update_layout(title=lang["chart_title_btc_qrl"], yaxis_title=lang["yaxis_pct"])
                    st.plotly_chart(fig2, use_container_width=True)

            elif chart_type == lang["chart_type_options"][1]:
                with fig_col1:
                    fig1 = go.Figure()
                    fig1.add_trace(go.Scatter(x=daily_returns.index, y=daily_returns['IONQ'] * 100, name='IONQ', line=dict(color='blue')))
                    fig1.add_trace(go.Scatter(x=daily_returns.index, y=daily_returns['QRL'] * 100, name='QRL', line=dict(color='orange')))
                    fig1.update_layout(title=lang["chart_title_ionq_qrl"], yaxis_title=lang["yaxis_daily_pct"])
                    st.plotly_chart(fig1, use_container_width=True)

                with fig_col2:
                    fig2 = go.Figure()
                    fig2.add_trace(go.Scatter(x=daily_returns.index, y=daily_returns['BTC'] * 100, name='BTC', line=dict(color='green')))
                    fig2.add_trace(go.Scatter(x=daily_returns.index, y=daily_returns['QRL'] * 100, name='QRL', line=dict(color='orange')))
                    fig2.update_layout(title=lang["chart_title_btc_qrl"], yaxis_title=lang["yaxis_daily_pct"])
                    st.plotly_chart(fig2, use_container_width=True)

            else:
                with fig_col1:
                    fig1 = make_subplots(specs=[[{"secondary_y": True}]])
                    fig1.add_trace(go.Scatter(x=data_period.index, y=data_period['IONQ'], name='IONQ', line=dict(color='blue')), secondary_y=False)
                    fig1.add_trace(go.Scatter(x=data_period.index, y=data_period['QRL'], name='QRL', line=dict(color='orange')), secondary_y=True)
                    fig1.update_layout(title_text=lang["chart_title_ionq_qrl"])
                    fig1.update_yaxes(title_text=lang["yaxis_ionq_usd"], secondary_y=False)
                    fig1.update_yaxes(title_text=lang["yaxis_qrl_usd"], secondary_y=True)
                    st.plotly_chart(fig1, use_container_width=True)

                with fig_col2:
                    fig2 = make_subplots(specs=[[{"secondary_y": True}]])
                    fig2.add_trace(go.Scatter(x=data_period.index, y=data_period['BTC'], name='BTC', line=dict(color='green')), secondary_y=False)
                    fig2.add_trace(go.Scatter(x=data_period.index, y=data_period['QRL'], name='QRL', line=dict(color='orange')), secondary_y=True)
                    fig2.update_layout(title_text=lang["chart_title_btc_qrl"])
                    fig2.update_yaxes(title_text=lang["yaxis_btc_usd"], secondary_y=False)
                    fig2.update_yaxes(title_text=lang["yaxis_qrl_usd"], secondary_y=True)
                    st.plotly_chart(fig2, use_container_width=True)
            
            if st.checkbox(lang["show_data_checkbox"]):
                st.dataframe(data_period)
    else:
        st.warning("Please select a valid date range in the sidebar.")