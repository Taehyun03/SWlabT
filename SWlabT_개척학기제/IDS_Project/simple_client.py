"""
6주차: simple_server.py와 짝이 되는 클라이언트.
연결 -> 메시지 전송 -> 응답 수신 -> 종료, 이 한 번의 흐름만 한다.
사용법: python3 simple_client.py <서버IP> "<보낼 메시지>"
"""

import socket
import sys

DEFAULT_PORT = 9000


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 simple_client.py <서버IP> [보낼 메시지]")
        sys.exit(1)

    server_ip = sys.argv[1]
    message = sys.argv[2] if len(sys.argv) > 2 else "hello from client"

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(5)
        s.connect((server_ip, DEFAULT_PORT))
        print(f"[연결됨] {server_ip}:{DEFAULT_PORT}")

        s.sendall(message.encode("utf-8"))
        print(f"[전송] {message!r}")

        response = s.recv(1024)
        print(f"[수신] {response.decode('utf-8', errors='replace')!r}")


if __name__ == "__main__":
    main()
