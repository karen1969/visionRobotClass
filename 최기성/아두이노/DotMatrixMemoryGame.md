# DotMatrix Memory Game (8x8 도트 매트릭스 기억력 게임)

## 1. 프로젝트 개요
- **프로젝트 목적**: Arduino Mega 2560 기반의 다양한 입출력 장치(MAX7219 도트 매트릭스, 1602 LCD, 4자리 7-세그먼트, 릴레이, 가변저항, 버튼)를 `delay()` 없이 완전 논블로킹(Non-blocking) 상태 머신(FSM)으로 통합 제어하는 임베디드 기억력 게임 구현

## 2. 사용 기술
- **Language**: C / C++ (Arduino Sketch)
- **Framework**: Arduino Core (`LiquidCrystal` 표준 라이브러리, MAX7219·7-세그먼트는 직접 제어)
- **Hardware**:
  - Arduino Mega 2560
  - MAX7219 8×8 LED 도트 매트릭스
  - 1602 캐릭터 LCD (4-bit 병렬 모드)
  - 4자리 7-세그먼트 디스플레이 (Common Cathode)
  - 3색 개별 LED (Red / Green / Blue) + 220Ω 저항 × 3
  - 1채널 릴레이 모듈 (기계식 클릭음 피드백)
  - 가변저항 (Potentiometer) & 택트 스위치 × 4
- **Development Environment**: Wokwi 시뮬레이터, Arduino IDE

## 3. 주요 기능
- **난이도 선택 및 실시간 미리보기**: 가변저항(ADC 0~1023)을 3구간으로 분할해 난이도(Lv1 `4×4`, Lv2 `6×6`, Lv3 `8×8`)를 선택하고, 도트 매트릭스 중앙에 활성 보드 영역을 실시간 표시
- **단계별 게임 진행 (FSM)**: `난이도 선택 → 시작 시프트 연출 → 5초 패턴 암기 → 30초 제한 입력 → 승/패 결과`의 6단계 상태 머신으로 동작
- **논블로킹 멀티태스킹 출력**: `micros()` 기반 2ms 7-세그먼트 멀티플렉싱(남은 시간 `SS.cc` 표시), `millis()` 기반 릴레이 40ms 클릭 펄스, 버튼 디바운싱, 커서 점멸(빈 칸/점 있는 칸 속도 차등)을 끊김 없이 동시 처리
- **스테이지 확장 및 피드백**: 스테이지 클리어 시 목표 점 개수 +1 증가, 실패 시 `X` 아이콘과 정답 패턴 공개 후 같은 난이도 Stage 1 재시작, 남은 시간 5초 이하 시 Red LED 경고 점멸

## 4. 시스템 구성도

```mermaid
flowchart LR
    subgraph Input["입력부"]
        POT["가변저항 (A0)<br/>난이도 선택"]
        BTN["버튼 4개 (D2~D5)<br/>X / Y / Dot / OK"]
    end

    MCU["Arduino Mega 2560<br/>Non-blocking FSM<br/>(millis / micros)"]

    subgraph Output["출력부"]
        MAT["MAX7219 8x8<br/>(D51~D53, shiftOut)"]
        LCD["1602 LCD<br/>(D7~D12, 4-bit)"]
        SEG["4자리 7-Segment<br/>(D22~D33, 2ms MUX)"]
        LED["LED R/G/B (D38~D40)<br/>& 릴레이 (D42)"]
    end

    POT --> MCU
    BTN --> MCU
    MCU --> MAT
    MCU --> LCD
    MCU --> SEG
    MCU --> LED
```

### 게임 상태 전이도 (FSM)

```mermaid
stateDiagram-v2
    [*] --> STATE_SELECT
    STATE_SELECT --> STATE_INTRO : OK 버튼
    STATE_INTRO --> STATE_MEMORIZE : 1.5초 연출 완료
    STATE_MEMORIZE --> STATE_PLAY : 5초 경과
    STATE_PLAY --> STATE_WIN : OK 제출 & 정답 일치
    STATE_PLAY --> STATE_LOSE : 오답 제출 또는 30초 초과
    STATE_WIN --> STATE_INTRO : 2초 후 (Stage+1, 점+1)
    STATE_LOSE --> STATE_INTRO : 2.5초 후 (Stage 1 재시작)
```

## 5. 회로도 및 하드웨어 구성

> Wokwi 배선 파일: `Study/DotMatrix_MemoryGame/diagram.json`

| 부품 | 모듈 핀 | Arduino Mega 핀 | 비고 |
| :--- | :--- | :--- | :--- |
| **MAX7219 8×8 매트릭스** | `DIN`, `CLK`, `CS` | `D51`, `D52`, `D53` | `shiftOut` 직렬 제어 |
| **1602 LCD** | `RS`, `E`, `D4~D7` | `D12`, `D11`, `D10~D7` | 4-bit 모드 (`RW`, `VSS`, `K` → GND) |
| **4자리 7-세그먼트 (CC)** | `A~G`, `DP` | `D22~D29` | `HIGH` 점등 |
| **4자리 7-세그먼트 (CC)** | `DIG1~DIG4` | `D30~D33` | `LOW` 자릿수 활성 |
| **LED (R / G / B)** | 애노드 (+ 220Ω) | `D38`, `D39`, `D40` | 캐소드 → GND |
| **릴레이 모듈** | `IN` | `D42` | 40ms 펄스 클릭음 |
| **가변저항** | `SIG` | `A0` | 0~1023 ADC 3분할 |
| **버튼 4개** | `X`, `Y`, `Dot`, `OK` | `D2`, `D3`, `D4`, `D5` | `INPUT_PULLUP` (Active-LOW) |

## 6. 소스코드 구조

```text
DotMatrix_MemoryGame/
├── sketch/
│   └── sketch.ino        # 메인 펌웨어 (드라이버 + FSM + 게임 로직)
├── diagram.json          # Wokwi 회로 배선 정의
├── libraries.txt         # 사용 라이브러리 목록 (LiquidCrystal)
└── wokwi-project.txt     # Wokwi 프로젝트 설정
```

### 주요 함수 구성 (`sketch.ino`)
- **MAX7219 제어**: `maxWrite()`, `initMatrix()`, `clearMatrix()`, `drawGrid()`, `drawBoardPreview()`
- **LED · 릴레이 · 7-세그먼트**: `setAllLeds()`, `clickRelay()`, `updateRelay()`, `setSegDashes()`, `setSegTime()`, `refresh7Seg()`
- **게임 로직 보조**: `applyLevel()`, `updateSelectDisplay()`, `countPlayerDots()`, `generateTargetDots()`, `updatePlayLCD()`, `isButtonPressed()`
- **상태 전환**: `enterSelect()`, `enterIntro()`, `enterMemorize()`, `enterPlay()`, `enterResult()`

## 7. 실행 방법
1. **Wokwi 시뮬레이터 실행**
   - [Wokwi](https://wokwi.com/)에서 Arduino Mega 프로젝트를 생성하거나 `diagram.json`, `libraries.txt`, `sketch/sketch.ino`를 불러와 시뮬레이션을 시작합니다.
2. **조작 방법 (Wokwi 키보드 단축키 지원)**
   - **난이도 선택**: 가변저항을 돌려 Level 1(`4×4`) ~ Level 3(`8×8`) 선택 후 **OK (`Enter`)**
   - **게임 입력**: **X (`→`)** / **Y (`↓`)**로 커서 이동, **Dot (`Space`)**로 점 표시/해제, **OK (`Enter`)**로 정답 제출

## 8. 실행 결과
- **실행 화면**: *(스크린샷 이미지 추가 예정)*
- **시연 영상**: *(GIF 또는 링크 추가 예정)*
- **테스트 결과**:
  - [ ] 가변저항 회전에 따른 `4×4 / 6×6 / 8×8` 미리보기 및 LCD 연동 확인
  - [ ] 5초 암기 → 30초 카운트다운(`SS.cc`) 중 7-세그먼트 깜빡임 없이 정상 출력 확인
  - [ ] 목표 개수 초과 시 `"Dots: Over"` 경고 후 1초 뒤 자동 복구 확인
  - [ ] 정답 시 스테이지·목표 점 증가 / 오답 및 시간 초과 시 정답 공개 후 재시작 확인

## 9. 트러블슈팅
- **차후 추가**

## 10. 학습 내용 및 개선 방향
- **학습 내용**:
  - `delay()` 없이 `millis()`/`micros()`와 유한 상태 머신(`GameState`)을 조합해 여러 주변장치를 동시에 제어하는 임베디드 멀티태스킹 설계 경험
  - MAX7219 레지스터 직접 초기화(`0x09`~`0x0F`) 및 비트 마스크(`uint8_t[8]`)를 활용한 메모리 절약형 그리드 연산
- **개선 방향**:
  - `shiftOut()` 대신 하드웨어 `SPI.h`를 사용해 매트릭스 통신 속도를 높이고 CPU 점유율 절감
  - 패배 후 Stage 1 자동 재시작 외에 난이도 선택 화면(`STATE_SELECT`)으로 돌아가는 리셋 버튼 기능 추가
  - EEPROM을 활용해 난이도별 최고 스테이지 기록(High Score) 저장 기능 확장



### 소스

```cpp
#include <LiquidCrystal.h>

// ===================== 핀 정의 =====================
const int MAX_DIN = 51; // MAX7219 직렬 데이터 입력 (DIN)
const int MAX_CLK = 52; // MAX7219 클럭 (CLK)
const int MAX_CS  = 53; // MAX7219 칩 선택 / 래치 (CS)

LiquidCrystal lcd(12, 11, 10, 9, 8, 7); // 1602 LCD 4-bit 모드 (RS, E, D4~D7)

const int SEG_PINS[8] = {22, 23, 24, 25, 26, 27, 28, 29}; // A~G, DP (Common Cathode: HIGH=점등)
const int DIG_PINS[4] = {30, 31, 32, 33};                 // DIG1~DIG4 (LOW=해당 자리 활성)

const int LED_PINS[3] = {38, 39, 40}; // Red, Green, Blue 상태 표시 LED
const int RELAY_PIN   = 42;           // 릴레이 클릭음 출력
const int POT_PIN     = A0;           // 난이도 선택 가변저항 (ADC 0~1023)

const int BTN_PINS[4] = {2, 3, 4, 5}; // 0:X이동, 1:Y이동, 2:점 토글, 3:확정/제출(OK)

// ===================== 게임 상태 및 변수 =====================
enum GameState {
  STATE_SELECT,   // 0: 난이도 선택
  STATE_INTRO,    // 1: 스테이지 시작 연출
  STATE_MEMORIZE, // 2: 5초 패턴 암기
  STATE_PLAY,     // 3: 30초 제한 좌표 입력
  STATE_WIN,      // 4: 스테이지 클리어
  STATE_LOSE      // 5: 실패 / 시간 초과
};

GameState state = STATE_SELECT;
unsigned long stateStartTime = 0; // 현재 상태 진입 시각 (millis 기준)

// 난이도 설정 (1: 4x4, 2: 6x6, 3: 8x8)
int selectedLevel = 1;
int boardSize     = 4;
int boardOffset   = 2; // 8x8 중앙 정렬 오프셋 (4x4→2, 6x6→1, 8x8→0)

int stage = 1;
int targetDotCount = 5;
const unsigned long MEM_DURATION_MS = 5000;  // 암기 시간 (5초)
const unsigned long PLAY_LIMIT_MS   = 30000; // 입력 제한 시간 (30초)

uint8_t targetGrid[8] = {0}; // 정답 패턴 (행 0~7, MSB=좌측 열)
uint8_t playerGrid[8] = {0}; // 플레이어 입력 패턴

int cursorX = 0; // 활성 보드 내 상대 좌표 (0 ~ boardSize-1)
int cursorY = 0;

// 암기 단계 및 논블로킹 갱신 제어
int memSecStep = 0;
unsigned long overMsgUntil = 0;     // "Dots: Over" 경고 유지 종료 시각
unsigned long lastMatrixRender = 0; // 매트릭스 마지막 갱신 시각 (30ms 주기 제어)
int lastIntroStep = -1;

// 릴레이 논블로킹 펄스 제어 (delay 없이 40ms 후 자동 OFF)
unsigned long relayOffTime = 0;

// 버튼 디바운싱 상태 (INPUT_PULLUP: 미입력=HIGH, 눌림=LOW)
bool lastBtnState[4] = {HIGH, HIGH, HIGH, HIGH};
bool btnReading[4]   = {HIGH, HIGH, HIGH, HIGH};
unsigned long lastDebounceTime[4] = {0, 0, 0, 0};
const unsigned long DEBOUNCE_DELAY = 35;

// 7-세그먼트 멀티플렉싱 버퍼 (0~9, 10=공백, 11='-')
uint8_t segDigits[4] = {11, 11, 11, 11};
bool segDP[4]        = {false, false, false, false};
int currentDig       = 0;
unsigned long lastMuxTime = 0; // 마지막 자릿수 전환 시각 (micros 기준)

// 7-세그먼트 폰트 (bit0=A ~ bit6=G, Common Cathode: 1=HIGH 점등)
const uint8_t SEG_FONT[12] = {
  0b00111111, // 0
  0b00000110, // 1
  0b01011011, // 2
  0b01001111, // 3
  0b01100110, // 4
  0b01101101, // 5
  0b01111101, // 6
  0b00000111, // 7
  0b01111111, // 8
  0b01101111, // 9
  0b00000000, // 10: 공백
  0b01000000  // 11: '-'
};

// 승패 결과용 8x8 비트맵 아이콘
const uint8_t ICON_O[8] = {
  0b00111100, 0b01000010, 0b10000001, 0b10000001,
  0b10000001, 0b10000001, 0b01000010, 0b00111100
};
const uint8_t ICON_X[8] = {
  0b10000001, 0b01000010, 0b00100100, 0b00011000,
  0b00011000, 0b00100100, 0b01000010, 0b10000001
};

// ===================== MAX7219 제어 =====================
// 레지스터 주소(1B) + 데이터(1B) 직렬 전송 후 CS 상승 엣지로 래치
void maxWrite(uint8_t reg, uint8_t data) {
  digitalWrite(MAX_CS, LOW);
  shiftOut(MAX_DIN, MAX_CLK, MSBFIRST, reg);
  shiftOut(MAX_DIN, MAX_CLK, MSBFIRST, data);
  digitalWrite(MAX_CS, HIGH);
}

// MAX7219 초기 레지스터 설정
void initMatrix() {
  pinMode(MAX_DIN, OUTPUT);
  pinMode(MAX_CLK, OUTPUT);
  pinMode(MAX_CS, OUTPUT);
  digitalWrite(MAX_CS, HIGH);

  maxWrite(0x0F, 0x00); // Display Test 해제
  maxWrite(0x09, 0x00); // Decode Mode 해제 (도트 직접 제어)
  maxWrite(0x0B, 0x07); // Scan Limit: 8행 전체(0~7)
  maxWrite(0x0A, 0x05); // Intensity: 밝기 5/15
  maxWrite(0x0C, 0x01); // Shutdown 해제 (정상 동작)
  clearMatrix();
}

void clearMatrix() {
  for (int r = 0; r < 8; r++) maxWrite(r + 1, 0x00);
}

void drawGrid(const uint8_t grid[8]) {
  for (int r = 0; r < 8; r++) maxWrite(r + 1, grid[r]);
}

// 난이도별 중앙 정렬된 활성 영역(size × size) 미리보기 표시
void drawBoardPreview(int size, int offset) {
  uint8_t rowBits = 0;
  for (int c = offset; c < offset + size; c++) {
    rowBits |= (1 << (7 - c)); // 좌측 열(0)이 bit7(MSB)에 대응
  }
  for (int r = 0; r < 8; r++) {
    if (r >= offset && r < offset + size) maxWrite(r + 1, rowBits);
    else                                  maxWrite(r + 1, 0x00);
  }
}

// ===================== LED & 릴레이 =====================
void setAllLeds(bool on) {
  for (int i = 0; i < 3; i++) digitalWrite(LED_PINS[i], on ? HIGH : LOW);
}

// 40ms 릴레이 펄스로 기계식 클릭음 발생 (논블로킹)
void clickRelay() {
  digitalWrite(RELAY_PIN, HIGH);
  relayOffTime = millis() + 40;
}

void updateRelay() {
  if (relayOffTime > 0 && millis() >= relayOffTime) {
    digitalWrite(RELAY_PIN, LOW);
    relayOffTime = 0;
  }
}

// ===================== 7-세그먼트 멀티플렉싱 =====================
void setSegDashes() {
  for (int i = 0; i < 4; i++) {
    segDigits[i] = 11;
    segDP[i] = false;
  }
}

// 밀리초(ms)를 SS.cc(초.백분의일초) 4자리로 변환해 버퍼에 저장
void setSegTime(unsigned long ms) {
  int hundredths = ms / 10;
  if (hundredths > 9999) hundredths = 9999;

  segDigits[0] = (hundredths / 1000) % 10;
  segDigits[1] = (hundredths / 100) % 10;
  segDigits[2] = (hundredths / 10) % 10;
  segDigits[3] = hundredths % 10;

  segDP[0] = false;
  segDP[1] = true; // 2번째 자리 뒤에 소수점 표시 (SS.cc)
  segDP[2] = false;
  segDP[3] = false;
}

// 2ms(2000us)마다 1자리씩 순환 점등 (전체 소등 → 패턴 출력 → 해당 자리 점등으로 잔상 방지)
void refresh7Seg() {
  if (micros() - lastMuxTime < 2000) return;
  lastMuxTime = micros();

  for (int i = 0; i < 4; i++) digitalWrite(DIG_PINS[i], HIGH);

  uint8_t pattern = SEG_FONT[segDigits[currentDig]];
  for (int s = 0; s < 7; s++) {
    digitalWrite(SEG_PINS[s], (pattern >> s) & 1);
  }
  digitalWrite(SEG_PINS[7], segDP[currentDig] ? HIGH : LOW);

  digitalWrite(DIG_PINS[currentDig], LOW);
  currentDig = (currentDig + 1) % 4;
}

// ===================== 게임 로직 보조 =====================
void applyLevel(int level) {
  selectedLevel = level;
  if (level == 1)      { boardSize = 4; boardOffset = 2; }
  else if (level == 2) { boardSize = 6; boardOffset = 1; }
  else                 { boardSize = 8; boardOffset = 0; }
}

void updateSelectDisplay() {
  // 윗줄: 좌측 "Level X", 우측 "NxN" (총 16칸)
  lcd.setCursor(0, 0);
  lcd.print("Level ");
  lcd.print(selectedLevel);
  lcd.print("      "); // 6칸 공백 -> 7 + 6 + 3 = 16칸
  lcd.print(boardSize);
  lcd.print("x");
  lcd.print(boardSize);

  // 아랫줄: 좌측 "Select: Level X"
  lcd.setCursor(0, 1);
  lcd.print("Select: Level ");
  lcd.print(selectedLevel);
  lcd.print(" ");

  drawBoardPreview(boardSize, boardOffset);
}

// playerGrid에 찍힌 전체 점 개수 계산
int countPlayerDots() {
  int cnt = 0;
  for (int r = 0; r < 8; r++) {
    for (int c = 0; c < 8; c++) {
      if (playerGrid[r] & (1 << c)) cnt++;
    }
  }
  return cnt;
}

// 활성 보드 범위 내에 중복 없이 targetDotCount개의 무작위 정답 점 생성
void generateTargetDots() {
  for (int r = 0; r < 8; r++) {
    targetGrid[r] = 0;
    playerGrid[r] = 0;
  }
  int placed = 0;
  while (placed < targetDotCount) {
    int rx = random(0, boardSize) + boardOffset;
    int ry = random(0, boardSize) + boardOffset;
    uint8_t mask = (1 << (7 - rx));
    if ((targetGrid[ry] & mask) == 0) {
      targetGrid[ry] |= mask;
      placed++;
    }
  }
}

void updatePlayLCD() {
  lcd.setCursor(0, 0);
  lcd.print("Lv");
  lcd.print(selectedLevel);
  lcd.print(" Stage ");
  lcd.print(stage);
  lcd.print("      "); // 이전 긴 문자열 잔상 지우기용 공백

  lcd.setCursor(0, 1);
  lcd.print("Dots: ");
  lcd.print(countPlayerDots());
  lcd.print("/");
  lcd.print(targetDotCount);
  lcd.print("      ");
}

// 논블로킹 버튼 디바운싱 (35ms 안정화 후 눌린 순간 1회만 true)
bool isButtonPressed(int idx) {
  bool pressed = false;
  bool reading = digitalRead(BTN_PINS[idx]);

  if (reading != btnReading[idx]) {
    lastDebounceTime[idx] = millis();
  }
  if ((millis() - lastDebounceTime[idx]) > DEBOUNCE_DELAY) {
    if (reading != lastBtnState[idx]) {
      lastBtnState[idx] = reading;
      if (lastBtnState[idx] == LOW) pressed = true;
    }
  }
  btnReading[idx] = reading;
  return pressed;
}

// ===================== 상태 전환 =====================
void enterSelect() {
  state = STATE_SELECT;
  stateStartTime = millis();
  setAllLeds(false);
  setSegDashes();

  // 가변저항(0~1023)을 3구간으로 분할해 난이도 결정
  int potVal = analogRead(POT_PIN);
  int lvl = (potVal < 341) ? 1 : (potVal < 682 ? 2 : 3);
  applyLevel(lvl);
  lcd.clear();
  updateSelectDisplay();
}

void enterIntro() {
  state = STATE_INTRO;
  stateStartTime = millis();
  lastIntroStep = -1;
  setAllLeds(true);
  clickRelay();
  setSegDashes();

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Level ");
  lcd.print(selectedLevel);
  lcd.print(" (");
  lcd.print(boardSize);
  lcd.print("x");
  lcd.print(boardSize);
  lcd.print(")");
  lcd.setCursor(0, 1);
  lcd.print("Stage ");
  lcd.print(stage);
  lcd.print(" Ready!");
}

void enterMemorize() {
  state = STATE_MEMORIZE;
  stateStartTime = millis();
  setAllLeds(false);

  generateTargetDots();
  drawGrid(targetGrid);

  memSecStep = 0;
  setSegTime(PLAY_LIMIT_MS); // 제한 시간(30.00) 미리 표시

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("MEMORIZE! (");
  lcd.print(targetDotCount);
  lcd.print(")");
  lcd.setCursor(0, 1);
  lcd.print("Time: 5s");
}

void enterPlay() {
  state = STATE_PLAY;
  stateStartTime = millis();
  overMsgUntil = 0;
  lastMatrixRender = 0;
  setAllLeds(false);
  clearMatrix();
  cursorX = 0;
  cursorY = 0;
  updatePlayLCD();
}

void enterResult(bool win) {
  state = win ? STATE_WIN : STATE_LOSE;
  stateStartTime = millis();
  setAllLeds(false);
  clickRelay();

  lcd.clear();
  if (win) {
    drawGrid(ICON_O);
    lcd.setCursor(0, 0);
    lcd.print("STAGE CLEAR!");
    lcd.setCursor(0, 1);
    int maxDots = boardSize * boardSize - 1;
    lcd.print("Next Dots: ");
    lcd.print(min(targetDotCount + 1, maxDots));
  } else {
    drawGrid(ICON_X);
    lcd.setCursor(0, 0);
    lcd.print("FAIL / TIME UP");
    lcd.setCursor(0, 1);
    lcd.print("Retry Level ");
    lcd.print(selectedLevel);
  }
}

// ===================== 메인 셋업 & 루프 =====================
void setup() {
  randomSeed(analogRead(A1)); // 미연결 아날로그 핀 노이즈로 난수 시드 초기화

  initMatrix();
  lcd.begin(16, 2);

  for (int i = 0; i < 8; i++) pinMode(SEG_PINS[i], OUTPUT);
  for (int i = 0; i < 4; i++) {
    pinMode(DIG_PINS[i], OUTPUT);
    digitalWrite(DIG_PINS[i], HIGH); // 초기 소등
  }
  for (int i = 0; i < 3; i++) pinMode(LED_PINS[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(BTN_PINS[i], INPUT_PULLUP);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);

  enterSelect();
}

void loop() {
  // 매 루프 최우선 실행: 7-세그먼트 스캔 + 릴레이 펄스 자동 해제
  refresh7Seg();
  updateRelay();

  unsigned long now = millis();
  unsigned long elapsed = now - stateStartTime;

  switch (state) {
    // 0. 난이도 선택 (가변저항으로 1~3 선택, OK 버튼으로 시작)
    case STATE_SELECT: {
      int potVal = analogRead(POT_PIN);
      int lvl = (potVal < 341) ? 1 : (potVal < 682 ? 2 : 3);
      if (lvl != selectedLevel) {
        applyLevel(lvl);
        updateSelectDisplay();
      }
      if (isButtonPressed(3)) {
        stage = 1;
        targetDotCount = 5;
        enterIntro();
      }
      break;
    }

    // 1. 시작 시프트 클리어 연출 (88ms × 17스텝 ≈ 1.5초)
    case STATE_INTRO: {
      int step = elapsed / 88;
      if (step <= 16) {
        if (step != lastIntroStep) {
          lastIntroStep = step;
          // 0x00FF를 좌측 시프트 후 상위 바이트 추출 → 8행 순차 채움 후 소거
          uint8_t rowMask = ((uint16_t)0x00FF << step) >> 8;
          for (int r = 0; r < 8; r++) {
            maxWrite(r + 1, ((rowMask >> r) & 1) ? 0xFF : 0x00);
          }
        }
      } else {
        enterMemorize();
      }
      break;
    }

    // 2. 문제 암기 (고정 5초, 1초마다 릴레이 클릭 + 0/2/4초에 R/G/B LED 순차 점등)
    case STATE_MEMORIZE: {
      int currentSec = elapsed / 1000;
      if (currentSec < 5 && currentSec >= memSecStep) {
        clickRelay();
        if (currentSec == 0) digitalWrite(LED_PINS[0], HIGH);
        if (currentSec == 2) digitalWrite(LED_PINS[1], HIGH);
        if (currentSec == 4) digitalWrite(LED_PINS[2], HIGH);
        memSecStep = currentSec + 1;
      }

      if (elapsed >= MEM_DURATION_MS) {
        enterPlay();
      }
      break;
    }

    // 3. 플레이어 입력 (30초 제한)
    case STATE_PLAY: {
      if (elapsed >= PLAY_LIMIT_MS) {
        setSegTime(0);
        enterResult(false);
        break;
      }

      unsigned long remaining = PLAY_LIMIT_MS - elapsed;
      setSegTime(remaining);

      // "Dots: Over" 경고 표시 1초 경과 시 원래 LCD 복구
      if (overMsgUntil > 0 && now >= overMsgUntil) {
        overMsgUntil = 0;
        updatePlayLCD();
      }

      // 남은 시간 5초 이하 시 Red LED 200ms 간격 경고 점멸
      if (remaining <= 5000) {
        digitalWrite(LED_PINS[0], ((now / 200) % 2 == 0) ? HIGH : LOW);
      }

      bool needRedraw = false;
      if (isButtonPressed(0)) { cursorX = (cursorX + 1) % boardSize; needRedraw = true; }
      if (isButtonPressed(1)) { cursorY = (cursorY + 1) % boardSize; needRedraw = true; }

      // 점 토글: 이미 있으면 제거, 목표 개수 초과 시 1초 경고, 여유 있으면 추가
      if (isButtonPressed(2)) {
        int gx = cursorX + boardOffset;
        int gy = cursorY + boardOffset;
        uint8_t mask = (1 << (7 - gx));
        bool alreadyHasDot = (playerGrid[gy] & mask) != 0;

        if (alreadyHasDot) {
          playerGrid[gy] &= ~mask;
          overMsgUntil = 0;
          updatePlayLCD();
        } else if (countPlayerDots() >= targetDotCount) {
          lcd.setCursor(0, 1);
          lcd.print("Dots: Over      ");
          overMsgUntil = now + 1000;
        } else {
          playerGrid[gy] |= mask;
          overMsgUntil = 0;
          updatePlayLCD();
        }
        needRedraw = true;
      }

      // OK 버튼: 8행 전체가 정답(targetGrid)과 일치하는지 판정
      if (isButtonPressed(3)) {
        bool match = true;
        for (int r = 0; r < 8; r++) {
          if (playerGrid[r] != targetGrid[r]) {
            match = false;
            break;
          }
        }
        enterResult(match);
        break;
      }

      // 도트 매트릭스는 30ms 주기로만 갱신해 세그먼트 멀티플렉싱 부하 감소
      if (needRedraw || (now - lastMatrixRender >= 30)) {
        lastMatrixRender = now;
        int gx = cursorX + boardOffset;
        int gy = cursorY + boardOffset;
        uint8_t cursorBit = (1 << (7 - gx));
        bool hasDot = (playerGrid[gy] & cursorBit) != 0;
        // 점이 있는 칸은 빠르게(110/150ms), 빈 칸은 천천히(220/440ms) 점멸해 구분
        bool cursorOn = hasDot ? ((now % 150) < 110) : ((now % 440) < 220);

        for (int r = 0; r < 8; r++) {
          uint8_t rowData = playerGrid[r];
          if (r == gy) {
            if (cursorOn) rowData |= cursorBit;
            else          rowData &= ~cursorBit;
          }
          maxWrite(r + 1, rowData);
        }
      }
      break;
    }

    // 4-A. 승리 연출 (2초간 LED 체이싱 후 점 +1개하여 다음 스테이지)
    case STATE_WIN: {
      int chase = (elapsed / 200) % 3;
      for (int i = 0; i < 3; i++) digitalWrite(LED_PINS[i], (i == chase) ? HIGH : LOW);
      if (elapsed >= 2000) {
        stage++;
        int maxDots = boardSize * boardSize - 1;
        if (targetDotCount < maxDots) targetDotCount++;
        enterIntro();
      }
      break;
    }

    // 4-B. 패배 연출 (1초 X 아이콘 → 1.5초 정답 공개 → 같은 난이도 Stage 1 재시작)
    case STATE_LOSE: {
      bool blink = ((elapsed / 250) % 2 == 0);
      setAllLeds(blink);
      if (elapsed >= 1000 && elapsed < 2500) {
        drawGrid(targetGrid);
      } else if (elapsed >= 2500) {
        stage = 1;
        targetDotCount = 5;
        enterIntro(); // 같은 난이도로 바로 재시작
      }
      break;
    }
  }
}
```
