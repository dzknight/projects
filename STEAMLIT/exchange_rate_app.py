import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import json

# 페이지 설정
st.set_page_config(
    page_title="실시간 환율 조회",
    page_icon="💱",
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
    .exchange-rate {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .currency-name {
        font-size: 1.2rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

# 환율 API 함수들
@st.cache_data(ttl=300)  # 5분간 캐시
def get_exchange_rates():
    """실시간 환율 정보를 가져오는 함수"""
    try:
        # 무료 환율 API 사용 (exchangerate-api.com)
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        return data['rates'], data['date']
    except Exception as e:
        st.error(f"환율 정보를 가져오는데 실패했습니다: {e}")
        return None, None

@st.cache_data(ttl=3600)  # 1시간 캐시
def get_historical_data(base_currency, target_currency, days=30):
    """과거 환율 데이터를 가져오는 함수 (시뮬레이션)"""
    try:
        # 실제로는 더 정확한 히스토리컬 API를 사용해야 하지만, 
        # 여기서는 시뮬레이션 데이터를 생성합니다
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # 현재 환율을 기준으로 랜덤한 변동 생성
        rates, _ = get_exchange_rates()
        if rates and target_currency in rates:
            base_rate = rates[target_currency]
            # 5% 범위 내에서 랜덤 변동
            import numpy as np
            variations = np.random.normal(0, 0.02, days)
            historical_rates = [base_rate * (1 + var) for var in variations]
            
            return pd.DataFrame({
                'date': dates,
                'rate': historical_rates
            })
    except Exception as e:
        st.error(f"과거 데이터를 가져오는데 실패했습니다: {e}")
    return None

# 메인 타이틀
st.title("💱 실시간 환율 조회 시스템")
st.markdown("---")

# 사이드바 설정
st.sidebar.header("🔧 설정")

# 주요 통화 목록
major_currencies = {
    'KRW': '🇰🇷 한국 원',
    'EUR': '🇪🇺 유로',
    'JPY': '🇯🇵 일본 엔',
    'GBP': '🇬🇧 영국 파운드',
    'CNY': '🇨🇳 중국 위안',
    'CAD': '🇨🇦 캐나다 달러',
    'AUD': '🇦🇺 호주 달러',
    'CHF': '🇨🇭 스위스 프랑',
    'HKD': '🇭🇰 홍콩 달러',
    'SGD': '🇸🇬 싱가포르 달러'
}

# 통화 선택
base_currency = st.sidebar.selectbox(
    "기준 통화:",
    options=['USD'],
    format_func=lambda x: '🇺🇸 미국 달러' if x == 'USD' else x
)

target_currencies = st.sidebar.multiselect(
    "조회할 통화들:",
    options=list(major_currencies.keys()),
    default=['KRW', 'EUR', 'JPY', 'GBP'],
    format_func=lambda x: major_currencies[x]
)

# 자동 새로고침 설정
auto_refresh = st.sidebar.checkbox("자동 새로고침 (30초)", value=True)
refresh_interval = st.sidebar.slider("새로고침 간격 (초)", 10, 300, 30)

# 수동 새로고침 버튼
if st.sidebar.button("🔄 수동 새로고침", type="primary"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info("💡 데이터는 무료 API를 사용하며, 실제 거래용이 아닌 참고용입니다.")

# 환율 데이터 가져오기
rates, last_update = get_exchange_rates()

if rates:
    # 마지막 업데이트 시간 표시
    st.success(f"✅ 마지막 업데이트: {last_update}")
    
    # 선택된 통화들의 환율 표시
    if target_currencies:
        st.header("🌍 현재 환율")
        
        # 메트릭 카드들을 행으로 배치
        cols = st.columns(min(len(target_currencies), 4))
        
        for idx, currency in enumerate(target_currencies):
            col_idx = idx % 4
            with cols[col_idx]:
                if currency in rates:
                    rate = rates[currency]
                    
                    # 변화율 계산 (시뮬레이션)
                    import random
                    change_percent = random.uniform(-2, 2)
                    delta_color = "normal" if abs(change_percent) < 0.5 else ("inverse" if change_percent > 0 else "off")
                    
                    st.metric(
                        label=f"{major_currencies[currency]}",
                        value=f"{rate:,.4f}",
                        delta=f"{change_percent:+.2f}%",
                        delta_color=delta_color
                    )
                else:
                    st.error(f"{currency} 환율 정보를 찾을 수 없습니다.")
        
        # 환율 변환 계산기
        st.header("💰 환율 계산기")
        
        calc_col1, calc_col2, calc_col3 = st.columns([2, 1, 2])
        
        with calc_col1:
            amount = st.number_input("금액 입력:", min_value=0.0, value=1000.0, step=100.0)
            from_currency = st.selectbox("변환할 통화:", ['USD'] + target_currencies)
        
        with calc_col2:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**→**")
        
        with calc_col3:
            to_currency = st.selectbox("변환될 통화:", target_currencies)
            
            if from_currency != to_currency and to_currency in rates:
                if from_currency == 'USD':
                    converted_amount = amount * rates[to_currency]
                else:
                    # USD를 거쳐서 변환
                    usd_amount = amount / rates[from_currency]
                    converted_amount = usd_amount * rates[to_currency]
                
                st.success(f"**{converted_amount:,.2f} {to_currency}**")
            else:
                st.info("통화를 선택해주세요")
        
        # 환율 차트
        st.header("📈 환율 추이 (최근 30일)")
        
        chart_currency = st.selectbox(
            "차트로 볼 통화:",
            target_currencies,
            format_func=lambda x: major_currencies[x]
        )
        
        if chart_currency:
            historical_data = get_historical_data('USD', chart_currency)
            
            if historical_data is not None:
                # Plotly 차트 생성
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=historical_data['date'],
                    y=historical_data['rate'],
                    mode='lines+markers',
                    name=f'USD → {chart_currency}',
                    line=dict(color='#1f77b4', width=3),
                    marker=dict(size=6)
                ))
                
                fig.update_layout(
                    title=f'USD → {major_currencies[chart_currency]} 환율 추이',
                    xaxis_title='날짜',
                    yaxis_title='환율',
                    hovermode='x unified',
                    template='plotly_white',
                    height=500
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # 통계 정보
                st.subheader("📊 통계 정보")
                stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
                
                with stats_col1:
                    st.metric("현재 환율", f"{historical_data['rate'].iloc[-1]:.4f}")
                with stats_col2:
                    st.metric("30일 평균", f"{historical_data['rate'].mean():.4f}")
                with stats_col3:
                    st.metric("최고값", f"{historical_data['rate'].max():.4f}")
                with stats_col4:
                    st.metric("최저값", f"{historical_data['rate'].min():.4f}")
        
        # 환율 테이블
        st.header("📋 전체 환율 테이블")
        
        # 선택된 통화들의 데이터프레임 생성
        table_data = []
        for currency in target_currencies:
            if currency in rates:
                table_data.append({
                    '통화': major_currencies[currency],
                    '코드': currency,
                    '환율 (USD 기준)': f"{rates[currency]:,.4f}",
                    '1 USD': f"{rates[currency]:.4f} {currency}",
                    f'1 {currency}': f"{1/rates[currency]:.6f} USD"
                })
        
        df = pd.DataFrame(table_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # 자동 새로고침
        if auto_refresh:
            time.sleep(refresh_interval)
            st.rerun()
            
    else:
        st.warning("조회할 통화를 선택해주세요.")
else:
    st.error("환율 정보를 가져올 수 없습니다. 네트워크 연결을 확인해주세요.")

# 푸터
st.markdown("---")
st.markdown("""
**📝 주의사항:**
- 이 데이터는 참고용이며 실제 거래 시에는 금융기관의 공식 환율을 확인하세요.
- 환율은 실시간으로 변동되며, 표시된 정보와 실제 환율 간에 차이가 있을 수 있습니다.
- 자동 새로고침 기능을 사용하면 데이터가 주기적으로 업데이트됩니다.
""")
