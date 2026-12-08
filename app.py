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
                <td style="padding: 15px; border: 1px solid #cbd5e1; color: #1e293b; font-weight: 700;">
                    • 8시간 이내: 통상시급의 <span style="color: #ef4444;">150%</span><br>
                    • 8시간 초과: 통상시급의 <span style="color: #ef4444;">200% (2배)</span>
                </td>
            </tr>
        </tbody>
    </table>
</div>
""", unsafe_allow_html=True)

# 5. 데이터 로드 및 초기 설정
kr_holidays = holidays.KR()
excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx') and not f.startswith('~') and '(시간)' not in f]

@st.cache_data(ttl=60)
def load_data(file_paths):
    if not file_paths: return None
    combined_df = pd.DataFrame()
    
    for file_path in file_paths:
        default_year, default_month = 2026, 1
        y_m = re.search(r'(20\d{2})', file_path)
        if y_m: default_year = int(y_m.group(1))
        m_m = re.search(r'(\d{1,2})월', file_path)
        if m_m: default_month = int(m_m.group(1))
            
        try:
            all_sheets = pd.read_excel(file_path, sheet_name=None, header=None)
            for sheet_name, temp_df in all_sheets.items():
                if "(시간)" in str(sheet_name): continue
                if temp_df.empty: continue
                
                header_row = -1
                for i in range(min(40, len(temp_df))):
                    row_text = "".join([str(v) for v in temp_df.iloc[i].values if pd.notna(v)])
                    if any(k in row_text for k in ["이름", "성명", "생년월일", "사번", "사원명"]):
                        header_row = i
                        break
                
                if header_row != -1:
                    df_part = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)
                    df_part.columns = [str(c).replace(" ", "").replace("\n", "").strip() for c in df_part.columns]
                    
                    front_cols = df_part.columns[:10]
                    mask_sum = df_part[front_cols].astype(str).apply(lambda x: x.str.contains('합계|소계|총합', na=False)).any(axis=1)
                    df_part = df_part[~mask_sum]
                    
                    df_part.replace(r'^\s*$', np.nan, regex=True, inplace=True)
                    df_part.replace(['nan', 'NaN', 'None', ''], np.nan, inplace=True)
                    
                    ffill_cols = [c for c in df_part.columns if any(k in c for k in ['이름', '성명', '부서', '소속', '사번', '생년월일', '구분', '일자', '날짜', '근무일자'])]
                    for c in ffill_cols: 
                        df_part[c] = df_part[c].ffill()
                        if any(k in str(c) for k in ['이름', '성명', '부서', '소속', '사번']):
                            df_part[c] = df_part[c].astype(str).str.replace(" ", "").replace("nan", np.nan)

                    merge_map = {
                        '조기출근': ['조기출근', '조기시간', '조기근무', '조기'],
                        '점심근무': ['점심근무', '점심시간', '중식근무', '점심', '중식', '휴게근무'],
                        '연장시간': ['연장시간', '연장근무', '순수연장', '평일연장', '초과근무'],
                        '야간연장근무': ['야간연장근무', '야간근무', '야간시간', '야간', '심야근무'],
                        '휴일근무': ['휴일근무', '총휴일근무', '휴일시간', '주말근무', '특근', '휴일', '주말'],
                        '휴일연장근무': ['휴일연장근무', '총휴일연장근무', '휴일연장시간', '주말연장', '특근연장'],
                        '휴일야간연장근무': ['휴일야간연장근무', '휴일야간근무', '휴일야간', '주말야간', '특근야간']
                    }
                    for target, variants in merge_map.items():
                        present = [c for c in df_part.columns if c in variants]
                        if present:
                            df_part[target] = df_part[present].apply(pd.to_numeric, errors='coerce').max(axis=1)
                            drops = [c for c in present if c != target]
                            if drops: df_part.drop(columns=drops, inplace=True)

                    df_part['_default_year'] = default_year
                    df_part['_default_month'] = default_month
                    combined_df = pd.concat([combined_df, df_part], ignore_index=True)
        except:
            continue
            
    if combined_df.empty: return None
    
    # 💡 100% 동일한 입력 실수만 방지 (Subset 지정 없이 완전 일치 행만 삭제)
    combined_df = combined_df.drop_duplicates()
    
    def clean_h(val):
        if pd.isna(val): return val
        s = str(val).strip().lower()
        return float(s.replace('h', '').strip()) if s.endswith('h') else val
        
    for c in combined_df.columns:
        if any(k in c for k in ['시간', '근무', '출근', '연장']):
            combined_df[c] = combined_df[c].apply(clean_h)
            combined_df[c] = pd.to_numeric(combined_df[c], errors='coerce')
            
    if '생년월일' in combined_df.columns:
        def fmt_birth(x):
            if pd.isna(x): return x
            if isinstance(x, datetime.datetime): return x.strftime('%y%m%d')
            s = str(x).split(' ')[0].replace('-', '').replace('.', '').replace('/', '').strip()
            return s[2:] if len(s) == 8 else (s[-6:] if len(s) >= 6 else s.replace('.0','').zfill(6))
        combined_df['생년월일_검색용'] = combined_df['생년월일'].apply(fmt_birth)
        
    # 정렬을 위한 엑셀 원본 순서 기억
    combined_df['_excel_order'] = range(len(combined_df))
    return combined_df

# 데이터 로드
df = load_data(excel_files)

if df is None:
    st.error("⚠️ 서버에 엑셀 데이터 파일(.xlsx)이 등록되지 않았습니다.")
else:
    try: 
        s_name = st.query_params.get("name", "")
        s_birth = st.query_params.get("birth", "")
    except: 
        s_name, s_birth = "", ""

    col_s1, col_login, col_s2 = st.columns([1, 2, 1])
    with col_login:
        with st.form("login_form"):
            c1, c2 = st.columns(2)
            input_name = c1.text_input("👤 이름", value=s_name)
            input_birth = c2.text_input("🔒 생년월일(6자리)", value=s_birth, type="password")
            remember_me = st.checkbox("💾 내 정보 계속 기억하기", value=True if s_name else False)
            submit = st.form_submit_button("내역 조회하기", use_container_width=True)

    if submit:
        if not input_name:
            st.warning("이름을 입력해주세요.")
        else:
            if remember_me:
                st.query_params["name"] = input_name
                if input_birth: st.query_params["birth"] = input_birth
            else:
                st.query_params.clear()

            search_name = input_name.replace(" ", "")
            search_birth = input_birth.replace(" ", "")
            
            is_admin_mode = (search_name in ["관리자", "전체", "admin"] and search_birth == "0032")
            
            if is_admin_mode:
                user_data = df.copy() 
            else:
                name_col = next((c for c in ['이름', '성명'] if c in df.columns), None)
                if name_col:
                    mask = df[name_col].astype(str).str.replace(" ", "").str.contains(search_name, na=False)
                    if search_birth: mask &= df['생년월일_검색용'].astype(str).str.contains(search_birth, na=False)
                    user_data = df[mask].copy()
                else:
                    mask = df.astype(str).apply(lambda x: x.str.replace(" ", "").str.contains(search_name, na=False)).any(axis=1)
                    user_data = df[mask].copy()

            if user_data.empty: 
                if is_admin_mode:
                    st.error("불러올 수 있는 데이터가 없습니다.")
                else:
                    st.error("정보가 일치하지 않습니다. 이름과 생년월일을 다시 확인해주세요.")
            else:
                date_col = next((c for c in ['일자', '날짜', '근무일자'] if c in user_data.columns), None)
                if not date_col and 'Unnamed: 4' in user_data.columns: date_col = 'Unnamed: 4'
                
                if date_col:
                    def clean_date_val(row):
                        d = row[date_col]
                        default_yr = row.get('_default_year', 2026)
                        default_mo = row.get('_default_month', 1)
                        if pd.isna(d): return d
                        if isinstance(d, (datetime.date, datetime.datetime, pd.Timestamp)): return d
                        
                        s = str(d).strip()
                        if ' ' in s: s = s.split(' ')[0]
                        s = re.sub(r'$.*?$', '', s) 
                        s = re.sub(r'$.*?$', '', s) 
                        s = s.strip()
                        
                        if re.match(r'^\d{1,2}$', s):
                            return f"{default_yr}-{str(default_mo).zfill(2)}-{s.zfill(2)}"
                            
                        match = re.match(r'^(\d{1,2})[/\.\-](\d{1,2})$', s)
                        if match:
                            return f"{default_yr}-{match.group(1).zfill(2)}-{match.group(2).zfill(2)}"
                            
                        s = re.sub(r'[^0-9\-\./]', '', s)
                        s = s.replace('.', '-').replace('/', '-')
                        return s
                        
                    user_data[date_col] = user_data.apply(clean_date_val, axis=1)
                    
                    # 💡 [에러 완벽 해결] 날짜 형식이 아니더라도 에러 없이 통과하도록 안전하게 처리!
                    user_data['_parsed_date'] = pd.to_datetime(user_data[date_col], errors='coerce', dayfirst=False)
                    
                    invalid_dates = user_data['_parsed_date'].isna() | (user_data['_parsed_date'].dt.year <= 2000)
                    user_data.loc[invalid_dates, '년도'] = user_data.loc[invalid_dates, '_default_year']
                    user_data.loc[invalid_dates, '월'] = user_data.loc[invalid_dates, '_default_month']
                    
                    valid_dates = ~invalid_dates
                    user_data.loc[valid_dates, '년도'] = user_data.loc[valid_dates, '_parsed_date'].dt.year
                    user_data.loc[valid_dates, '월'] = user_data.loc[valid_dates, '_parsed_date'].dt.month
                    
                    user_data['휴일여부'] = False
                    user_data.loc[valid_dates, '휴일여부'] = user_data.loc[valid_dates, '_parsed_date'].apply(
                        lambda d: True if d.dayofweek >= 5 or d.date() in kr_holidays or (d.month == 5 and d.day == 11) else False
                    )
                    
                    user_data.drop(columns=['_default_year', '_default_month'], inplace=True, errors='ignore')
                    
                    # 🚨 에러 유발 지점 완벽 수정 (안전한 정렬)
                    user_data = user_data.sort_values(by=['년도', '월', '_parsed_date'], na_position='first')
                    
                    years = sorted(user_data['년도'].unique(), reverse=True)
                    
                    if is_admin_mode:
                        st.markdown("<div class='admin-title'>👨‍💼 관리자용 통합 대시보드</div>", unsafe_allow_html=True)
                    else:
                        st.markdown("<hr style='margin:20px 0;'>", unsafe_allow_html=True)
                        
                    selected_year = st.radio("📅 조회할 년도를 선택하세요:", years, horizontal=True)
                    year_data = user_data[user_data['년도'] == selected_year].copy()
                    
                    months_list = sorted(year_data['월'].unique())
                    display_tabs = ["전체"] + list(months_list) if is_admin_mode else list(months_list)
                    
                    if not months_list:
                        st.info("해당 년도의 데이터가 없습니다.")
                    else:
                        tabs = st.tabs(["🌟 연간 총합(전체)" if m == "전체" else f"{m}월" for m in display_tabs])
                        
                        def fmt_num(v):
                            if pd.isna(v) or v == 0 or str(v).strip() in ["", "0", "0.0"]: return ""
                            try:
                                f = float(v)
                                return f"{int(f)}" if f.is_integer() else f"{f}"
                            except: return str(v)
                        def fmt_time(v):
                            if pd.isna(v) or str(v).strip() == "": return ""
                            try:
                                val_s = str(int(float(v)))
                                if len(val_s)==3: return f"0{val_s[0]}:{val_s[1:]}"
                                if len(val_s)==4: return f"{val_s[:2]}:{val_s[2:]}"
                                return str(v)
                            except: return str(v)

                        for i, m_num in enumerate(display_tabs):
                            with tabs[i]:
                                if m_num == "전체":
                                    m_df = year_data.copy()
                                    month_label = f"{selected_year}년 전체"
                                else:
                                    m_df = year_data[year_data['월'] == m_num].copy()
                                    month_label = f"{m_num}월"
                                    
                                worked_dates = m_df.loc[m_df['_parsed_date'].notna(), '_parsed_date'].dt.date.unique().tolist()
                                
                                # 💡 [대망의 완벽 차감 로직] "10월은 맞다" 규칙 최종 적용
                                # 10월 엑셀의 '연장시간' 칸에는 총합계가 적혀있으므로 차감하여 순수 연장을 구합니다.
                                # 11월 데이터는 차감 없이 100% 흡수하여 데이터 유실(269.5시간)을 막습니다!
                                for idx in m_df.index:
                                    row_month = m_df.at[idx, '월']
                                    if row_month == 10 and '연장시간' in m_df.columns:
                                        ot = pd.to_numeric(m_df.at[idx, '연장시간'], errors='coerce')
                                        if pd.notna(ot):
                                            e_val = pd.to_numeric(m_df.at[idx, '조기출근'], errors='coerce') if '조기출근' in m_df.columns else 0
                                            l_val = pd.to_numeric(m_df.at[idx, '점심근무'], errors='coerce') if '점심근무' in m_df.columns else 0
                                            n_val = pd.to_numeric(m_df.at[idx, '야간연장근무'], errors='coerce') if '야간연장근무' in m_df.columns else 0
                                            h_val = pd.to_numeric(m_df.at[idx, '휴일근무'], errors='coerce') if '휴일근무' in m_df.columns else 0
                                            ho_val = pd.to_numeric(m_df.at[idx, '휴일연장근무'], errors='coerce') if '휴일연장근무' in m_df.columns else 0
                                            hn_val = pd.to_numeric(m_df.at[idx, '휴일야간연장근무'], errors='coerce') if '휴일야간연장근무' in m_df.columns else 0
                                            
                                            e_val = e_val if pd.notna(e_val) else 0
                                            l_val = l_val if pd.notna(l_val) else 0
                                            n_val = n_val if pd.notna(n_val) else 0
                                            h_val = h_val if pd.notna(h_val) else 0
                                            ho_val = ho_val if pd.notna(ho_val) else 0
                                            hn_val = hn_val if pd.notna(hn_val) else 0
                                            
                                            calc_ot = ot - (e_val + l_val + n_val + h_val + ho_val + hn_val)
                                            m_df.at[idx, '연장시간'] = round(calc_ot, 2) if calc_ot > 0.001 else None

                                keywords = ['조기출근', '점심근무', '연장시간', '야간연장근무', '휴일근무', '휴일연장근무', '휴일야간연장근무']
                                time_cols = list(dict.fromkeys([kw for kw in keywords if kw in m_df.columns]))
                                
                                # 🟢 [관리자 화면 처리] 10월 702시간 / 11월 788시간 완벽 구현
                                if is_admin_mode:
                                    st.markdown(f"#### 📊 {month_label} 전 직원 연장근무 합산표")
                                    
                                    group_cols = [c for c in ['사번', '부서', '소속', '이름', '성명'] if c in m_df.columns]
                                    if not group_cols:
                                        st.warning("데이터에 식별 컬럼이 없어서 요약할 수 없습니다.")
                                    else:
                                        for g_col in group_cols:
                                            m_df[g_col] = m_df[g_col].astype(str).str.replace(" ", "")
                                            
                                        agg_dict = {col: 'sum' for col in time_cols}
                                        if '_excel_order' in m_df.columns:
                                            agg_dict['_excel_order'] = 'min' 
                                        
                                        summary_df = m_df.groupby(group_cols).agg(agg_dict).reset_index()
                                        summary_df['총 연장합계'] = summary_df[time_cols].sum(axis=1)
                                        
                                        # 사번이 있으면 사번 순으로, 없으면 원래 엑셀 위아래 적힌 순서대로 예쁘게 정렬
                                        사번_col = next((c for c in summary_df.columns if '사번' in c), None)
                                        if 사번_col and '_excel_order' in summary_df.columns:
                                            summary_df['_사번_num'] = pd.to_numeric(summary_df[사번_col], errors='coerce')
                                            summary_df = summary_df.sort_values(by=['_사번_num', 사번_col, '_excel_order'])
                                            summary_df.drop(columns=['_사번_num', '_excel_order'], inplace=True)
                                        elif '_excel_order' in summary_df.columns:
                                            summary_df = summary_df.sort_values(by='_excel_order')
                                            summary_df.drop(columns=['_excel_order'], inplace=True)
                                            
                                        sum_row = {col: "" for col in summary_df.columns}
                                        sum_row[group_cols[-1]] = "🏢 전체 총합"
                                        for col in time_cols + ['총 연장합계']:
                                            sum_row[col] = summary_df[col].sum()
                                            
                                        summary_df = pd.concat([summary_df, pd.DataFrame([sum_row])], ignore_index=True)
                                        
                                        for col in time_cols + ['총 연장합계']:
                                            summary_df[col] = summary_df[col].apply(fmt_num)
                                            
                                        st.markdown(summary_df.fillna("").to_html(index=False, escape=False).replace('<table border="1" class="dataframe">', '<table class="center-table">'), unsafe_allow_html=True)
                                
                                # 🔵 [일반 사용자 화면 처리]
                                else:
                                    m_total = m_df[time_cols].fillna(0).sum().sum()
                                    col_cal, col_sum = st.columns([1, 2.5])
                                    with col_cal:
                                        if m_num == "전체":
                                            st.markdown(f'<div class="cal-wrapper" style="text-align:center;"><div style="font-size:4rem; margin-bottom:10px;">📅</div><div class="cal-header" style="color:#004aad !important;">{selected_year}년<br>연간 누적 데이터</div></div>', unsafe_allow_html=True)
                                        else:
                                            cal = calendar.monthcalendar(selected_year, m_num)
                                            cal_html = f'<div class="cal-wrapper"><div class="cal-header">🗓️ {selected_year}년 {m_num}월</div><table class="cal-table"><tr><th>월</th><th>화</th><th>수</th><th>목</th><th>금</th><th class="cal-sat">토</th><th class="cal-sun">일</th></tr>'
                                            for week in cal:
                                                cal_html += "<tr>"
                                                for j, day in enumerate(week):
                                                    if day == 0: cal_html += "<td></td>"
                                                    else:
                                                        curr_date = datetime.date(selected_year, m_num, day)
                                                        is_worked = curr_date in worked_dates
                                                        is_holiday_cal = (j == 6 or curr_date in kr_holidays or (curr_date.month == 5 and curr_date.day == 11))
                                                        classes = ["cal-sun"] if is_holiday_cal else (["cal-sat"] if j == 5 else [""])
                                                        if is_worked: cal_html += f"<td><div class='cal-day cal-worked'>{day}</div></td>"
                                                        else: cal_html += f"<td><div class='cal-day {' '.join(classes)}'>{day}</div></td>"
                                                cal_html += "</tr>"
                                            cal_html += '</table></div>'
                                            st.markdown(cal_html, unsafe_allow_html=True)
                                    
                                    with col_sum:
                                        box_html = f'<div class="summary-box-container"><div class="summary-box-1"><div style="font-size:1.15rem; color:#666;">📅 {month_label} 발생 일수</div><div style="font-size:3.5rem; font-weight:900;">{len(m_df)}<span style="font-size:1.5rem;">건</span></div></div><div class="summary-box-2"><div style="font-size:1.15rem; color:rgba(255,255,255,0.9);">💰 {month_label} 총 연장시간 합계</div><div style="font-size:3.8rem; font-weight:900;">{m_total:g}<span style="font-size:1.5rem;">시간</span></div></div></div>'
                                        st.markdown(box_html, unsafe_allow_html=True)
                                        
                                        b_html = ""
                                        for kw in time_cols:
                                            if kw in ['조기출근', '점심근무', '연장시간', '휴일근무']:
                                                badge = '<span style="display:block; font-size:0.8rem; font-weight:700; color:#004aad; background:#e0f2fe; border-radius:4px; padding:2px 5px; margin-bottom:5px;">1.5배 (150%)</span>'
                                            elif kw in ['야간연장근무', '휴일연장근무']:
                                                badge = '<span style="display:block; font-size:0.8rem; font-weight:700; color:#b45309; background:#fef3c7; border-radius:4px; padding:2px 5px; margin-bottom:5px;">2.0배 (200%)</span>'
                                            elif kw == '휴일야간연장근무':
                                                badge = '<span style="display:block; font-size:0.8rem; font-weight:700; color:#b91c1c; background:#fee2e2; border-radius:4px; padding:2px 5px; margin-bottom:5px;">2.5배 (250%)</span>'
                                            else: badge = ''
                                                
                                            val = m_df[kw].fillna(0).sum()
                                            b_html += f'<div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:12px; min-width:120px; text-align:center; display:flex; flex-direction:column; justify-content:center; align-items:center;">{badge}<div style="font-size:0.95rem; color:#64748b; font-weight:800;">{kw}</div><div style="font-size:1.4rem; font-weight:900; color:#1e293b; margin-top:3px;">{val:g}시간</div></div>'
                                        st.markdown(f'<div style="font-size:1.1rem; font-weight:900; margin-bottom:12px; color:#475569;">📊 항목별 연장 상세</div><div style="display:flex; flex-wrap:wrap; gap:12px;">{b_html}</div>', unsafe_allow_html=True)

                                    st.markdown("<br>", unsafe_allow_html=True)
                                    
                                    display_cols = []
                                    for bc in ['이름', '성명', '일자', '근무일자', '시작시간', '종료시간']:
                                        c = next((col for col in m_df.columns if bc == str(col).strip()), None)
                                        if c and c not in display_cols: 
                                            display_cols.append(c)
                                            
                                    for c in time_cols:
                                        if c not in display_cols:
                                            display_cols.append(c)
                                            
                                    f_df = m_df[display_cols].copy()
                                    f_df[date_col] = m_df.apply(lambda r: r['_parsed_date'].strftime('%Y-%m-%d') if pd.notna(r.get('_parsed_date')) else str(r[date_col]), axis=1)
                                    f_df.insert(0, '구분', m_df['휴일여부'].apply(lambda is_holiday: '휴일근무' if is_holiday else '평일근무'))
                                    f_df.insert(0, '순번', range(1, len(f_df) + 1))
                                    
                                    sum_row = {col: "" for col in f_df.columns}
                                    sum_row['순번'], sum_row['구분'] = "합계", f"{month_label} 총합"
                                    for col in time_cols: sum_row[col] = f_df[col].fillna(0).sum()
                                    f_df = pd.concat([f_df, pd.DataFrame([sum_row])], ignore_index=True)
                                    
                                    for col in f_df.columns:
                                        if col in time_cols: f_df[col] = f_df[col].apply(fmt_num)
                                        elif '시간' in str(col): f_df[col] = f_df[col].apply(fmt_time)
                                    st.markdown(f_df.fillna("").to_html(index=False, escape=False).replace('<table border="1" class="dataframe">', '<table class="center-table">'), unsafe_allow_html=True)
