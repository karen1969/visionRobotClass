import html
import ipaddress
import re
import socket
import time
from datetime import datetime

import serial
import serial.tools.list_ports
import streamlit as st


st.set_page_config(
    page_title="ESP-01 Wi-Fi Monitor",
    page_icon="📡",
    layout="wide",
)

st.title("📡 ESP-01 Wi-Fi Monitor")
st.caption("Arduino Mega 2560 · Serial Monitor · AT Command · TCP Client")

# ---------- Session state ----------
defaults = {
    "ser": None,
    "tcp": None,
    "serial_log": "",
    "tcp_log": "",
    "esp_ip": "192.168.0.105",
    "capture_server_ip": False,
    "server_ip_response": "",
    "server_ip_capture_deadline": 0.0,
    "last_serial_error": "",
    "last_tcp_error": "",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def stamp():
    return datetime.now().strftime("%H:%M:%S")


def append_log(key, message):
    st.session_state[key] += f"[{stamp()}] {message}\n"
    # Keep the most recent log data to prevent unlimited growth.
    st.session_state[key] = st.session_state[key][-30000:]


def render_log(log):
    log_html = html.escape(log)
    st.components.v1.html(
        f"""
        <style>
            html, body {{ margin: 0; padding: 0; }}
            #log-view {{
                box-sizing: border-box;
                height: 300px;
                overflow-y: auto;
                overflow-wrap: anywhere;
                padding: 0.75rem;
                border: 1px solid GrayText;
                border-radius: 0.5rem;
                background: Canvas;
                color: CanvasText;
                font: 13px/1.5 monospace;
                white-space: pre-wrap;
            }}
        </style>
        <pre id="log-view">{log_html}</pre>
        <script>
            const logView = document.getElementById("log-view");
            logView.scrollTop = logView.scrollHeight;
        </script>
        """,
        height=300,
        scrolling=False,
    )


def extract_ipv4_address(text):
    candidates = re.findall(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])", text)
    for candidate in candidates:
        try:
            return str(ipaddress.IPv4Address(candidate))
        except ipaddress.AddressValueError:
            continue
    return None


def close_serial():
    ser = st.session_state.ser
    if ser is not None:
        try:
            ser.close()
        except Exception:
            pass
    st.session_state.ser = None


def close_tcp():
    sock = st.session_state.tcp
    if sock is not None:
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except Exception:
            pass
        try:
            sock.close()
        except Exception:
            pass
    st.session_state.tcp = None


def send_serial(data: bytes, capture_server_ip=False):
    ser = st.session_state.ser
    if ser is None or not ser.is_open:
        st.warning("먼저 Serial 포트를 연결하세요.")
        return
    st.session_state.capture_server_ip = capture_server_ip
    st.session_state.server_ip_response = ""
    st.session_state.server_ip_capture_deadline = (
        time.monotonic() + 5 if capture_server_ip else 0.0
    )
    try:
        ser.write(data)
        ser.flush()
        display = data.decode("utf-8", errors="replace")
        append_log("serial_log", f"TX → {display!r}")
    except Exception as exc:
        st.session_state.capture_server_ip = False
        append_log("serial_log", f"송신 오류: {exc}")
        st.error(f"Serial 송신 오류: {exc}")


def send_tcp(data: bytes):
    sock = st.session_state.tcp
    if sock is None:
        st.warning("먼저 TCP 서버에 연결하세요.")
        return
    try:
        sock.sendall(data)
        append_log("tcp_log", f"TX → {data!r}")
    except Exception as exc:
        append_log("tcp_log", f"송신 오류: {exc}")
        st.error(f"TCP 송신 오류: {exc}")
        close_tcp()


# ---------- Connection settings ----------
serial_tab, tcp_tab, guide_tab = st.tabs(
    ["🔌 Serial / AT Command", "🌐 TCP Client", "📘 연결 가이드"]
)

with serial_tab:
    st.subheader("1. Serial Monitor 연결")

    ports = [p.device for p in serial.tools.list_ports.comports()]
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        port_choice = st.selectbox(
            "감지된 COM 포트",
            options=["직접 입력"] + ports,
            index=1 if ports else 0,
            key="port_choice",
        )
        manual_port = st.text_input(
            "COM 포트 직접 입력 (예: COM7)",
            value="",
            key="manual_port",
        )
        selected_port = manual_port.strip() if port_choice == "직접 입력" else port_choice

    with col2:
        baud = st.selectbox(
            "ESP-01 UART Baud rate",
            [115200, 9600, 57600, 38400, 19200, 74880],
            index=0,
            key="serial_baud",
        )

    with col3:
        line_ending = st.selectbox(
            "명령 줄바꿈",
            ["CR+LF", "LF", "CR", "없음"],
            index=0,
            key="line_ending",
        )

    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        if st.button("Serial 연결", type="primary", use_container_width=True):
            if not selected_port:
                st.error("COM 포트를 선택하거나 직접 입력하세요.")
            else:
                close_serial()
                try:
                    st.session_state.ser = serial.Serial(
                        port=selected_port,
                        baudrate=baud,
                        timeout=0,
                        write_timeout=1,
                    )
                    append_log(
                        "serial_log",
                        f"포트 연결됨: {selected_port} / {baud} baud",
                    )
                    st.success(f"{selected_port} 연결 성공")
                except Exception as exc:
                    st.error(f"Serial 연결 실패: {exc}")

    with c2:
        if st.button("Serial 해제", use_container_width=True):
            close_serial()
            append_log("serial_log", "Serial 연결 해제")

    with c3:
        if st.session_state.ser is not None and st.session_state.ser.is_open:
            st.success(f"연결됨: {st.session_state.ser.port}")
        else:
            st.info("Serial 연결 대기 중")

    st.divider()
    st.subheader("2. AT 명령 전송")

    at_col1, at_col2 = st.columns([3, 1])
    with at_col1:
        at_command = st.text_input(
            "AT 명령",
            value="AT",
            placeholder="예: AT+CWMODE?",
            key="at_command",
        )
    with at_col2:
        st.write("")
        st.write("")
        if st.button("명령 전송", type="primary", use_container_width=True):
            endings = {
                "CR+LF": b"\r\n",
                "LF": b"\n",
                "CR": b"\r",
                "없음": b"",
            }
            send_serial(at_command.encode("utf-8") + endings[line_ending])

    st.markdown("**자주 사용하는 AT 명령**")
    quick_commands = [
        ("AT", "AT"),
        ("펌웨어", "AT+GMR"),
        ("Wi-Fi 모드", "AT+CWMODE?"),
        ("주변 Wi-Fi 검색", "AT+CWLAP"),
        ("현재 IP", "AT+CIFSR"),
        ("다중 연결", "AT+CIPMUX=1"),
        ("TCP 서버 시작", "AT+CIPSERVER=1,333"),
        ("TCP 서버 종료", "AT+CIPSERVER=0"),
    ]
    qcols = st.columns(4)
    for i, (label, command) in enumerate(quick_commands):
        with qcols[i % 4]:
            if st.button(label, key=f"quick_{i}", use_container_width=True):
                endings = {
                    "CR+LF": b"\r\n",
                    "LF": b"\n",
                    "CR": b"\r",
                    "없음": b"",
                }
                send_serial(
                    command.encode("utf-8") + endings[line_ending],
                    capture_server_ip=command == "AT+CIPSERVER=1,333",
                )

    st.caption(
        "주의: TCP 서버 시작 버튼은 먼저 AT+CIPMUX=1 설정이 되어 있어야 합니다. "
        "Wi-Fi 접속은 AT+CWJAP=\"SSID\",\"PASSWORD\" 명령으로 수행하세요."
    )

    st.divider()
    st.subheader("3. Serial 수신 모니터")

    @st.fragment(run_every="300ms")
    def serial_monitor():
        if (
            st.session_state.capture_server_ip
            and time.monotonic() >= st.session_state.server_ip_capture_deadline
        ):
            st.session_state.capture_server_ip = False
            st.session_state.server_ip_response = ""
            append_log("serial_log", "TCP 서버 시작 응답에서 IP 주소를 찾지 못했습니다.")

        ser = st.session_state.ser
        if ser is not None and ser.is_open:
            try:
                waiting = ser.in_waiting
                if waiting:
                    raw = ser.read(waiting)
                    decoded = raw.decode("utf-8", errors="replace")
                    st.session_state.serial_log += decoded
                    st.session_state.serial_log = st.session_state.serial_log[-30000:]
                    if st.session_state.capture_server_ip:
                        st.session_state.server_ip_response = (
                            st.session_state.server_ip_response + decoded
                        )[-512:]
                        response_ip = extract_ipv4_address(
                            st.session_state.server_ip_response
                        )
                        if response_ip is not None:
                            st.session_state.esp_ip = response_ip
                            st.session_state.capture_server_ip = False
                            st.session_state.server_ip_response = ""
                            append_log(
                                "serial_log",
                                f"TCP Client IP 주소 자동 입력: {response_ip}",
                            )
                            st.rerun()
            except Exception as exc:
                append_log("serial_log", f"수신 오류: {exc}")

        render_log(st.session_state.serial_log)

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Serial 로그 지우기", key="clear_serial_log"):
                st.session_state.serial_log = ""
                st.rerun()
        with b2:
            if st.button("ESP 재시작 안내", key="esp_reset_hint"):
                st.info("어댑터의 RST 핀을 짧게 LOW로 당겼다가 HIGH로 복귀시키거나 전원을 재인가하세요.")

    serial_monitor()


with tcp_tab:
    st.subheader("4. TCP Client 연결")

    st.info(
        "ESP-01이 공유기에 접속하고 TCP 서버를 실행한 상태에서 연결하세요. "
        "PC도 ESP-01과 같은 LAN에 연결되어 있어야 합니다."
    )

    tc1, tc2, tc3 = st.columns([2, 1, 1])
    with tc1:
        esp_ip = st.text_input("ESP-01 IP 주소", key="esp_ip")
    with tc2:
        esp_port = st.number_input("TCP 포트", min_value=1, max_value=65535, value=333)
    with tc3:
        st.write("")
        st.write("")
        if st.button("TCP 연결", type="primary", use_container_width=True):
            close_tcp()
            try:
                sock = socket.create_connection((esp_ip.strip(), int(esp_port)), timeout=5)
                sock.settimeout(0.1)
                st.session_state.tcp = sock
                append_log("tcp_log", f"TCP 연결 성공: {esp_ip}:{int(esp_port)}")
                st.success("TCP 연결 성공")
            except Exception as exc:
                st.error(f"TCP 연결 실패: {exc}")

    tc4, tc5 = st.columns([1, 3])
    with tc4:
        if st.button("TCP 연결 해제", use_container_width=True):
            close_tcp()
            append_log("tcp_log", "TCP 연결 해제")
    with tc5:
        if st.session_state.tcp is not None:
            st.success(f"TCP 연결됨: {esp_ip}:{int(esp_port)}")
        else:
            st.warning("TCP 연결 대기 중")

    st.divider()
    st.subheader("5. TCP 데이터 송수신")

    tcp_message = st.text_input(
        "전송할 메시지",
        value="HELLO ESP",
        key="tcp_message",
    )
    tcp_col1, tcp_col2 = st.columns([1, 1])
    with tcp_col1:
        if st.button("문자열 전송", type="primary", use_container_width=True):
            send_tcp(tcp_message.encode("utf-8"))
    with tcp_col2:
        if st.button("문자열 + CRLF 전송", use_container_width=True):
            send_tcp((tcp_message + "\r\n").encode("utf-8"))

    st.caption(
        "TCP Client는 ESP-01 서버에 데이터를 보냅니다. "
        "ESP-01이 응답 데이터를 보내야 아래 수신 로그에 표시됩니다."
    )

    st.divider()
    st.subheader("6. TCP 수신 모니터")

    @st.fragment(run_every="300ms")
    def tcp_monitor():
        sock = st.session_state.tcp
        if sock is not None:
            try:
                data = sock.recv(4096)
                if data:
                    append_log("tcp_log", f"RX ← {data!r}")
                    try:
                        text_data = data.decode("utf-8")
                    except UnicodeDecodeError:
                        text_data = data.decode("utf-8", errors="replace")
                    append_log("tcp_log", f"텍스트: {text_data}")
                else:
                    append_log("tcp_log", "상대방이 연결을 종료했습니다.")
                    close_tcp()
            except socket.timeout:
                pass
            except BlockingIOError:
                pass
            except Exception as exc:
                append_log("tcp_log", f"수신 오류: {exc}")
                close_tcp()

        render_log(st.session_state.tcp_log)
        if st.button("TCP 로그 지우기", key="clear_tcp_log"):
            st.session_state.tcp_log = ""
            st.rerun()

    tcp_monitor()


with guide_tab:
    st.subheader("7. 실습 순서")

    st.markdown(
        """
1. Mega 2560에 Serial3 중계 코드를 업로드합니다.
2. ESP-01 어댑터와 Mega의 GND를 공통으로 연결합니다.
3. Mega D14(TX3) → ESP RX는 5V에서 3.3V로 레벨을 낮춰 연결합니다.
4. ESP TX → Mega D15(RX3)를 연결합니다.
5. Serial 탭에서 COM 포트와 Baud rate를 선택하고 연결합니다.
6. `AT` 버튼을 눌러 `OK` 응답을 확인합니다.
7. `AT+CWMODE=1`을 보낸 뒤 `AT+CWJAP="SSID","PASSWORD"`로 공유기에 접속합니다.
8. `AT+CIFSR`로 ESP-01의 IP 주소를 확인합니다.
9. `AT+CIPMUX=1`을 실행하고 `AT+CIPSERVER=1,333`으로 TCP 서버를 실행합니다.
10. TCP 탭에 IP 주소와 포트 333을 입력하고 연결합니다.
11. `HELLO ESP`를 전송하고 Serial 탭에서 `+IPD` 수신을 확인합니다.
        """
    )

    st.warning(
        "ESP-01 AT 펌웨어 버전에 따라 명령 지원 여부와 응답 형식이 다를 수 있습니다. "
        "일부 펌웨어에서는 TCP 서버 명령이나 연결 설정 방식이 다를 수 있습니다."
    )

st.divider()
st.caption(
    "ESP-01 Wi-Fi Monitor | Serial과 TCP 연결은 각각 독립적으로 동작합니다. "
    "앱을 종료하기 전에 연결 해제를 권장합니다."
)
