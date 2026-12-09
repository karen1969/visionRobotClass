```c

const int BTN_PIN = 2;
const int PWMA = 11;               // 속도(PWM 핀)
const int DIRA = 32;               // 방향
volatile bool btnState = false;    // 버튼 클릭 여부
volatile int state = 0;


//             방향      속도
void motorA(int dir, int speed){
  digitalWrite(DIRA, dir);     // 방향 지정
  analogWrite(PWMA, speed);    // 속도 지정 (0 ~ 255)
}


// 버튼 클릭 인터럽트(이벤트) 핸들러
void onPress(){
  btnState = true;
}


void setup() {
  
  pinMode(BTN_PIN, INPUT_PULLUP);  // 버튼
  pinMode(PWMA, OUTPUT);           // 속도
  pinMode(DIRA, OUTPUT);           // 방향

  motorA(HIGH, 0);                 //멈춘 상태로 시작

  attachInterrupt(digitalPinToInterrupt(BTN_PIN),  onPress,  CHANGE );
}

void loop() {


  // 버튼 클릭되면 속도 단계 증가 (정지->저속->중속->고속)
  if( btnState == true) {
    delay(50);
    if(digitalRead(BTN_PIN) == LOW) {
      state = (state+1) % 4;
      //모터출력
      motorA(HIGH, state*80); 
    }
    btnState = false;
  }
  delay(1);
}

```
