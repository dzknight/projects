import pickle
from sklearn.linear_model import LinearRegression
import numpy as np
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import platform
import os

# Windows 환경에 맞는 한글 폰트 설정
def setup_korean_font():
    system = platform.system()
    
    if system == 'Windows':
        # Windows에서 사용 가능한 한글 폰트들
        korean_fonts = [
            'Malgun Gothic',  # 맑은 고딕
            'Arial Unicode MS',
            'NanumGothic',
            'Batang',  # 바탕
            'Dotum'    # 돋움
        ]
        
        # 시스템에서 사용 가능한 폰트 찾기
        available_fonts = [f.name for f in fm.fontManager.ttflist]
        
        for font in korean_fonts:
            if font in available_fonts:
                plt.rcParams['font.family'] = font
                print(f"한글 폰트 설정 완료: {font}")
                return
        
        # 한글 폰트를 찾지 못한 경우 기본 설정
        plt.rcParams['font.family'] = 'DejaVu Sans'
        plt.rcParams['axes.unicode_minus'] = False
        print("한글 폰트를 찾을 수 없어 기본 폰트를 사용합니다.")
        
    elif system == 'Darwin':  # macOS
        plt.rcParams['font.family'] = 'AppleGothic'
        
    else:  # Linux
        font_path = '/usr/share/fonts/truetype/nanum/NanumGothic.ttf'
        if os.path.exists(font_path):
            font_prop = fm.FontProperties(fname=font_path, size=12)
            plt.rc('font', family=font_prop.get_name())
        else:
            plt.rcParams['font.family'] = 'DejaVu Sans'
    
    # 마이너스 기호 깨짐 방지
    plt.rcParams['axes.unicode_minus'] = False

# 폰트 설정 실행
setup_korean_font()

# 가상의 데이터로 모델 학습 (더 많은 데이터 포인트 추가)
X = np.array([[50], [100], [150], [200], [250], [300], [350], [400]])
y = np.array([3000, 5000, 7000, 9000, 11000, 13000, 15000, 17000])

print("모델 학습 중...")
model = LinearRegression()
model.fit(X, y)
print(f"모델 학습 완료! R² 스코어: {model.score(X, y):.4f}")

# 모델 저장 (피클링) - 에러 처리 추가
try:
    with open('my_model.pkl', 'wb') as file:  # 'wb': 쓰기 바이너리 모드
        pickle.dump(model, file)
    print("모델 저장 완료!")
except Exception as e:
    print(f"모델 저장 중 오류 발생: {e}")

# 모델 불러오기 (언피클링) - 에러 처리 추가
try:
    with open('my_model.pkl', 'rb') as file:  # 'rb': 읽기 바이너리 모드
        loaded_model = pickle.load(file)
    print("모델 불러오기 완료!")
except Exception as e:
    print(f"모델 불러오기 중 오류 발생: {e}")
    exit()

# 불러온 모델로 예측
test_values = [120, 180, 280]
print("\n=== 예측 결과 ===")
for value in test_values:
    prediction = loaded_model.predict([[value]])
    print(f"입력값 {value}: 예측값 {prediction[0]:.2f}")

# 데이터 시각화 (Windows 환경에서도 한글 표시)
plt.figure(figsize=(10, 6))
plt.scatter(X, y, color='blue', label='실제 데이터', s=100, alpha=0.7)

# 예측 라인 그리기
X_range = np.linspace(X.min(), X.max(), 100).reshape(-1, 1)
y_pred = model.predict(X_range)
plt.plot(X_range, y_pred, color='red', label='예측 라인', linewidth=2)

# 예측 포인트 표시
for value in test_values:
    pred = model.predict([[value]])
    plt.scatter(value, pred, color='green', s=150, marker='x', linewidth=3)
    plt.annotate(f'예측: {pred[0]:.0f}', 
                xy=(value, pred[0]), 
                xytext=(value+20, pred[0]+500),
                arrowprops=dict(arrowstyle='->', color='green'))

plt.xlabel('입력값 (X)')
plt.ylabel('예측값 (Y)')
plt.title('선형 회귀 모델 - 학습 데이터 및 예측 결과')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

# 그래프 저장
try:
    plt.savefig('model_prediction.png', dpi=300, bbox_inches='tight')
    print("그래프가 'model_prediction.png'로 저장되었습니다.")
except Exception as e:
    print(f"그래프 저장 중 오류 발생: {e}")

plt.show()

print("\n=== 프로그램 실행 완료 ===")
