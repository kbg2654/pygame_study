"""먹이(사과)의 위치를 만들고 관리하는 파일입니다."""

# [파이썬 기본 기능] 타입 힌트(예: Position | None)를 구버전 파이썬에서도 안전하게 쓰게 해 줍니다.
from __future__ import annotations

# [파이썬 표준 라이브러리] 무작위(랜덤) 선택 기능을 제공하는 random 모듈입니다. (먹이 위치 고르기)
import random

# [직접 만든 모듈] settings.py에서 게임판 가로·세로 칸 수를 가져옵니다.
from settings import GRID_COLS, GRID_ROWS

# [직접 만든 모듈] snake.py에 정의해 둔 좌표 타입 별칭 Position(tuple[int, int])을 가져옵니다.
from snake import Position


class Food:
    """뱀이 먹을 사과 1개를 표현하는 클래스입니다."""

    def __init__(self) -> None:
        # 현재 먹이의 격자 좌표 (x, y). 보드가 꽉 차면 None이 됩니다.
        self.position: Position | None = None

    def spawn(self, occupied: set[Position]) -> bool:
        """뱀이 차지하지 않은 빈 칸 중 한 곳에 먹이를 생성합니다.

        Args:
            occupied: 현재 뱀의 몸통이 차지하고 있는 좌표들의 집합(set)

        Returns:
            먹이를 성공적으로 만들었으면 True, 빈 칸이 하나도 없으면 False
        """
        # 게임판의 모든 칸 중에서 뱀 몸통에 포함되지 않은 칸만 모읍니다.
        empty_cells = [
            (x, y)
            for x in range(GRID_COLS)
            for y in range(GRID_ROWS)
            if (x, y) not in occupied
        ]

        # 빈 칸이 없으면(뱀이 게임판을 모두 채웠으면) 승리 상태입니다.
        if not empty_cells:
            self.position = None
            return False

        # random.choice(목록): 리스트 안의 여러 값 중 하나를 무작위로 꺼내 줍니다.
        self.position = random.choice(empty_cells)
        return True
