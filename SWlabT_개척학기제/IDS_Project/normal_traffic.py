"""
7주차: 정상 트래픽과 비교 '준비' - 정상 사용자 흉내 스크립트
- 6주차 simple_server.py를 대상으로, 일정 간격마다 평범한 요청을 계속 보낸다.
- 지금 당장 공격과 비교 분석을 하는 게 아니라, "다음 주차부터 공격 중에도 이 스크립트를
  같이 돌려서 정상 트래픽이 받는 영향을 측정할 수 있게" 준비해두는 것이 이번 주차의 목적.
- 매 요청의 왕복 시간(RTT)을 기록해서, 평소 기준값(baseline)을 먼저 확보한다.
"""

import socket
import sys
import time
from datetime import datetime

DEFAULT_PORT = 9000
INTERVAL_SECONDS = 3.0   # 요청 사이 간격
TIMEOUT_SECONDS = 5.0


def send_one(server_ip: str, port: int, message: str):
    start = time.time()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(TIMEOUT_SECONDS)
            s.connect((server_ip, port))
            s.sendall(message.encode("utf-8"))
            response = s.recv(1024)
        rtt = time.time() - start
        return True, rtt, response.decode("utf-8", errors="replace")
    except OSError as e:
        rtt = time.time() - start
        return False, rtt, str(e)


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 normal_traffic.py <서버IP> [반복횟수(기본: 무한)]")
        sys.exit(1)

    server_ip = sys.argv[1]
    max_count = int(sys.argv[2]) if len(sys.argv) > 2 else None

    print(f"대상: {server_ip}:{DEFAULT_PORT} | {INTERVAL_SECONDS}초 간격으로 정상 요청 전송")
    print("중단하려면 Ctrl+C\n")

    count = 0
    try:
        while max_count is None or count < max_count:
            count += 1
            ts = datetime.now().strftime("%H:%M:%S")
            ok, rtt, info = send_one(server_ip, DEFAULT_PORT, f"normal-{count}")
            status = "성공" if ok else "실패"
            print(f"[{ts}] #{count} {status} RTT={rtt:.3f}s {info!r}")
            time.sleep(INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\n정상 트래픽 생성 종료")


if __name__ == "__main__":
    main()
