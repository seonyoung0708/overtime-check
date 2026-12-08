import streamlit as st
import pandas as pd
import numpy as np
import os
import re
import datetime
import calendar
import holidays

# 1. 페이지 기본 설정
st.set_page_config(page_title="코스맥스펫 연장근무 조회", page_icon="⏰", layout="wide")

# 2. 스타일 설정
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    html, body, [class*="css"]  { font-family: 'Pretendard', sans-serif !important; font-size: 20px !important; font-weight: 700 !important; color: #111; }
    h1 { font-size: 2.8rem !important; font-weight: 900 !important; margin-bottom: 0px !important; color: #000; letter-spacing: -1px; text-align: left; }
    h3 { font-size: 1.8rem !important; font-weight: 900 !important; color: #004aad !important; margin-bottom: 5px !important; text-align: left; }
    input { font-size: 1.4rem !important; padding: 12px !important; font-weight: 800 !important; text-align: center; }
    .stButton>button { font-size: 1.4rem !important; font-weight: 900 !important; padding: 12px 24px !important; border-radius: 8px !important; letter-spacing: -0.5px; }
    
    .cal-wrapper { background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); height: 100%; display: flex; flex-direction: column; justify-content: center; }
    .cal-header { text-align: center !important; font-size: 1.3rem !important; font-weight: 900 !important; color: #1e293b !important; margin-bottom: 15px !important; }
    .cal-table { width: 100%; border-collapse: collapse; }
    .cal-table th { text-align: center; padding: 8px 0; font-size: 0.95rem; color: #64748b; font-weight: 800; border-bottom: 1px solid #f1f5f9; }
    .cal-table td { text-align: center; padding: 6px 0; }
    .cal-day { width: 34px; height: 34px; line-height: 34px; margin: 0 auto; border-radius: 50%; font-weight: 700; font-size: 1.05rem; color: #334155; }
    .cal-sat { color: #3b82f6 !important; } 
    .cal-sun { color: #ef4444 !important; } 
    .cal-worked { background-color: #004aad; color: white !important; box-shadow: 0 4px 10px rgba(0,74,173,0.4); font-weight: 900; transform: scale(1.15); }
    
    .summary-box-container { display: flex; gap: 15px; margin-bottom: 20px; align-items: center; min-height: 160px; padding: 10px 0; }
    .summary-box-1 { flex: 1; background: #fafafa; border: 1px solid #ddd; border-radius: 10px; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 140px; }
    .summary-box-2 { flex: 2; background: #004aad; color: white; border-radius: 10px; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 140px; }
    
    .center-table { width: 100%; border-collapse: collapse; font-size: 17px; margin-top: 10px; background-color: white; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    .center-table th { background-color: #f8fafc; color: #1e293b; font-weight: 900 !important; text-align: center !important; padding: 10px 8px !important; border-bottom: 2px solid #cbd5e1; white-space: nowrap; vertical-align: middle !important; line-height: normal !important; }
    .center-table td { text-align: center !important; padding: 10px 8px !important; border-bottom: 1px solid #e2e8f0; color: #334155; vertical-align: middle !important; }
    .center-table tr:last-child td { background-color: #f1f5f9 !important; font-weight: 900 !important; color: #004aad !important; border-top: 2px solid #94a3b8; }
    .center-table tr:hover { background-color: #f8fafc; }
    .stRadio label { font-size: 1.2rem !important; font-weight: 800 !important; }
    
    .admin-title { font-size: 1.8rem; font-weight: 900; color: #b91c1c; margin-top: 20px; margin-bottom: 10px; border-bottom: 2px solid #fecaca; padding-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

# 3. 로고 및 타이틀
logo_html = "<span style='font-size: 2.0rem; vertical-align: middle; margin-right: 8px;'>🐾</span>" 
st.markdown(f"<h3>{logo_html}코스맥스펫(주)</h3>", unsafe_allow_html=True)
st.markdown("<h1>⏰ 개인별 연장근무 상세 조회</h1>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# 4. 수당 지급 기준 표
st.markdown("""
<div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 25px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <h3 style="color: #004aad; font-size: 1.4rem !important; margin-bottom: 15px !important; text-align: left; font-weight: 900;">1. 수당 지급 기준</h3>
    <table style="width: 100%; border-collapse: collapse; background-color: white; border-radius: 8px; overflow: hidden; border: 1px solid #cbd5e1;">
        <thead>
            <tr style="background-color: #f1f5f9;">
                <th style="padding: 15px; border: 1px solid #cbd5e1; width: 15%; text-align: center; color: #475569; font-weight: 800;">구분</th>
                <th style="padding: 15px; border: 1px solid #cbd5e1; width: 45%; text-align: left; color: #475569; font-weight: 800;">발생 기준</th>
                <th style="padding: 15px; border: 1px solid #cbd5e1; width: 40%; text-align: left; color: #475569; font-weight: 800;">수당 지급률</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td style="padding: 15px; border: 1px solid #cbd5e1; text-align: center; font-weight: 800; color: #1e293b; background-color: #fff;">조기출근</td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #334155; font-weight: 600;">
                    • 평일 정규 근무시간(08:30) <b>이전에 조기 출근</b>하여 근무
                </td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #1e293b; font-weight: 700;">통상시급의 <span style="color: #ef4444;">150% (1.5배)</span></td>
            </tr>
            <tr>
                <td style="padding: 15px; border: 1px solid #cbd5e1; text-align: center; font-weight: 800; color: #1e293b; background-color: #fff;">연장근로</td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #334155; font-weight: 600;">
                    • 평일 정규 근무시간(17:30) 이후 근무<br>
                    • <b>점심 휴게시간(12:30~13:30) 중 근무</b>
                </td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #1e293b; font-weight: 700;">통상시급의 <span style="color: #ef4444;">150% (1.5배)</span></td>
            </tr>
            <tr>
                <td style="padding: 15px; border: 1px solid #cbd5e1; text-align: center; font-weight: 800; color: #1e293b; background-color: #fff;">야간연장근로</td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #334155; font-weight: 600;">
                    • 평일 연장근로 중 <b>야간(22:00~06:00)</b>에 해당하는 근무
                </td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #1e293b; font-weight: 700;">
                    <span style="font-size: 0.9rem; color: #64748b;">※ 연장근로 1.5배 + 야간근로 0.5배</span><br>
                    통상시급의 <span style="color: #ef4444; font-size: 1.1em;">200% (2.0배)</span>
                </td>
            </tr>
            <tr>
                <td style="padding: 15px; border: 1px solid #cbd5e1; text-align: center; font-weight: 800; color: #1e293b; background-color: #fff;">휴일근로</td>
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #334155; font-weight: 600;">
                    • 주말, 법정 공휴일, 근로자의 날, <b>창립기념일(5/11)</b> 근무
                </td>
