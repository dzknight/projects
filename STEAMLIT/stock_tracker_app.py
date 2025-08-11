import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import numpy as np

# 페이지 설정
st.set_page_config(
    page_title="KOLD & UNG 실시간 주식 조회",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS 스타일링
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6b6b;
    }
    .stock-price {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .positive {
        color: #00C851;
    }
    .negative {
        color: #FF4444;
    }
    .stock-info {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 주식 데이터 가져오기 함수
@st.cache_data(ttl=30)  # 30초간 캐시
def get_stock_data(symbol):
    """실시간 주식 데이터를 가져오는 함수"""
    try:
        ticker = yf.Ticker(symbol)
        
        # 현재 주식 정보
        info = ticker.info
        
        # 최근 1일 데이터 (실시간)
        hist_1d = ticker.history(period="1d", interval="1m")
        
        # 최근 5일 데이터
        hist_5d = ticker.history(period="5d", interval="5m")
        
        # 최근 1개월 데이터
        hist_1m = ticker.history(period="1mo", interval="1h")
        
        return {
            'info': info,
            'hist_1d': hist_1d,
            'hist_5d': hist_5d,
            'hist_1m': hist_1m
        }
    except Exception as e:
        st.error(f"{symbol} 데이터를 가져오는데 실패했습니다: {e}")
        return None

def calculate_change(current, previous):
    """가격 변화량과 변화율 계산"""
    if previous == 0:
        return 0, 0
    change = current - previous
    change_percent = (change / previous) * 100
    return change, change_percent

def format_number(num, decimals=2):
    """숫자 포맷팅"""
    if pd.isna(num):
        return "N/A"
    return f"{num:,.{decimals}f}"

# 메인 타이틀
st.title("📈 KOLD & UNG 실시간 주식 조회 시스템")
st.markdown("---")

# 사이드바 설정
st.sidebar.header("🔧 설정")

# 주식 심볼 정보
stocks_info = {
    'KOLD': {
        'name': 'ProShares UltraShort 20+ Year Treasury',
        'description': '20년 이상 미국 국채 역방향 2배 레버리지 ETF',
        'emoji': '🔻'
    },
    'UNG': {
        'name': 'United States Natural Gas Fund',
        'description': '미국 천연가스 선물 추적 ETF',
        'emoji': '⛽'
    }
}

# 주식 선택
selected_stocks = st.sidebar.multiselect(
    "조회할 주식:",
    options=list(stocks_info.keys()),
    default=['KOLD', 'UNG'],
    format_func=lambda x: f"{stocks_info[x]['emoji']} {x} - {stocks_info[x]['name']}"
)

# 차트 기간 선택
chart_period = st.sidebar.selectbox(
    "차트 기간:",
    options=['1일', '5일', '1개월'],
    index=0
)

# 자동 새로고침 설정
auto_refresh = st.sidebar.checkbox("자동 새로고침", value=True)
refresh_interval = st.sidebar.slider("새로고침 간격 (초)", 10, 300, 30)

# 수동 새로고침 버튼
if st.sidebar.button("🔄 수동 새로고침", type="primary"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info("💡 데이터는 Yahoo Finance에서 제공되며, 실제 거래용이 아닌 참고용입니다.")

# 현재 시간 표시
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
st.success(f"✅ 마지막 업데이트: {current_time}")

if selected_stocks:
    # 실시간 주가 표시
    st.header("💰 현재 주가")
    
    # 주식별 데이터 가져오기
    stock_data = {}
    for symbol in selected_stocks:
        stock_data[symbol] = get_stock_data(symbol)
    
    # 메트릭 카드 표시
    cols = st.columns(len(selected_stocks))
    
    for idx, symbol in enumerate(selected_stocks):
        with cols[idx]:
            data = stock_data[symbol]
            if data and not data['hist_1d'].empty:
                info = data['info']
                hist = data['hist_1d']
                
                current_price = hist['Close'].iloc[-1]
                previous_close = info.get('previousClose', hist['Close'].iloc[0])
                
                change, change_percent = calculate_change(current_price, previous_close)
                
                # 델타 색상 설정
                if change > 0:
                    delta_color = "normal"
                elif change < 0:
                    delta_color = "inverse"
                else:
                    delta_color = "off"
                
                st.metric(
                    label=f"{stocks_info[symbol]['emoji']} {symbol}",
                    value=f"${current_price:.2f}",
                    delta=f"{change:+.2f} ({change_percent:+.2f}%)",
                    delta_color=delta_color
                )
                
                # 추가 정보 표시
                with st.expander(f"{symbol} 상세 정보"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**전일 종가:** ${format_number(previous_close)}")
                        st.write(f"**오늘 시가:** ${format_number(hist['Open'].iloc[0])}")
                        st.write(f"**오늘 최고가:** ${format_number(hist['High'].max())}")
                        st.write(f"**오늘 최저가:** ${format_number(hist['Low'].min())}")
                    with col2:
                        st.write(f"**거래량:** {format_number(hist['Volume'].sum(), 0)}")
                        st.write(f"**시가총액:** ${format_number(info.get('marketCap', 0), 0)}")
                        st.write(f"**52주 최고:** ${format_number(info.get('fiftyTwoWeekHigh', 0))}")
                        st.write(f"**52주 최저:** ${format_number(info.get('fiftyTwoWeekLow', 0))}")
            else:
                st.error(f"{symbol} 데이터를 가져올 수 없습니다.")
    
    # 비교 차트
    st.header("📊 가격 비교 차트")
    
    if len(selected_stocks) > 1:
        # 정규화된 가격 비교 (시작점을 100으로 설정)
        st.subheader("📈 정규화된 가격 비교 (시작점 = 100)")
        
        fig_comparison = go.Figure()
        
        for symbol in selected_stocks:
            data = stock_data[symbol]
            if data:
                if chart_period == '1일':
                    hist = data['hist_1d']
                    interval = "1분"
                elif chart_period == '5일':
                    hist = data['hist_5d']
                    interval = "5분"
                else:  # 1개월
                    hist = data['hist_1m']
                    interval = "1시간"
                
                if not hist.empty:
                    # 정규화: 첫 번째 값을 100으로 설정
                    normalized_prices = (hist['Close'] / hist['Close'].iloc[0]) * 100
                    
                    fig_comparison.add_trace(go.Scatter(
                        x=hist.index,
                        y=normalized_prices,
                        mode='lines',
                        name=f"{symbol}",
                        line=dict(width=3)
                    ))
        
        fig_comparison.update_layout(
            title=f"정규화된 가격 비교 ({chart_period}, {interval} 간격)",
            xaxis_title="시간",
            yaxis_title="정규화된 가격 (시작점 = 100)",
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        
        st.plotly_chart(fig_comparison, use_container_width=True)
    
    # 개별 주식 차트
    st.header("📈 개별 주식 차트")
    
    for symbol in selected_stocks:
        data = stock_data[symbol]
        if data:
            st.subheader(f"{stocks_info[symbol]['emoji']} {symbol} - {stocks_info[symbol]['name']}")
            
            # 차트 데이터 선택
            if chart_period == '1일':
                hist = data['hist_1d']
                interval = "1분"
            elif chart_period == '5일':
                hist = data['hist_5d']
                interval = "5분"
            else:  # 1개월
                hist = data['hist_1m']
                interval = "1시간"
            
            if not hist.empty:
                # 캔들스틱 차트
                fig = go.Figure(data=go.Candlestick(
                    x=hist.index,
                    open=hist['Open'],
                    high=hist['High'],
                    low=hist['Low'],
                    close=hist['Close'],
                    name=symbol
                ))
                
                fig.update_layout(
                    title=f"{symbol} 가격 차트 ({chart_period}, {interval} 간격)",
                    xaxis_title="시간",
                    yaxis_title="가격 ($)",
                    template='plotly_white',
                    height=400,
                    xaxis_rangeslider_visible=False
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # 거래량 차트
                fig_volume = go.Figure()
                fig_volume.add_trace(go.Bar(
                    x=hist.index,
                    y=hist['Volume'],
                    name='거래량',
                    marker_color='lightblue'
                ))
                
                fig_volume.update_layout(
                    title=f"{symbol} 거래량",
                    xaxis_title="시간",
                    yaxis_title="거래량",
                    template='plotly_white',
                    height=200
                )
                
                st.plotly_chart(fig_volume, use_container_width=True)
                
                # 통계 정보
                st.subheader(f"📊 {symbol} 통계 정보")
                stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
                
                with stats_col1:
                    st.metric("평균 가격", f"${hist['Close'].mean():.2f}")
                with stats_col2:
                    st.metric("가격 변동성", f"{hist['Close'].std():.2f}")
                with stats_col3:
                    st.metric("최고가", f"${hist['High'].max():.2f}")
                with stats_col4:
                    st.metric("최저가", f"${hist['Low'].min():.2f}")
    
    # 상관관계 분석 (두 주식이 모두 선택된 경우)
    if len(selected_stocks) == 2:
        st.header("🔍 상관관계 분석")
        
        symbol1, symbol2 = selected_stocks
        data1 = stock_data[symbol1]
        data2 = stock_data[symbol2]
        
        if data1 and data2:
            # 같은 기간의 데이터 가져오기
            if chart_period == '1일':
                hist1 = data1['hist_1d']['Close']
                hist2 = data2['hist_1d']['Close']
            elif chart_period == '5일':
                hist1 = data1['hist_5d']['Close']
                hist2 = data2['hist_5d']['Close']
            else:
                hist1 = data1['hist_1m']['Close']
                hist2 = data2['hist_1m']['Close']
            
            # 시간 인덱스 맞추기
            common_index = hist1.index.intersection(hist2.index)
            if len(common_index) > 1:
                hist1_aligned = hist1.loc[common_index]
                hist2_aligned = hist2.loc[common_index]
                
                # 상관계수 계산
                correlation = hist1_aligned.corr(hist2_aligned)
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric(
                        "상관계수",
                        f"{correlation:.4f}",
                        help="1에 가까우면 양의 상관관계, -1에 가까우면 음의 상관관계"
                    )
                    
                    if correlation > 0.7:
                        st.success("강한 양의 상관관계")
                    elif correlation > 0.3:
                        st.info("약한 양의 상관관계")
                    elif correlation < -0.7:
                        st.error("강한 음의 상관관계")
                    elif correlation < -0.3:
                        st.warning("약한 음의 상관관계")
                    else:
                        st.info("상관관계 없음")
                
                with col2:
                    # 산점도
                    try:
                        fig_scatter = px.scatter(
                            x=hist1_aligned,
                            y=hist2_aligned,
                            title=f"{symbol1} vs {symbol2} 가격 상관관계",
                            labels={'x': f'{symbol1} 가격 ($)', 'y': f'{symbol2} 가격 ($)'},
                            trendline="ols"
                        )
                    except ImportError:
                        # statsmodels가 없는 경우 추세선 없이 표시
                        fig_scatter = px.scatter(
                            x=hist1_aligned,
                            y=hist2_aligned,
                            title=f"{symbol1} vs {symbol2} 가격 상관관계",
                            labels={'x': f'{symbol1} 가격 ($)', 'y': f'{symbol2} 가격 ($)'}
                        )
                        st.warning("추세선 표시를 위해서는 statsmodels 패키지가 필요합니다.")
                    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # 자동 새로고침
    if auto_refresh:
        time.sleep(refresh_interval)
        st.rerun()
        
else:
    st.warning("조회할 주식을 선택해주세요.")

# 푸터
st.markdown("---")
st.markdown("""
**📝 주의사항:**
- 이 데이터는 Yahoo Finance에서 제공되며, 실제 거래용이 아닌 참고용입니다.
- 주식 가격은 실시간으로 변동되며, 표시된 정보와 실제 가격 간에 차이가 있을 수 있습니다.
- KOLD는 역방향 ETF이므로 채권 가격과 반대로 움직입니다.
- UNG는 천연가스 선물을 추적하는 ETF입니다.
- 투자 결정은 신중하게 하시기 바랍니다.
""")

st.markdown("""
**📊 ETF 정보:**
- **KOLD (ProShares UltraShort 20+ Year Treasury)**: 20년 이상 미국 국채의 역방향 2배 레버리지 ETF
- **UNG (United States Natural Gas Fund)**: 천연가스 선물 가격을 추적하는 ETF
""")
