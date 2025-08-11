import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
from datetime import datetime, date

# 페이지 설정
st.set_page_config(
    page_title="Streamlit 예제 앱",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 메인 제목
st.title("🚀 Streamlit 예제 애플리케이션")
st.markdown("---")

# 사이드바
st.sidebar.header("⚙️ 설정")
example_type = st.sidebar.selectbox(
    "예제 선택:",
    ["개인 정보", "데이터 분석", "차트 시각화", "계산기"]
)

st.sidebar.markdown("---")
st.sidebar.info("이 앱은 Streamlit의 다양한 기능을 보여주는 예제입니다.")

# 개인 정보 섹션
if example_type == "개인 정보":
    st.header("👤 개인 정보 입력")
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("이름을 입력하세요:", placeholder="홍길동")
        age = st.number_input("나이:", min_value=1, max_value=150, value=25)
        birth_date = st.date_input("생년월일:", value=date(1998, 1, 1))
        
    with col2:
        hobby = st.selectbox("취미:", ["독서", "영화감상", "운동", "게임", "요리", "여행"])
        satisfaction = st.slider("삶의 만족도 (1-10):", 1, 10, 7)
        married = st.checkbox("기혼")
    
    if st.button("정보 제출", type="primary"):
        if name:
            st.success("정보가 성공적으로 제출되었습니다!")
            
            # 결과 표시
            st.subheader("📋 입력된 정보")
            info_df = pd.DataFrame({
                "항목": ["이름", "나이", "생년월일", "취미", "만족도", "결혼 여부"],
                "내용": [name, f"{age}세", birth_date.strftime("%Y년 %m월 %d일"), 
                        hobby, f"{satisfaction}/10", "기혼" if married else "미혼"]
            })
            st.table(info_df)
        else:
            st.error("이름을 입력해주세요!")

# 데이터 분석 섹션
elif example_type == "데이터 분석":
    st.header("📊 데이터 분석 예제")
    
    # 샘플 데이터 생성
    @st.cache_data
    def generate_sample_data():
        np.random.seed(42)
        dates = pd.date_range('2024-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            '날짜': dates,
            '매출': np.random.normal(1000, 200, 100).round(0),
            '방문자수': np.random.poisson(150, 100),
            '전환율': np.random.uniform(0.02, 0.08, 100).round(4),
            '지역': np.random.choice(['서울', '부산', '대구', '인천'], 100)
        })
        return data
    
    df = generate_sample_data()
    
    st.subheader("📈 샘플 데이터")
    st.dataframe(df.head(10), use_container_width=True)
    
    # 통계 정보
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("총 매출", f"{df['매출'].sum():,.0f}원")
    with col2:
        st.metric("평균 방문자", f"{df['방문자수'].mean():.0f}명")
    with col3:
        st.metric("평균 전환율", f"{df['전환율'].mean():.2%}")
    with col4:
        st.metric("데이터 기간", f"{len(df)}일")

# 차트 시각화 섹션
elif example_type == "차트 시각화":
    st.header("📈 차트 시각화 예제")
    
    # 데이터 생성
    chart_data = pd.DataFrame({
        '날짜': pd.date_range('2024-01-01', periods=30, freq='D'),
        '매출': np.random.normal(1000, 150, 30),
        '비용': np.random.normal(600, 100, 30)
    })
    
    # 차트 타입 선택
    chart_type = st.selectbox("차트 유형 선택:", ["라인 차트", "바 차트", "산점도"])
    
    if chart_type == "라인 차트":
        st.subheader("📈 라인 차트")
        fig = px.line(chart_data, x='날짜', y=['매출', '비용'], 
                     title="일별 매출 및 비용 추이")
        st.plotly_chart(fig, use_container_width=True)
        
    elif chart_type == "바 차트":
        st.subheader("📊 바 차트")
        monthly_data = pd.DataFrame({
            '월': ['1월', '2월', '3월', '4월', '5월'],
            '매출': [2500, 3200, 2800, 3500, 4100]
        })
        fig = px.bar(monthly_data, x='월', y='매출', title="월별 매출")
        st.plotly_chart(fig, use_container_width=True)
        
    else:  # 산점도
        st.subheader("🔍 산점도")
        scatter_data = pd.DataFrame({
            '광고비': np.random.uniform(100, 1000, 50),
            '매출': np.random.uniform(500, 5000, 50)
        })
        fig = px.scatter(scatter_data, x='광고비', y='매출', 
                        title="광고비 vs 매출 상관관계")
        st.plotly_chart(fig, use_container_width=True)

# 계산기 섹션
elif example_type == "계산기":
    st.header("🧮 간단한 계산기")
    
    calc_type = st.radio("계산 유형:", ["기본 계산", "대출 계산기", "BMI 계산기"])
    
    if calc_type == "기본 계산":
        col1, col2, col3 = st.columns(3)
        
        with col1:
            num1 = st.number_input("첫 번째 숫자:", value=0.0)
        with col2:
            operation = st.selectbox("연산:", ["+", "-", "*", "/"])
        with col3:
            num2 = st.number_input("두 번째 숫자:", value=0.0)
        
        if st.button("계산하기"):
            try:
                if operation == "+":
                    result = num1 + num2
                elif operation == "-":
                    result = num1 - num2
                elif operation == "*":
                    result = num1 * num2
                elif operation == "/":
                    result = num1 / num2 if num2 != 0 else "0으로 나눌 수 없습니다"
                
                st.success(f"결과: {result}")
            except Exception as e:
                st.error(f"계산 오류: {e}")
    
    elif calc_type == "대출 계산기":
        st.subheader("🏠 대출 계산기")
        
        col1, col2 = st.columns(2)
        with col1:
            loan_amount = st.number_input("대출 금액 (원):", min_value=0, value=100000000, step=1000000)
            interest_rate = st.number_input("연 이자율 (%):", min_value=0.0, value=3.5, step=0.1)
        with col2:
            loan_years = st.number_input("대출 기간 (년):", min_value=1, value=30, step=1)
        
        if st.button("월 상환액 계산"):
            monthly_rate = interest_rate / 100 / 12
            total_months = loan_years * 12
            
            if monthly_rate > 0:
                monthly_payment = (loan_amount * monthly_rate * (1 + monthly_rate)**total_months) / \
                                ((1 + monthly_rate)**total_months - 1)
            else:
                monthly_payment = loan_amount / total_months
            
            total_payment = monthly_payment * total_months
            total_interest = total_payment - loan_amount
            
            st.subheader("💰 계산 결과")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("월 상환액", f"{monthly_payment:,.0f}원")
            with col2:
                st.metric("총 상환액", f"{total_payment:,.0f}원")
            with col3:
                st.metric("총 이자", f"{total_interest:,.0f}원")
    
    else:  # BMI 계산기
        st.subheader("⚖️ BMI 계산기")
        
        col1, col2 = st.columns(2)
        with col1:
            height = st.number_input("키 (cm):", min_value=100, max_value=250, value=170)
        with col2:
            weight = st.number_input("몸무게 (kg):", min_value=30, max_value=200, value=70)
        
        if st.button("BMI 계산"):
            height_m = height / 100
            bmi = weight / (height_m ** 2)
            
            if bmi < 18.5:
                category = "저체중"
                color = "blue"
            elif bmi < 25:
                category = "정상"
                color = "green"
            elif bmi < 30:
                category = "과체중"
                color = "orange"
            else:
                category = "비만"
                color = "red"
            
            st.subheader("📊 BMI 결과")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("BMI 지수", f"{bmi:.1f}")
            with col2:
                st.markdown(f"**분류:** :{color}[{category}]")

# 푸터
st.markdown("---")
st.markdown("💡 **팁:** 사이드바에서 다른 예제들도 살펴보세요!")