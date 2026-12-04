"""
6주차: Python 기반 메시지 송수신 스크립트 + 로그 출력 구조 구현

- 복잡한 동시성 제어(워커 풀 등)는 넣지 않는다. 한 번에 클라이언트 1개씩,
  연결 -> 수신 -> 응답 -> 종료를 반복하는 가장 단순한 구조.
- 이번 주차의 핵심은 "통신 자체"가 아니라, 그 통신을 구조적으로 기록하는
  로그 체계(콘솔 + 파일, 일관된 포맷)를 갖추는 것.
"""

import socket
import logging
from datetime import datetime

HOST = "0.0.0.0"
PORT = 9000

# --- 로그 구조: 콘솔 + 파일(server.log)에 동시에, 같은 포맷으로 기록 ---
logging.basicConfig(
    filename="server.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
console = logging.StreamHandler()
console.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%H:%M:%S"))
logging.getLogger().addHandler(console)


def handle_one_client(conn: socket.socket, addr):
    start = datetime.now()
    logging.info(f"[CONNECTED] {addr}")

    try:
        data = conn.recv(1024)
        if not data:
            logging.info(f"[EMPTY] {addr} 데이터 없이 연결 종료")
            return

        message = data.decode("utf-8", errors="replace")
        logging.info(f"[RECEIVED] {addr} {len(data)}bytes 수신: {message!r}")

        response = f"ECHO: {message}"
        conn.sendall(response.encode("utf-8"))
        logging.info(f"[SENT] {addr} 응답 전송: {response!r}")

    except OSError as e:
        logging.info(f"[ERROR] {addr} {e}")
    finally:
        duration = (datetime.now() - start).total_seconds()
        conn.close()
        logging.info(f"[CLOSED] {addr} 처리시간 {duration:.3f}s")


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    logging.info(f"서버 시작 {HOST}:{PORT} (한 번에 클라이언트 1개씩 순차 처리)")

    try:
        while True:
            conn, addr = server_socket.accept()
            handle_one_client(conn, addr)
    except KeyboardInterrupt:
        logging.info("서버 종료")
    finally:
        server_socket.close()


if __name__ == "__main__":
    main()
