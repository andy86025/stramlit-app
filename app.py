
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI操盤助手",
    layout="wide"
)

# ===== 股票池 =====
STOCKS = {
    "6770.TW": "力積電",
    "8150.TW": "南茂",
    "2368.TW": "金像電",
    "3037.TW": "欣興",
    "3661.TW": "世芯-KY",
    "3017.TW": "奇鋐",
    "6531.TW": "愛普"
}

# ===== 技術分析 =====
def indicators(df):
    df["MA5"] = df["Close"].rolling(5).mean()
    df["MA10"] = df["Close"].rolling(10).mean()
    df["MA20"] = df["Close"].rolling(20).mean()

    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()

    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))

    ema12 = df["Close"].ewm(span=12).mean()
    ema26 = df["Close"].ewm(span=26).mean()

    df["MACD"] = ema12 - ema26
    df["Signal"] = df["MACD"].ewm(span=9).mean()

    return df

# ===== 主升段分析 =====
def ai_analysis(df):
    latest = df.iloc[-1]

    if latest["MA5"] > latest["MA10"] > latest["MA20"]:
        if latest["RSI"] > 85:
            return "🔥 主升段過熱"
        return "🚀 主升段"

    elif latest["MA5"] > latest["MA10"]:
        return "📈 準備轉強"

    return "👀 觀察中"

# ===== 強度分數 =====
def score(df):
    latest = df.iloc[-1]
    s = 0

    if latest["MA5"] > latest["MA10"]:
        s += 25

    if latest["MA10"] > latest["MA20"]:
        s += 25

    if latest["MACD"] > latest["Signal"]:
        s += 25

    if latest["RSI"] > 60:
        s += 25

    return s

# ===== 頁面標題 =====
st.title("📱 AI操盤助手 V2")
st.caption("手機版 AI 股票分析系統")

# ===== 強勢排行 =====
ranking = []

for ticker, name in STOCKS.items():
    df = yf.download(ticker, period="6mo", progress=False)

    if len(df) < 30:
        continue

    df = indicators(df)

    ranking.append({
        "股票": name,
        "代號": ticker,
        "強度": score(df),
        "AI判斷": ai_analysis(df),
        "收盤": round(df["Close"].iloc[-1], 2),
        "RSI": round(df["RSI"].iloc[-1], 2)
    })

rank_df = pd.DataFrame(ranking)
rank_df = rank_df.sort_values(by="強度", ascending=False)

st.subheader("🔥 今日最強股票排行")
st.dataframe(rank_df, use_container_width=True)

# ===== 選擇股票 =====
selected = st.selectbox(
    "選擇股票分析",
    rank_df["代號"]
)

df = yf.download(selected, period="6mo", progress=False)
df = indicators(df)

latest = df.iloc[-1]

# ===== 指標 =====
c1, c2, c3, c4 = st.columns(4)

c1.metric("收盤價", round(latest["Close"], 2))
c2.metric("RSI", round(latest["RSI"], 2))
c3.metric("MACD", round(latest["MACD"], 2))
c4.metric("AI判斷", ai_analysis(df))

# ===== AI建議 =====
st.subheader("🤖 AI操盤建議")

status = ai_analysis(df)

if "主升段" in status:
    st.success("均線多頭排列，主力偏多，可續抱觀察。")

if "過熱" in status:
    st.warning("RSI過熱，小心震盪與洗盤。")

if "觀察" in status:
    st.info("尚未完全轉強，等待突破訊號。")

# ===== K線圖 =====
st.subheader("📊 AI自動畫K線")

fig = go.Figure()

fig.add_trace(go.Candlestick(
    x=df.index,
    open=df["Open"],
    high=df["High"],
    low=df["Low"],
    close=df["Close"],
    name="K線"
))

fig.add_trace(go.Scatter(
    x=df.index,
    y=df["MA5"],
    mode="lines",
    name="MA5"
))

fig.add_trace(go.Scatter(
    x=df.index,
    y=df["MA10"],
    mode="lines",
    name="MA10"
))

fig.add_trace(go.Scatter(
    x=df.index,
    y=df["MA20"],
    mode="lines",
    name="MA20"
))

fig.update_layout(
    xaxis_rangeslider_visible=False,
    height=650
)

st.plotly_chart(fig, use_container_width=True)

# ===== AI雷達 =====
st.subheader("🧠 AI雷達")

if latest["RSI"] > 85:
    st.error("⚠️ 過熱區，小心追高")

elif latest["RSI"] > 60:
    st.success("✅ 多頭強勢")

else:
    st.warning("⚠️ 動能不足")

# ===== 手機使用教學 =====
st.subheader("📲 iPhone 使用方式")

st.markdown("""
1. 部署到 Streamlit Cloud  
2. 用 Safari 開啟網址  
3. 點分享  
4. 選『加入主畫面』  

之後就會像 App 一樣。
""")
