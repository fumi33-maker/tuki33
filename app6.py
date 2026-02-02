import streamlit as st
import pandas as pd
from datetime import date
import calendar

# ページの設定
st.set_page_config(page_title="月と体調のログ", page_icon="🌙", layout="wide")

# --- 月齢計算ロジック ---
def get_moon_emoji(d):
    diff = d - date(2000, 1, 6)
    age = diff.days % 29.53
    if age < 1.8 or age >= 28.2: return "🌑"
    elif age < 5.5: return "🌒"
    elif age < 8.9: return "🌓"
    elif age < 12.6: return "🌔"
    elif age < 16.3: return "🌕"
    elif age < 20.0: return "🌖"
    elif age < 23.6: return "🌗"
    else: return "🌘"

# --- データの管理（セッション状態） ---
if 'health_logs' not in st.session_state:
    st.session_state.health_logs = pd.DataFrame(
        columns=["日付", "体重", "気分"]
    )

# --- サイドバー：月の満ち欠けカレンダー ---
with st.sidebar:
    st.title("🌙 月のカレンダー")
    today = date.today()
    sel_year = st.number_input("年", value=today.year)
    sel_month = st.selectbox("月", list(range(1, 13)), index=today.month-1)
    
    cal = calendar.monthcalendar(sel_year, sel_month)
    st.write(f"### {sel_year}年 {sel_month}月")
    
    # 曜日のヘッダー
    cols_h = st.columns(7)
    days_ja = ["月", "火", "水", "木", "金", "土", "日"]
    for i, d_name in enumerate(days_ja):
        cols_h[i].caption(d_name)

    # カレンダーの中身
    for week in cal:
        cols = st.columns(7)
        for i, day in enumerate(week):
            if day != 0:
                d = date(sel_year, sel_month, day)
                emoji = get_moon_emoji(d)
                if d == today:
                    cols[i].markdown(f"**{day}**\n{emoji}")
                else:
                    cols[i].markdown(f"{day}\n{emoji}")

# --- メイン画面：入力フォーム ---
st.title("🏥 毎日の一言・健康ログ")

with st.form("health_form"):
    st.subheader("今日の記録を入力")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        log_date = st.date_input("日付", date.today())
        weight = st.number_input("体重 (kg)", min_value=0.0, value=50.0, step=0.1)
        
    with col3:
        mood = st.text_input("今の気分・一言", placeholder="眠い、だるい、イライラ、絶好調！など")
        st.write("チェック項目:")
        c1, c2, c3 = st.columns(3)
       

    if st.form_submit_button("記録を保存する"):
        new_entry = pd.DataFrame({
            "日付": [log_date],
            "体重": [weight],
            "気分": [mood],
          
        })
        st.session_state.health_logs = pd.concat([st.session_state.health_logs, new_entry], ignore_index=True)
        st.success("保存しました！")

# --- 振り返りエリア ---
st.write("---")
tab1, tab2 = st.tabs(["📋 記録一覧（気分と体重）", "📈 体重グラフ"])

with tab1:
    if not st.session_state.health_logs.empty:
        # 気分を見やすく表示
        st.dataframe(st.session_state.health_logs[["日付", "体重", "気分"]], use_container_width=True)
    else:
        st.info("データがありません")

with tab2:
    if not st.session_state.health_logs.empty:
        st.subheader("体重の推移")
        chart_data = st.session_state.health_logs.set_index("日付")["体重"]
        st.line_chart(chart_data)