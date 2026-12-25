# Kitchen Timer (4자리 FND 카운트다운 주방 타이머)

## 1. 프로젝트 개요
- **프로젝트 목적**: 외부 라이브러리 없이 4자리 7-세그먼트(Common Anode)와 PNP 트랜지스터 다이나믹 구동(Dynamic Drive) 원리를 직접 구현하고, 3개의 택트 스위치로 자릿수 설정·카운트다운·중단 리셋을 제어하는 주방 타이머 제작

## 2. 사용 기술
- **Language**: C / C++ (Arduino Sketch)
- **Framework**: Arduino Core (외부 라이브러리 미사용, GPIO 직접 제어)
- **Hardware**:
  - Arduino Mega 2560
  - 4자리 7-세그먼트 FND (Common Anode)
  - PNP 트랜지스터 (예: `2N3906`) × 4 + 전류 제한 저항
  - 택트 스위치 × 3 (`button1`: UP, `button2`: DOWN, `button3`: NEXT/시작·중단)
- **Development Environment**: Arduino IDE

## 3. 주요 기능
- **자릿수별 숫자 설정 (`mode == 0`)**: `button1`(UP) / `button2`(DOWN)으로 현재 선택된 자리(`cur`)의 숫자를 `0~9` 순환 설정하며, 편집 중인 자리는 소수점(`dp`) 커서로 표시
- **모드 전환 및 리셋 (`button3`)**: 설정 모드에서 자릿수 이동(`0 → 1 → 2 → 3`) 후 마지막 자리에서 누르면 카운트다운 시작(`mode = 1`), 실행 중 누르면 즉시 중단 및 `numReset()`으로 `0000` 초기화
- **4자리 다이나믹 구동 & 카운트다운 (`mode == 1`)**: `showAll()` 1회(자리당 2ms × 4자리 ≈ 8ms)를 `frame`으로 125회 누적해 약 1초마다 `countDown()`(10진 빌림 처리) 실행, `0000` 도달 시 설정 모드 자동 복귀

## 4. 시스템 구성도

```mermaid
flowchart LR
    subgraph Input["입력부 (INPUT_PULLUP)"]
        B1["button1 (D2)<br/>숫자 +1 (UP)"]
        B2["button2 (D11)<br/>숫자 -1 (DOWN)"]
        B3["button3 (D12)<br/>자리 이동 / 시작·중단"]
    end

    MCU["Arduino Mega 2560<br/>다이나믹 스캔(8ms)<br/>& 모드 제어(mode 0/1)"]

    subgraph Output["출력부 (Common Anode · Active-LOW)"]
        SEG["seg[7] A~G (D3~D9)<br/>+ dp 커서 (D10)"]
        DIG["tran[4] PNP TR × 4<br/>port1~port4 (D40~D43)"]
        FND["4자리 7-세그먼트 FND"]
    end

    B1 --> MCU
    B2 --> MCU
    B3 --> MCU
    MCU --> SEG --> FND
    MCU --> DIG --> FND
```

### 동작 흐름도

```mermaid
stateDiagram-v2
    [*] --> mode0 : 초기화 (0000, cur=0)
    mode0 : 설정 모드 (mode = 0)
    mode1 : 실행 모드 (mode = 1)
    mode0 --> mode0 : button1/2 (숫자 증감) / button3 (cur < 3 → cur++)
    mode0 --> mode1 : button3 (cur == 3 → 타이머 시작)
    mode1 --> mode1 : frame >= 125 (약 1초)마다 countDown()
    mode1 --> mode0 : 0000 도달 또는 button3(중단·numReset)
```

## 5. 회로도 및 하드웨어 구성

| 부품 | 변수 / 신호 | Arduino Mega 핀 | 동작 논리 |
| :--- | :--- | :--- | :--- |
| **7-세그먼트 (CA)** | `SEG_A ~ SEG_G` (`seg[7]`) | `D3, D4, D5, D6, D7, D8, D9` | Active-LOW (`LOW` 점등) |
| **7-세그먼트 (CA)** | `dp` (소수점 커서) | `D10` | Active-LOW (`LOW` 점등) |
| **자릿수 PNP TR** | `port1 ~ port4` (`tran[4]`) | `D40, D41, D42, D43` | Active-LOW (`LOW` 도통) |
| **택트 스위치 1** | `button1` (UP) | `D2` | `INPUT_PULLUP` (`LOW` 눌림) |
| **택트 스위치 2** | `button2` (DOWN) | `D11` | `INPUT_PULLUP` (`LOW` 눌림) |
| **택트 스위치 3** | `button3` (NEXT/시작·중단) | `D12` | `INPUT_PULLUP` (`LOW` 눌림) |

## 6. 소스코드 구조

```text
kitchenTimer/
└── kitchenTimer.ino      # 핀 정의, setting[10][7] 테이블, 다이나믹 스캔, 버튼·카운트다운 로직
```

### 주요 함수 구성 (`kitchenTimer.ino`)
- `showAll()`: `tran[4]` 전체를 `HIGH`(소등) 처리 → `setting[digits[d]]` 패턴 출력 → 설정 중 자리에 `dp` 점등 → 해당 자리 `tran[d]`만 `LOW`(2ms 유지)
- `buttonNumber_up()` / `buttonNumber_down()`: 이전 상태(`prevUp`, `prevDown`)와 비교해 하강 엣지(`HIGH → LOW`) 및 30ms 디바운싱 후 `digits[cur]` 증감(0~9 순환)
- `buttonNext()`: `prevNext` 기반 엣지 감지 후 `mode == 0`에서는 `cur` 이동/시작, `mode == 1`에서는 중단 및 `numReset()` 호출
- `countDown()`: 일의 자리(`digits[3]`)부터 감소하며 0이면 9로 감고 윗자리 빌림 처리, `0000` 도달 시 설정 모드 복귀

## 7. 실행 방법
1. Arduino Mega 2560 보드에 위 핀 맵대로 4자리 FND(Common Anode), PNP 트랜지스터, 저항, 버튼 3개를 배선합니다.
2. Arduino IDE에서 `kitchenTimer.ino`를 열고 보드를 **Arduino Mega or Mega 2560**으로 선택한 뒤 업로드합니다.
3. 조작 순서:
   - `button1(D2)` / `button2(D11)`으로 현재 `dp` 점이 켜진 자리의 숫자를 설정합니다.
   - `button3(D12)`으로 다음 자리로 이동하며, 4번째 자리에서 한 번 더 누르면 카운트다운이 시작됩니다.
   - 실행 중 `button3(D12)`을 누르면 즉시 중단되고 `0000`으로 초기화됩니다.

## 8. 실행 결과
- **실행 화면**: *(실물 동작 사진 추가 예정)*
- **시연 영상**: *(동작 영상 링크 또는 GIF 추가 예정)*
- **테스트 결과**:
  - [ ] 4자리 FND 고스트(잔상) 없이 선명하게 표시되는지 확인
  - [ ] `button1`/`button2` 1회 입력 시 1씩만 증감(채터링 없음) 확인
  - [ ] `0100 → 0099` 등 자릿수 빌림 및 `0000` 도달 시 자동 정지 확인
  - [ ] 카운트다운 도중 `button3` 입력 시 즉시 중단·초기화 확인

## 9. 트러블슈팅
- **발생한 문제 1**: 4자리 FND 숫자가 옆 자리에 희미하게 번져 보이는 잔상(Ghosting) 현상
  - **문제 원인**: 이전 자릿수의 트랜지스터를 끄기 전에 다음 자리의 세그먼트 신호를 먼저 변경함
  - **해결 방법**: `showAll()`에서 모든 자릿수(`tran[i]`)를 먼저 `HIGH`(소등) 처리한 뒤 세그먼트 패턴을 출력하고 해당 자리만 `LOW`로 점등하도록 순서 고정
- **발생한 문제 2**: `button3`(NEXT)을 눌러도 반응하지 않거나 DOWN 버튼 상태에 영향을 받는 버그
  - **문제 원인**: `buttonNext()`에서 이전 상태 변수로 `prevNext` 대신 `prevDown`을 잘못 참조함
  - **해결 방법**: `buttonNext()`의 조건식을 `prevNext == HIGH && state == LOW`로 수정해 버튼별 독립 엣지 감지 보장
- **발생한 문제 3**: `0000` 상태에서 카운트다운이 실행될 때 `9999`로 바뀌며 계속 내려가는 문제
  - **문제 원인**: 빌림 루프가 모든 자리를 `9`로 바꾼 뒤 종료 조건을 처리하지 않음
  - **해결 방법**: 루프를 끝까지 통과한 경우(= 모든 자리가 0) `digits`를 `0000`으로 복구 후 `mode = 0`, `cur = 0`으로 자동 전환

## 10. 학습 내용 및 개선 방향
- **학습 내용**:
  - Common Anode FND와 PNP 트랜지스터의 Active-LOW 구동 논리 및 잔상 방지 다이나믹 스캔 원리 이해
  - 하강 엣지 감지(`prev*`) + 30ms 디바운싱을 통한 버튼 채터링 제거 및 자릿수 빌림 알고리즘 구현
- **개선 방향**:
  - 현재 `delay(2)` × 125프레임 누적 방식은 버튼 디바운싱(`delay(30)`) 시 표시가 잠시 멈추고 시간 오차가 누적될 수 있으므로, **`MsTimer2` 2ms 타이머 인터럽트**(ISR에서 1자리씩 스캔) + **`millis()` 1초 측정** 구조로 개선
  - 10진 초 단위(`0000~9999`) 외에 실제 주방 타이머처럼 `MM:SS`(60진법) 표시 및 종료 시 피에조 부저 알람 추가



### 소스

```cpp
// ===================== 핀 정의 =====================
const int SEG_A = 3, SEG_B = 4, SEG_C = 5, SEG_D = 6, SEG_E = 7, SEG_F = 8, SEG_G = 9; // 7-세그먼트 A~G (Common Anode: LOW=점등)
const int port1 = 40, port2 = 41, port3 = 42, port4 = 43;                              // 자릿수 선택 PNP 트랜지스터 (Active-LOW)
const int dp = 10;                                                                      // 소수점(DP) 커서 (LOW=점등)
int seg[7] = {SEG_A, SEG_B, SEG_C, SEG_D, SEG_E, SEG_F, SEG_G};
int tran[4] = {port1, port2, port3, port4};

const int button1 = 2;  // 숫자 증가 (UP)
const int button2 = 11; // 숫자 감소 (DOWN)
const int button3 = 12; // 자리 이동 / 타이머 시작·중단 (NEXT)

// 버튼 하강 엣지(HIGH→LOW) 감지용 이전 상태 (INPUT_PULLUP 기준 미입력=HIGH)
int prevUp = HIGH;
int prevDown = HIGH;
int prevNext = HIGH;

// ===================== 상태 변수 =====================
int digits[4] = {0, 0, 0, 0};  // 천·백·십·일 자리 숫자 (0~9)
int cur = 0;                   // 설정 모드에서 현재 선택된 자리 (0~3)
int mode = 0;                  // 0: 시간 설정, 1: 카운트다운 실행
int frame = 0;                 // 1초 카운트용 showAll() 호출 횟수 누적기

// 0~9 숫자별 A~G 출력 패턴 (Common Anode이므로 LOW=ON, HIGH=OFF)
int setting[10][7] = {
  {LOW, LOW, LOW, LOW, LOW, LOW, HIGH},     // 0
  {HIGH, LOW, LOW, HIGH, HIGH, HIGH, HIGH}, // 1
  {LOW, LOW, HIGH, LOW, LOW, HIGH, LOW},    // 2
  {LOW, LOW, LOW, LOW, HIGH, HIGH, LOW},    // 3
  {HIGH, LOW, LOW, HIGH, HIGH, LOW, LOW},   // 4
  {LOW, HIGH, LOW, LOW, HIGH, LOW, LOW},    // 5
  {LOW, HIGH, LOW, LOW, LOW, LOW, LOW},     // 6
  {LOW, LOW, LOW, HIGH, HIGH, HIGH, HIGH},  // 7
  {LOW, LOW, LOW, LOW, LOW, LOW, LOW},      // 8
  {LOW, LOW, LOW, LOW, HIGH, LOW, LOW}      // 9
};

void setup() {
  pinMode(button1, INPUT_PULLUP);
  pinMode(button2, INPUT_PULLUP);
  pinMode(button3, INPUT_PULLUP);

  pinMode(dp, OUTPUT);
  digitalWrite(dp, HIGH);          // DP 초기 소등

  for (int i = 0; i < 4; i++) {
    pinMode(tran[i], OUTPUT);
    digitalWrite(tran[i], HIGH);   // PNP 베이스 HIGH → 전 자릿수 초기 소등
  }
  for (int i = 0; i < 7; i++) {
    pinMode(seg[i], OUTPUT);
  }
}

// 4자리 숫자를 모두 0000으로 초기화
void numReset() {
  for (int i = 0; i < 4; i++) {
    digits[i] = 0;
  }
}

// 4자리 다이나믹 구동 (자리당 2ms × 4자리 = 약 8ms)
void showAll() {
  for (int d = 0; d < 4; d++) {
    for (int i = 0; i < 4; i++) digitalWrite(tran[i], HIGH);   // 전 자릿수 소등 후 세그먼트 변경 (잔상 방지)
    for (int i = 0; i < 7; i++) digitalWrite(seg[i], setting[digits[d]][i]);

    if (mode == 0 && d == cur) digitalWrite(dp, LOW);          // 설정 중인 자리에만 소수점(DP) 커서 점등
    else digitalWrite(dp, HIGH);

    digitalWrite(tran[d], LOW);                                // 현재 자리 PNP 도통 (점등)
    delay(2);
  }
}

// UP 버튼: 눌린 순간(하강 엣지 + 30ms 디바운싱) 현재 자리 +1 (9→0 순환)
void buttonNumber_up() {
  int state = digitalRead(button1);
  if (prevUp == HIGH && state == LOW) {
    delay(30);
    if (digitalRead(button1) == LOW) {
      digits[cur]++;
      if (digits[cur] > 9) digits[cur] = 0;
    }
  }
  prevUp = digitalRead(button1);
}

// DOWN 버튼: 눌린 순간(하강 엣지 + 30ms 디바운싱) 현재 자리 -1 (0→9 순환)
void buttonNumber_down() {
  int state = digitalRead(button2);
  if (prevDown == HIGH && state == LOW) {
    delay(30);
    if (digitalRead(button2) == LOW) {
      digits[cur]--;
      if (digits[cur] < 0) digits[cur] = 9;
    }
  }
  prevDown = digitalRead(button2);
}

// NEXT 버튼: 설정 모드(자리 이동 → 마지막 자리에서 시작) / 실행 모드(중단 및 0000 초기화)
void buttonNext() {
  int state = digitalRead(button3);
  if (prevNext == HIGH && state == LOW) {
    delay(30);
    if (digitalRead(button3) == LOW) {
      if (mode == 0) {
        if (cur < 3) {
          cur++;
        } else {
          mode = 1;     // 4번 자리(cur==3)에서 누르면 카운트다운 시작
          frame = 0;
        }
      } else {
        mode = 0;       // 실행 중 누르면 즉시 중단 후 초기화
        cur = 0;
        numReset();
      }
    }
  }
  prevNext = digitalRead(button3);
}

// 1초 단위 10진 카운트다운 (일의 자리부터 빌림 처리, 0000 도달 시 자동 종료)
void countDown() {
  for (int i = 3; i >= 0; i--) {
    if (digits[i] > 0) {
      digits[i]--;
      return;
    }
    digits[i] = 9;   // 현재 자리가 0이면 9로 감고 윗자리에서 빌림
  }
  // 모든 자리가 0이었던 경우: 9999로 바뀐 값을 0000으로 복구하고 설정 모드 복귀
  for (int i = 0; i < 4; i++) digits[i] = 0;
  mode = 0;
  cur = 0;
}

void loop() {
  showAll();         // 매 루프마다 4자리 스캔 표시 (약 8ms)
  buttonNext();      // 모드와 무관하게 NEXT/중단 버튼 감시

  if (mode == 0) {
    buttonNumber_up();
    buttonNumber_down();
  } else {
    frame++;
    if (frame >= 125) { // showAll 1회(약 8ms) × 125 ≈ 1초
      frame = 0;
      countDown();
    }
  }
}
```
