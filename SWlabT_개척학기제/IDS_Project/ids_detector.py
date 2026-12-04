"""
12주차: 코드 구조 정리 - 탐지 로직 통합 버전

9주차에서 sliding_window.py(카운터)와 detect_threshold.py(scapy 연동)로
나뉘어 있던 걸 하나의 파일로 합치고, 명령줄 인자로 포트/임계값/윈도우를
바로 조정할 수 있게 정리했다. 로직 자체는 9주차와 동일(검증된 그대로),
구조만 정리한 것.

사용법 (라즈베리파이에서, 관리자 권한 필요):
    sudo python3 ids_detector.py --port 9000 --window 1.0 --threshold 20

실행하면 ids_week12.log에도 기록되고 콘솔에도 같이 찍힌다.
Ctrl+C로 종료.
"""

import argparse
import logging
import time
from collections import defaultdict, deque
from typing import Optional

from scapy.all import sniff, IP, TCP, UDP


class SlidingWindowCounter:
    """출발지(src)별로 최근 window_seconds 동안 몇 개가 왔는지 센다."""

    def __init__(self, window_seconds: float):
        self.window_seconds = window_seconds
        self._times = defaultdict(deque)

    def register(self, src: str, now: float) -> int:
        dq = self._times[src]
        dq.append(now)
        while dq and now - dq[0] >= self.window_seconds:
            dq.popleft()
        return len(dq)


class FloodDetector:
    """패킷을 분류하고, 카운터에 등록하고, 임계값을 넘으면 알림을 남긴다."""

    def __init__(self, target_port: int, window_seconds: float, threshold: int, cooldown: float):
        self.target_port = target_port
        self.threshold = threshold
        self.cooldown = cooldown
        self.counter = SlidingWindowCounter(window_seconds)
        self.last_alert_time = {}

    def classify(self, pkt) -> Optional[str]:
        if IP not in pkt:
            return None
        if TCP in pkt and pkt[TCP].dport == self.target_port:
            is_syn_only = (pkt[TCP].flags & 0x12) == 0x02  # SYN=1, ACK=0
            return "SYN" if is_syn_only else "TCP"
        if UDP in pkt and pkt[UDP].dport == self.target_port:
            return "UDP"
        return None

    def handle_packet(self, pkt):
        kind = self.classify(pkt)
        if kind is None:
            return

        src = pkt[IP].src
        now = time.time()
        count = self.counter.register(src, now)

        if count >= self.threshold:
            last = self.last_alert_time.get(src, 0)
            if now - last >= self.cooldown:
                logging.info(
                    f"[ALERT] 의심 노드: {src} | 최근 {self.counter.window_seconds}s 동안 "
                    f"{kind} 패킷 {count}개 (임계값 {self.threshold})"
                )
                self.last_alert_time[src] = now


def setup_logging(log_file: str):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%H:%M:%S"))
    logging.getLogger().addHandler(console)


def main():
    parser = argparse.ArgumentParser(description="경량 Flooding 탐지기 (패킷 레벨)")
    parser.add_argument("--port", type=int, default=9000, help="감시할 대상 포트 (기본 9000)")
    parser.add_argument("--window", type=float, default=1.0, help="시간창 길이(초) (기본 1.0)")
    parser.add_argument("--threshold", type=int, default=20, help="의심 노드 판단 임계값 (기본 20)")
    parser.add_argument("--cooldown", type=float, default=2.0, help="같은 노드 재알림 최소 간격(초)")
    parser.add_argument("--log", type=str, default="ids_week12.log", help="로그 파일 경로")
    args = parser.parse_args()

    setup_logging(args.log)
    detector = FloodDetector(
        target_port=args.port,
        window_seconds=args.window,
        threshold=args.threshold,
        cooldown=args.cooldown,
    )

    logging.info(
        f"탐지 시작 | 대상 포트={args.port} WINDOW={args.window}s "
        f"THRESHOLD={args.threshold}개 (scapy 패킷 캡처 기반)"
    )
    sniff(
        filter=f"tcp port {args.port} or udp port {args.port}",
        prn=detector.handle_packet,
        store=False,
    )


if __name__ == "__main__":
    main()
