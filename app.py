
        # 시간 항목 열 이름 정규화
        for target in TIME_COLUMNS + TOTAL_CANDIDATES:
            source = find_col(data.columns, [target])
            if source and source != target:
                data[target] = data[source]

        # 숫자형 시간 열 변환
        for col in TIME_COLUMNS + TOTAL_CANDIDATES:
            if col in data.columns:
                data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

        # 총 연장시간 열이 원본에 있으면 그 값을 그대로 사용합니다.
        # 없을 때만 구성 항목 합계로 계산합니다.
        total_col = find_col(data.columns, TOTAL_CANDIDATES)
        if total_col:
            data["_총연장시간"] = pd.to_numeric(data[total_col], errors="coerce").fillna(0)
        else:
            present = [c for c in TIME_COLUMNS if c in data.columns]
            data["_총연장시간"] = data[present].sum(axis=1) if present else 0

        # 이름과 생년월일 열을 표준 열로 복사
        data["_성명"] = data[name_col].astype(str).str.strip()
        dept_col = find_col(data.columns, ["구분", "부서"])
        data["_구분"] = data[dept_col].astype(str).str.strip() if dept_col else ""

        # 데이터 행에 실제 이름이 없는 행은 제외
        data = data[data["_성명"].ne("") & data["_성명"].ne("nan")].copy()
        data["_월"] = month
        data["_시트명"] = str(sheet_name)

        month_frames[month] = data

    if not month_frames:
        return {}

    return month_frames


def fmt_hours(value):
    try:
        value = float(value)
        return f"{value:g}시간"
    except Exception:
        return "0시간"


def make_person_summary(person_df):
    rows = []
    for col in TIME_COLUMNS:
        if col in person_df.columns:
            rows.append({"근무 구분": col, "시간": pd.to_numeric(person_df[col], errors="coerce").fillna(0).sum()})
    rows.append({"근무 구분": "총 연장시간", "시간": person_df["_총연장시간"].sum()})
    return pd.DataFrame(rows)


def style_page():
    st.markdown(
        """
        <style>
        .main-title {font-size: 27px; font-weight: 800; color: #17365D; margin-bottom: 4px;}
        .sub-title {color: #667085; font-size: 14px; margin-bottom: 18px;}
        div[data-testid="stMetric"] {
            background: #F6F8FB; border: 1px solid #E5EAF1;
            padding: 14px; border-radius: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


style_page()
st.markdown(f'<div class="main-title">{APP_TITLE}</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">엑셀에 등록된 월별 근무기록을 기준으로 개인별 연장근무 내역을 조회합니다.</div>',
    unsafe_allow_html=True,
)

# 파일 선택: 기본은 현재 실행 폴더의 xlsx, 필요하면 화면에서 업로드
default_files = sorted(
    [
        p for p in Path(".").glob("*.xlsx")
        if not p.name.startswith("~$")
    ],
    key=lambda p: p.name,
)

with st.sidebar:
    st.header("자료 설정")
    uploaded_file = st.file_uploader("연장근무 엑셀 파일 선택", type=["xlsx"])
    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_name = uploaded_file.name
    elif default_files:
        chosen = st.selectbox("현재 폴더의 엑셀 파일", default_files, format_func=lambda p: p.name)
        file_bytes = chosen.read_bytes()
        file_name = chosen.name
    else:
        file_bytes = None
        file_name = ""

    st.divider()
    st.header("관리자")
    admin_mode = st.checkbox("관리자 모드")
    admin_ok = False
    if admin_mode:
        pw = st.text_input("관리자 비밀번호", type="password")
        admin_ok = pw == ADMIN_PASSWORD
        if pw and not admin_ok:
            st.error("비밀번호가 맞지 않습니다.")
        elif admin_ok:
            st.success("관리자 모드가 활성화되었습니다.")

if not file_bytes:
    st.info("왼쪽에서 2026년 연장근무 엑셀 파일을 선택해 주세요.")
    st.stop()

try:
    month_data = load_workbook_data(file_bytes, file_name)
except Exception as exc:
    st.error(f"엑셀 파일을 읽는 중 오류가 발생했습니다: {exc}")
    st.stop()

if not month_data:
    st.error("엑셀에서 월별 상세 데이터를 찾지 못했습니다. 시트에 '순번, 구분, 성명, 생년월일, 일자' 열이 있는지 확인해 주세요.")
    st.stop()

months = sorted(month_data.keys())
all_data = pd.concat([month_data[m] for m in months], ignore_index=True)

# 상단 요약
st.markdown("### 월별 자료")
month_cols = st.columns(len(months))
for col, month in zip(month_cols, months):
    mdf = month_data[month]
    col.metric(f"{month}월 기록", f"{len(mdf):,}건")
st.caption(f"파일: {file_name} · 조회 가능 월: {', '.join(str(m) + '월' for m in months)}")

# 관리자: 전체 직원별 합계표
if admin_ok:
    st.markdown("### 관리자 전체 직원 연장근무 합산표")
    selected_month = st.selectbox("조회 월", months, format_func=lambda x: f"{x}월")
    mdf = month_data[selected_month].copy()

    group_cols = ["_성명"]
    if "_구분" in mdf.columns:
        group_cols.insert(0, "_구분")

    agg_cols = [c for c in TIME_COLUMNS if c in mdf.columns]
    agg = {c: "sum" for c in agg_cols}
    agg["_총연장시간"] = "sum"
    summary = mdf.groupby(group_cols, dropna=False).agg(agg).reset_index()
    summary = summary.rename(columns={"_성명": "성명", "_구분": "구분", "_총연장시간": "총 연장시간"})
    summary = summary.sort_values("총 연장시간", ascending=False)

    total_row = {"성명": "전체 합계"}
    if "구분" in summary.columns:
        total_row["구분"] = ""
    for c in agg_cols:
