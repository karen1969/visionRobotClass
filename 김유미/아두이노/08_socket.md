### socket 프로그래밍
- 네트워크에 연결된 두 프로그램이 데이터를 주고받을 수 있도록 하는 프로그래밍 방식
- TCP/UDP 포로토콜 모두 가능한데 보통 TCP 프로토콜을 이용한 client-server 프로그램으로 많이 개발

예시) 채팅서버, 게임서버 등..

```
server                        client

서버소켓 생성
listen
                               client 소켓생성
                        ←       connect 요청

accept(요청수락)
        서버와 클라이언트간에 소켓이 연결(파이프 연결)되어 소켓간에 통신이 가능 (read, write)
    
  read(수신)             ←       write 서버로 전송
  write(송신)            →       read(수신)

```

esp01_wifi_monitor.py
