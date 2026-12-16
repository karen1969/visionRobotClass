## 7세그먼트 digit 출력

```c

int SEG_PIN[7] = {3,4,5,6,7,8,9};

int count = 0;                                 // 지금 출력할 숫자 (0~9 까지 무한반복)
unsigned long previousMillis = 0;              // 이전 시간 
const unsigned long interval = 2000;           // 출력 인터벌(간격)

//0~10 숫자 표현
const int digitArr[10][7] = {
  {0,0,0,0,0,0,1},    //0
  {1,0,0,1,1,1,1},    //1
  {0,0,1,0,0,1,0},    //2
  {0,0,0,0,1,1,0},    //3
  {1,0,0,1,1,0,0},    //4
  {0,1,0,0,1,0,0},    //5
  {0,1,0,0,0,0,0},    //6
  {0,0,0,1,1,1,1},    //7
  {0,0,0,0,0,0,0},    //8
  {0,0,0,0,1,0,0},    //9
};

void setup() {
  // 세그먼트 output 모드 설정
  for(int pin=3; pin<=9; pin++){
    pinMode(pin, OUTPUT);  
  }

  // 세그먼트 초기화(꺼짐)
  for(int pin=3; pin<=9; pin++){
    digitalWrite(pin, HIGH);
  } 
}

//지정된 숫자 출력
void timeDisp(int count){
    for(int j=0; j<7; j++) {
      digitalWrite(SEG_PIN[j], digitArr[count][j]); 
    }
}

void loop() {
  // 현재 시간 저장
  unsigned long currentMillis = millis();

  // interal만큼 시간이 경과되면 숫자 출력
  if (currentMillis - previousMillis >= interval) {
    //이전시간에 현재 시간 저장
    previousMillis = currentMillis;
    //카운터 증가. 10보다 크면 0
    count = ++count % 10;
    // 시간 출력 함수 호출
    timeDisp(count);
  } 

  // 다른 작업 처리

}
```

<img src="https://github.com/karen1969/visionRobot/blob/main/arduino/images/7%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8%EC%88%AB%EC%9E%90%EC%B6%9C%EB%A0%A5.drawio.png">

