import streamlit as st
import yfinance as yf

# アプリのタイトル
st.set_page_config(page_title="IG証券投資管理ツール", layout="centered")
st.title("📊 デリバティブ・インデックス投資管理ツール")
st.caption("東大ぱふぇっと氏レポート戦略準拠（自動データ取得版）")

# --- 自動データ取得セクション ---
@st.cache_data(ttl=3600)  # 1時間はキャッシュを保持して動作を軽くする
def get_market_data():
    # S&P500 (^GSPC), ドル円 (JPY=X), VIX (^VIX) を取得
    tickers = {
        "sp500": "^GSPC",
        "usdjpy": "JPY=X",
        "vix": "^VIX"
    }
    results = {}
    for key, ticker in tickers.items():
        try:
            data = yf.Ticker(ticker).history(period="1d")
            results[key] = data['Close'].iloc[-1]
        except:
            results[key] = None
    return results

market_data = get_market_data()

# サイドバー：基本設定
st.sidebar.header("基本設定")
cash = st.sidebar.number_input("運用資金 (円)", value=200000, step=10000)
target_lev = st.sidebar.slider("目標レバレッジ (倍)", 1.0, 3.0, 1.5, 0.1)
vix_threshold = st.sidebar.number_input("VIX撤退閾値", value=20)

# メインセクション：市場状況入力
st.header("1. 市場状況（自動取得済み）")

col1, col2, col3 = st.columns(3)

# 取得に失敗した場合のデフォルト値を設定
with col1:
    default_sp500 = market_data["sp500"] if market_data["sp500"] else 7170.0
    sp500_price = st.number_input("S&P500価格 ($)", value=float(default_sp500))
with col2:
    default_usdjpy = market_data["usdjpy"] if market_data["usdjpy"] else 160.0
    usd_jpy = st.number_input("ドル円為替 (円)", value=float(default_usdjpy))
with col3:
    default_vix = market_data["vix"] if market_data["vix"] else 19.0
    current_vix = st.number_input("現在のVIX指数", value=float(default_vix))

st.info(f"💡 データ取得時刻: 市場の直近終値を表示しています")

# --- 計算ロジック ---
one_lot_value = sp500_price * 1 * usd_jpy  # 1ロットあたりの価値
max_buyable_value = cash * target_lev       # 目標レバレッジでの許容取引額
recommended_lots = round(max_buyable_value / one_lot_value, 2)

# 結果表示
st.header("2. 投資判断・計算結果")

# VIXアラート
if current_vix >= vix_threshold:
    st.error(f"⚠️ 【リスクオフ】VIXが{vix_threshold}以上です。ポジション縮小または静観を推奨します。")
else:
    st.success(f"✅ 【リスクオン】VIXは正常圏内です。目標レバレッジまで保有可能です。")

# 推奨売買
st.metric("推奨保有ロット数", f"{recommended_lots} ロット")

with st.expander("詳細なシミュレーション"):
    st.write(f"・1ロットの価値: {one_lot_value:,.0f} 円")
    st.write(f"・目標リスク曝露額: {max_buyable_value:,.0f} 円")
    
    # ロスカット目安
    # IG証券の証拠金率10%を想定
    maintenance_margin = (recommended_lots * one_lot_value) * 0.1
    drop_limit_yen = (cash - maintenance_margin) / recommended_lots
    drop_limit_usd = drop_limit_yen / usd_jpy
    st.warning(f"・理論上のロスカット価格: 約 {sp500_price - drop_limit_usd:,.0f} ドル (現在より約{((drop_limit_usd/sp500_price)*100):.1f}%の下落で証拠金維持率が危険になります)")

# 取引メモ
st.header("3. 取引メモ")
st.text_area("本日の相場観や取引記録", placeholder="例：VIXが安定しているので推奨ロット通りに調整。")
