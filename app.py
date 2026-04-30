import streamlit as st

# アプリのタイトル
st.title("📊 デリバティブ・インデックス投資管理ツール")
st.caption("東大ぱふぇっと氏レポート戦略準拠")

# サイドバー：基本設定
st.sidebar.header("基本設定")
cash = st.sidebar.number_input("運用資金 (円)", value=200000, step=10000)
target_lev = st.sidebar.slider("目標レバレッジ (倍)", 1.0, 3.0, 1.5, 0.1)
vix_threshold = st.sidebar.number_input("VIX撤退閾値", value=20)

# メインセクション：市場状況入力
st.header("1. 市場状況の入力")
col1, col2, col3 = st.columns(3)
with col1:
    sp500_price = st.number_input("S&P500価格 ($)", value=7170.0)
with col2:
    usd_jpy = st.number_input("ドル円為替 (円)", value=160.0)
with col3:
    current_vix = st.number_input("現在のVIX指数", value=19.0)

# 計算ロジック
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
    st.write(f"・現在の総リスク曝露額: {recommended_lots * one_lot_value:,.0f} 円")
    
    # ロスカット目安
    maintenance_margin = (recommended_lots * one_lot_value) * 0.1  # 証拠金10%想定
    drop_limit = (cash - maintenance_margin) / (recommended_lots * (one_lot_value / sp500_price))
    st.warning(f"・理論上のロスカット価格: 約 {sp500_price - drop_limit:,.0f} ドル (現在より約{((drop_limit/sp500_price)*100):.1f}%の下落)")

# 3. 自由入力のメモ欄
st.header("3. 取引メモ")
st.text_area("本日の相場観や取引記録", placeholder="例：VIXが上昇傾向なので少しロットを落とした。")
