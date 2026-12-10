# 머신러닝 스터디 01 — Scikit-learn 데이터셋 조사 및 예측 실습

> **스터디 배경**: AGV 키트 소프트웨어 제작을 위한 머신러닝 기초 파이프라인(데이터 로드 → 전처리 → 학습 → 평가) 실습  
> **담당 파트**: Scikit-learn (`sklearn.datasets`)
1

---

## 1. 스터디 개요 및 4대 데이터셋 플랫폼 비교

이번 스터디는 팀원별로 데이터셋 플랫폼을 하나씩 맡아 조사하고, 실습할 데이터셋과 머신러닝 모델을 선정해 직접 예측까지 돌려보는 것이 목표입니다.

| 플랫폼 | 역할 및 특징 | 주요 데이터 형태 | 장점 |
| :--- | :--- | :--- | :--- |
| **UCI Machine Learning Repository** | 전통적인 학술·교육용 머신러닝 데이터 아카이브 (Iris, Wine 등 원조 출처) | 정형 데이터 (CSV, 표) | 머신러닝 교과서·논문에서 검증된 표준 데이터 다수 |
| **Kaggle** | 세계 최대 데이터 분석 경진대회 및 데이터셋 공유 플랫폼 | 정형·이미지·텍스트 등 다양 | 실생활 주제 데이터 풍부, 타인의 분석 코드(Notebook) 참고 가능 |
| **Scikit-learn** *(담당)* | 파이썬 대표 머신러닝 라이브러리 내장 데이터셋 모듈 | 소·중규모 정형, 기초 이미지/텍스트 | **별도 다운로드 없이 코드 한 줄로 즉시 로드**, 빠른 실습에 최적 |
| **Hugging Face Datasets** | 최신 AI·딥러닝(LLM, Vision, Audio) 중심 데이터 허브 | 대규모 비정형 (텍스트·이미지·음성) | 최신 딥러닝·생성형 AI 파이프라인과 연동성 최강 |

---

## 2. Scikit-learn `datasets` 모듈 조사

Scikit-learn은 웹사이트에서 CSV 파일을 수동으로 내려받는 방식이 아니라, 파이썬 코드(`sklearn.datasets`)를 통해 데이터를 바로 불러오는 구조를 제공합니다. 공식 문서는 데이터셋을 크게 **3가지 카테고리**로 분류합니다.

### 2.1 데이터셋 제공 방식 3가지

1. **`load_*` (Toy Datasets — 내장형)**
   * 라이브러리 설치 시 기본 포함되어 있어 인터넷 연결 없이 즉시 로드됩니다.
   * 크기가 작고 결측치가 없어 알고리즘 개념 학습과 빠른 테스트에 적합합니다.
2. **`fetch_*` (Real World Datasets — 자동 다운로드형)**
   * 함수 실행 시 인터넷에서 자동으로 로컬 캐시에 내려받아 불러옵니다.
   * 실제 환경에 가까운 더 큰 규모의 데이터(이미지, 뉴스 텍스트, 대용량 표 등)를 제공합니다.
3. **`make_*` (Generated Datasets — 가상 생성형)**
   * 실제 데이터가 아니라, 샘플 수·특성 수·노이즈 비율 등을 직접 지정해 실습용 가상 데이터를 생성합니다.

### 2.2 주요 데이터셋 목록

| 분류 | 함수명 | 데이터 설명 | 문제 유형 | 수업 진행 여부 |
| :--- | :--- | :--- | :--- | :---: |
| `load_*` | `load_iris` | 붓꽃 3개 품종 분류 (150개) | 분류 | O |
| `load_*` | `load_breast_cancer` | 유방암 양성/악성 판별 (569개) | 이진 분류 | O |
| `load_*` | `load_wine` | 와인 3개 품종 분류 (178개) | 다중 분류 / PCA | **X (미진행)** |
| `load_*` | `load_digits` | **0~9 손글씨 숫자 8×8 이미지 (1,797개)** | **다중 분류** | **X (미진행)** |
| `load_*` | `load_diabetes` | 당뇨병 1년 후 진행도 예측 (442개) | 회귀 | **X (미진행)** |
| `fetch_*` | `fetch_california_housing` | 캘리포니아 주택 가격 예측 (20,640개) | 회귀 | O |
| `fetch_*` | `fetch_olivetti_faces` | 40명의 얼굴 흑백 이미지 (400장) | 이미지 분류 | **X (미진행)** |
| `fetch_*` | `fetch_20newsgroups` | 20개 주제의 뉴스 기사 텍스트 | 텍스트 분류 | **X (미진행)** |
| `make_*` | `make_classification` / `make_blobs` | 분류·군집화 테스트용 가상 데이터 생성 | 분류 / 군집화 | 선택 활용 |

---

## 3. 선정 데이터셋 및 적용 모델 설계

### 3.1 선정 데이터셋: `load_digits` (손글씨 숫자 이미지)

* **선정 이유**
  1. 수업에서 다루지 않은 새로운 데이터셋입니다.
  2. 8×8 픽셀로 구성된 이미지 분류 문제이므로, 추후 **AGV 카메라 비전/표지판 인식** 같은 이미지 기반 인식 로직을 이해하는 기초 워밍업으로 적합합니다.
* **데이터 스펙**
  * **전체 샘플 수**: 1,797개
  * **특성(Feature) 수**: 64개 (8×8 픽셀의 명암 값, 범위 `0.0 ~ 16.0`)
  * **타겟(Label)**: `0` ~ `9` (총 10개 숫자 클래스)
  * **결측치**: 없음

> **대안 후보**: 만약 공지에 언급된 표 형태 데이터로 맞추고 싶다면 `load_wine`(와인 3종 분류, 특성 13개)으로 동일하게 실습할 수 있습니다.

### 3.2 적용 모델 및 선정 이유

타겟이 0~9 중 하나를 맞추는 **다중 분류(Multi-class Classification)** 문제이므로, 수업에서 배운 5가지 대표 분류 모델을 모두 적용해 성능을 비교합니다.

| 모델 | 선정 이유 및 기대 특성 | 전처리 필요 여부 |
| :--- | :--- | :---: |
| **로지스틱 회귀** | 선형 분류의 기준선(Baseline) 성능 확인 | `StandardScaler` 적용 |
| **KNN (k=5)** | 픽셀 거리가 가까운 숫자 패턴을 직관적으로 비교 | `StandardScaler` 적용 |
| **의사결정 트리** | 단일 트리 구조의 분류 성능 및 과적합 경향 확인 | 불필요 |
| **랜덤 포레스트** | 여러 트리를 결합(앙상블)해 단일 트리 대비 성능 향상 확인 | 불필요 |
| **SVM (RBF 커널)** | 64차원 같은 고차원 공간에서 비선형 경계 탐색에 매우 강함 | `StandardScaler` 적용 |

*(확장 아이디어: 추후 64차원 픽셀 데이터를 **PCA**로 2차원으로 축소해 시각화하거나 **K-Means** 군집화도 연계 가능)*

---

## 4. 실습 코드 및 예측 실행 결과

실행 스크립트: `digits_prediction.py` (환경: Python 3.11.9 / scikit-learn 1.9.0)

### 4.1 전체 파이썬 코드

```python
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report

# 1. 데이터셋 불러오기 (별도 다운로드 없이 내장 데이터 로드)
digits = load_digits()
X, y = digits.data, digits.target

print("=== 1. 데이터셋 기본 정보 ===")
print(f"전체 샘플 수: {X.shape[0]}개")
print(f"특성(픽셀) 수: {X.shape[1]}개 (8x8 이미지)")
print(f"타겟 클래스: {digits.target_names.tolist()} (총 {len(digits.target_names)}개)")
print(f"픽셀 값 범위: {X.min()} ~ {X.max()}\n")

# 2. 학습용(80%) / 테스트용(20%) 데이터 분리
# stratify=y 로 각 숫자(0~9)의 비율을 균등하게 유지
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 3. 비교할 머신러닝 모델 정의
# 거리/경계 기반 모델(로지스틱 회귀, KNN, SVM)은 스케일링(StandardScaler) 파이프라인 적용
models = {
    "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42)),
    "KNN (k=5)": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
    "SVM (RBF)": make_pipeline(StandardScaler(), SVC(kernel="rbf", random_state=42)),
}

# 4. 모델별 학습 및 정확도 평가
print("=== 2. 모델별 예측 정확도 비교 ===")
best_name = None
best_acc = 0.0
best_pred = None

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"- {name:<20}: {acc * 100:.2f}%")
    if acc > best_acc:
        best_acc = acc
        best_name = name
        best_pred = y_pred

# 5. 최고 성능 모델 상세 결과 확인
print(f"\n=== 3. 최고 성능 모델 ({best_name}: {best_acc * 100:.2f}%) ===")
print("테스트 데이터 앞 15개 비교:")
print(f"실제 정답: {y_test[:15].tolist()}")
print(f"모델 예측: {best_pred[:15].tolist()}")

wrong_count = (y_test != best_pred).sum()
print(f"\n전체 테스트 {len(y_test)}개 중 정답 {len(y_test) - wrong_count}개 / 오답 {wrong_count}개")
print("\n[클래스별 상세 리포트]")
print(classification_report(y_test, best_pred))
```

### 4.2 실제 실행 결과

#### 모델별 정확도 비교 (테스트 데이터 360개 기준)

| 순위 | 모델 | 테스트 정확도 (Accuracy) | 비고 |
| :---: | :--- | :---: | :--- |
| **1** | **SVM (RBF)** | **97.50%** | 360개 중 351개 정답 (오답 9개) |
| 2 | Logistic Regression | 97.22% | 단순한 선형 모델임에도 높은 성능 |
| 3 | KNN (k=5) | 96.39% | 유사 픽셀 패턴 기반 분류 |
| 4 | Random Forest | 96.11% | 단일 트리 대비 +13.61%p 대폭 상승 |
| 5 | Decision Tree | 82.50% | 64차원 데이터에서 단일 트리의 한계(과적합) |

#### 최고 성능 모델 (`SVM (RBF)`) 예측 샘플 및 상세 리포트

```text
테스트 데이터 앞 15개 비교:
실제 정답: [5, 2, 8, 1, 7, 2, 6, 2, 6, 5, 0, 5, 9, 3, 4]
모델 예측: [5, 2, 8, 1, 7, 2, 6, 2, 6, 5, 0, 5, 9, 3, 4]

전체 테스트 360개 중 정답 351개 / 오답 9개

              precision    recall  f1-score   support
           0       1.00      1.00      1.00        36
           1       0.95      0.97      0.96        36
           2       1.00      1.00      1.00        35
           3       1.00      1.00      1.00        37
           4       0.95      0.97      0.96        36
           5       0.97      1.00      0.99        37
           6       0.97      1.00      0.99        36
           7       0.92      0.97      0.95        36
           8       1.00      0.91      0.96        35
           9       1.00      0.92      0.96        36

    accuracy                           0.97       360
```

### 4.3 결과 해석 (스터디 발표 포인트)

1. **고차원(64픽셀) 분류에서는 SVM이 가장 우수**: RBF 커널을 사용한 SVM이 **97.50%**로 최고 정확도를 기록했습니다.
2. **단일 트리 vs 앙상블 차이 체감**: 의사결정 트리(82.50%)와 랜덤 포레스트(96.11%)의 격차가 크게 나타나, 앙상블 기법의 효과를 명확히 확인할 수 있습니다.
3. **오답 패턴**: 숫자 `0, 2, 3`은 100% 맞춘 반면, 모양이 비슷하게 쓰이기 쉬운 `8, 9`(재현율 0.91~0.92)나 `7`(정밀도 0.92)에서 소수의 오답이 발생했습니다.
4. **파이프라인(`make_pipeline`) 활용**: `StandardScaler`를 모델과 묶어 학습 데이터 기준으로만 스케일링하도록 구성해 데이터 누수(Data Leakage)를 방지했습니다.
