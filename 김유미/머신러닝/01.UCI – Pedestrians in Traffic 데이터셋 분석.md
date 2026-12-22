
공식 사이트: [UCI Pedestrians in Traffic](https://archive.ics.uci.edu/dataset/536/pedestrian+in+traffic?utm_source=chatgpt.com)

### **UCI – Pedestrians in Traffic 데이터셋 분석**

**Pedestrians in Traffic**은 자율주행 자동차가 도로를 주행할 때 보행자와 주변 교통 참여자의 움직임을 분석하고, 미래 이동 경로를 예측하기 위한 데이터셋입니다.

특히 일반적인 보행자 이미지 데이터셋과 달리, **보행자의 위치뿐 아니라 시간에 따른 이동 경로, 신체 방향, 머리 방향, 주변 차량 및 다른 보행자의 위치까지 포함**한다는 특징이 있습니다.

자율주행, AMR, 로봇의 경로 계획 및 충돌 회피 알고리즘을 연구할 때 활용할 수 있습니다.

==🟢실제 주행 데이터==  ==🟡시계열 데이터==  ==🔴다중 에이전트==

## **1. 데이터셋 기본 정보**

|항목|내용|
|---|---|
|데이터셋|Pedestrians in Traffic|
|제공 기관|UCI Machine Learning Repository|
|등록일|2019년 7월 3일|
|데이터 수|4,760 Instances|
|특성 수|14 Features|
|데이터 유형|Multivariate, Sequential, Time-Series|
|주요 작업|Classification, Regression, Causal Discovery|
|라이선스|CC BY 4.0|

**데이터 수집 환경**

- 독일 남부의 도심 도로에서 수집
- 약 5시간 동안 차량을 운행하며 데이터 취득
- 단안 RGB 카메라
- 스테레오 RGB 카메라
- IMU 및 차등 GPS
- LiDAR 센서

원본 센서 데이터에서 전처리한 결과물은 45개의 보행자 이동 궤적과 정적 환경의 Semantic Map으로 구성됩니다.

## **2. 데이터셋 파일 구성**

다운로드하면 주요 파일은 다음과 같습니다.

|파일명|설명|
|---|---|
|`tracks.csv`|보행자 및 주변 에이전트의 시간별 이동 정보|
|`semantic_map.png`|도로 및 주변 환경의 의미 지도|
|`semantic_map_label_info.csv`|Semantic Map의 색상별 의미|
|`map2world_info.txt`|지도 좌표와 실제 월드 좌표 변환 정보|
|`agent_class_label_info.csv`|에이전트 종류별 클래스 정보|

특히 핵심 파일은 `tracks.csv`입니다.

이 파일을 분석하면 보행자가 시간에 따라 어디로 이동했는지 확인할 수 있습니다.

archive.ics.uci.edu

## **3. tracks.csv의 14개 컬럼 분석**

각 행은 특정 에이전트(보행자)의 특정 시간에서의 상태를 나타냅니다.

### **① 보행자 식별 및 위치 정보**

|컬럼|자료형|의미|
|---|---|---|
|`oid`|int|에이전트 고유 ID|
|`timestamp`|float|측정 시간(초)|
|`x`|float|X축 위치|
|`y`|float|Y축 위치|

예를 들어 다음과 같은 데이터가 있다고 가정하겠습니다.

|oid|timestamp|x|y|
|---|---|---|---|
|1|0.00|10.2|5.3|
|1|0.10|10.4|5.5|
|1|0.20|10.6|5.8|
|1|0.30|10.9|6.1|

이 데이터는 ID가 1인 보행자가 시간에 따라 이동한 위치를 나타내는 예시입니다. 실제 데이터의 일부를 그대로 옮긴 것은 아닙니다.

이 정보로 다음을 계산할 수 있습니다.

- 이동 거리
- 이동 속도
- 이동 방향
- 가속도
- 미래 위치 예측

### **② 신체 및 머리 방향 정보**

|컬럼|의미|
|---|---|
|`body_roll`|신체 좌우 기울기|
|`body_pitch`|신체 앞뒤 기울기|
|`body_yaw`|신체가 향하는 방향|
|`head_roll`|머리 좌우 기울기|
|`head_pitch`|머리 상하 방향|
|`head_yaw`|머리가 향하는 방향|

이 정보는 단순한 위치 예측보다 더 다양한 분석에 활용할 수 있습니다.

예를 들어 보행자의 이동 방향과 머리가 바라보는 방향을 비교하면 다음과 같은 분석이 가능합니다.

- 보행자가 진행 방향을 바라보는가?
- 주변 차량을 바라보고 있는가?
- 횡단보도를 건너기 위해 주변을 살피고 있는가?

단, 머리 방향만으로 보행자의 횡단 의도를 확정할 수는 없습니다.

### **③ 주변 에이전트 정보**

|컬럼|의미|
|---|---|
|`other_oid`|주변 에이전트의 ID 목록|
|`other_class`|주변 에이전트의 종류|
|`other_x`|주변 에이전트의 X좌표|
|`other_y`|주변 에이전트의 Y좌표|

여기서 중요한 점은 주변 에이전트도 함께 기록한다는 것입니다.

예를 들어 한 보행자 주변에 다음과 같은 객체가 존재할 수 있습니다.

- 자동차
- 자전거
- 다른 보행자

따라서 보행자 혼자 이동하는 것이 아니라 주변 교통 상황에 따라 어떻게 이동하는지 분석할 수 있습니다.

archive.ics.uci.edu

## **4. Semantic Map이란?**

[SiT Dataset: Socially Interactive Pedestrian Trajectory Dataset for Social Navigation Robots](https://images.openai.com/static-rsc-4/PXJrfdk6pU6OSWDs4esjrls_KR0ONmex362bHllr1KyqgTfmintAsx1C1CCTMS2eEt3PE82E_l8JuALtXDIAMU-ZtsGqDW3jDRwu0Nq_xvBftBieYsQF3ifVbrct5jXaXofCeLYEa-XHhrzUx0z7pJ_in0hkLJbkTVilyOYBXDg?purpose=inline)

[spalaboratory.github.io](https://spalaboratory.github.io/SiT/?utm_source=chatgpt.com)

`semantic_map.png`는 주변 환경을 의미별로 구분한 지도입니다.

일반적인 지도와 차이가 있습니다.

- 도로 영역
- 보행자 통행 영역
- 건물 및 기타 정적 환경

각 영역은 색상으로 구분되며, 정확한 색상과 클래스의 대응 관계는 `semantic_map_label_info.csv`에서 확인해야 합니다.

`map2world_info.txt`는 지도상의 좌표를 실제 월드 좌표로 변환할 때 사용합니다.

이 두 정보를 함께 사용하면 다음과 같은 연구가 가능합니다.

1. 보행자가 도로 위에 있는지 보도 위에 있는지 판단
2. 보행자가 횡단보도 방향으로 이동하는지 분석
3. 도로 환경을 고려한 이동 경로 예측
4. 로봇과 보행자 사이의 충돌 가능성 분석

## **5. 머신러닝 실습에 활용하는 방법**

이 데이터셋은 크게 네 가지 실습으로 확장할 수 있습니다.

|실습|입력 데이터|예측 결과|
|---|---|---|
|위치 예측|과거 x, y|미래 x, y|
|속도 예측|시간, 위치|미래 이동 속도|
|이동 방향 분류|위치 변화량|좌회전, 우회전, 직진|
|충돌 위험 분석|보행자 및 주변 객체 위치|위험도|

특히 추천하는 실습은 다음과 같습니다.

**실습 A. 보행자 이동 궤적 시각화**

- X축: 시간
- Y축: 위치
- 보행자별 이동 경로 표시
- ID별로 다른 색상 적용

**실습 B. 보행자 이동 속도 예측**

이전 위치와 현재 위치를 이용해 이동 속도를 계산합니다.

\[ v = \frac{\sqrt{(x_t-x_{t-1})^2+(y_t-y_{t-1})^2}}{t_t-t_{t-1}} \]

**실습 C. 미래 위치 예측**

- 입력: 과거 5개 시점의 위치
- 출력: 다음 시점의 위치
- 모델: Linear Regression, Random Forest, LSTM 비교

이렇게 하면 전통적인 머신러닝과 딥러닝을 비교하는 프로젝트로 발전시킬 수 있습니다.

## **6. Python으로 데이터 불러오기**

UCI에서 제공하는 `ucimlrepo` 패키지를 이용할 수 있습니다.

### **수업목표**

- UCI 데이터셋 다운로드
- Pandas로 데이터 로딩
- 컬럼 구조 및 결측치 확인
- 보행자별 이동 경로 분석

### **설치**

```
pip install ucimlrepo pandas numpy matplotlib seaborn
```

### **데이터 다운로드**

```python
import pandas as pd

df = pd.read_csv("tracks.csv")

print(df.head())
print(df.info())
print(df.describe())

# 결측치 확인
print(df.isnull().sum())

# 보행자 ID 종류
print(df["oid"].unique())

# 보행자별 데이터 개수
print(df.groupby("oid").size())
```

다만 실제 궤적 분석에서는 UCI가 제공하는 원본 파일 `tracks.csv`를 사용하는 것이 중요합니다.

### **CSV 데이터 분석**

```python
import pandas as pd

df = pd.read_csv("tracks.csv")

print(df.head())
print(df.info())
print(df.describe())

# 결측치 확인
print(df.isnull().sum())

# 보행자 ID 종류
print(df["oid"].unique())

# 보행자별 데이터 개수
print(df.groupby("oid").size())
```

참고로 주변 에이전트 정보인 `other_oid`, `other_class`, `other_x`, `other_y`는 리스트 형태로 저장됩니다. 일반 숫자 컬럼처럼 바로 모델에 입력하기보다는 별도의 파싱과 전처리가 필요합니다.

## **7. 자율주행 프로젝트에서 활용한다면?**

현재 공부하고 있는 카메라 기반 자율주행 및 로봇 주행 관점에서 보면 다음과 같은 연결이 가능합니다.

**보행자 기반 자율주행 시스템 구성**

**1. 보행자 및 객체 인식**
    YOLO / OpenCV

     ↓
     
**2. 객체 추적**
    ByteTrack / DeepSORT

     ↓
     
**3. 이동 궤적 분석**
    Pedestrians in Traffic 데이터셋

     ↓
     
**4. 미래 위치 예측**
   Linear Regression / Random Forest / LSTM

     ↓
     
**5. 자율주행 판단**
    감속 / 정지 / 회피 경로 계획


## **8. 이 데이터셋의 한계와 주의사항**

|항목|설명|
|---|---|
|데이터 규모|4,760개 인스턴스, 45개 보행자 궤적|
|이미지 데이터|원본 카메라 영상이 포함된 데이터셋은 아님|
|데이터 형식|위치 및 방향 중심의 수치 데이터|
|환경|독일 남부의 특정 도심 환경|
|활용 한계|YOLO 객체 탐지 학습용으로는 적합하지 않음|

특히 중요한 점은 **이 데이터셋은 보행자 이미지 탐지용이 아니라 보행자 이동 경로 예측용**이라는 것입니다.

보행자를 이미지에서 찾아내는 YOLO 학습에는 별도의 이미지와 바운딩 박스 라벨이 필요합니다.

## **9. 공식 다운로드 및 참고 자료**

- [UCI 공식 데이터셋 페이지](https://archive.ics.uci.edu/dataset/536/pedestrian+in+traffic?utm_source=chatgpt.com)
- [데이터셋 DOI](https://doi.org/10.24432/C5189C?utm_source=chatgpt.com)
- 라이선스: CC BY 4.0 (출처 표시 필요)


**제가 추천하는 실습 순서**

1. Pandas로 `tracks.csv` 읽기
2. 보행자별 이동 경로를 Matplotlib으로 시각화
3. 이동 거리와 속도 계산
4. Random Forest로 다음 위치 예측
5. LSTM으로 미래 1~3초 이동 경로 예측
6. 예측 결과를 자율주행 감속 및 정지 판단에 연결

이 데이터셋은 머신러닝의 회귀, 분류, 시계열 예측을 함께 실습하기에 좋은 자료입니다. 다만 실제 자율주행 시스템에 적용하려면 카메라에서 얻은 객체 위치와 이 데이터셋의 월드 좌표를 연결하는 추가 작업이 필요합니다.