"""뱀(Snake)의 위치, 이동, 방향 전환, 충돌 검사를 담당하는 파일입니다."""

# [파이썬 기본 기능] 타입 힌트를 문자열처럼 나중에 해석하게 해 구버전 파이썬(3.7~3.9)과 호환됩니다.
from __future__ import annotations

# [파이썬 표준 라이브러리] collections 모듈에서 deque(양쪽 끝 추가/삭제가 빠른 리스트)를 가져옵니다.
from collections import deque

# [직접 만든 모듈] settings.py에서 게임판 크기와 시작 방향(오른쪽) 설정값을 가져옵니다.
from settings import GRID_COLS, GRID_ROWS, RIGHT

# 좌표를 (x, y) 튜플로 다루기 쉽게 이름을 붙여 둔 타입 별칭입니다.
Position = tuple[int, int]
Direction = tuple[int, int]


class Snake:
    """게임판 위에서 움직이는 뱀을 표현하는 클래스입니다."""

    def __init__(self) -> None:
        # 뱀의 몸통 좌표 목록입니다. index 0이 머리, 마지막이 꼬리입니다.
        # deque는 일반 list보다 '앞에 추가(appendleft)'와 '뒤에서 제거(pop)'가 빠릅니다.
        self.body: deque[Position] = deque()
        self.direction: Direction = RIGHT
        # 키를 아주 빠르게 연속으로 눌렀을 때 입력을 잃지 않기 위해 모아 두는 대기열(큐)입니다.
        self.input_queue: deque[Direction] = deque()
        self.reset()

    def reset(self) -> None:
        """게임을 처음 시작할 때의 뱀 위치와 방향으로 되돌립니다."""
        # 게임판 정중앙에서 시작하도록 계산합니다. (// 는 몫만 구하는 나눗셈)
        start_x = GRID_COLS // 2
        start_y = GRID_ROWS // 2

        # 머리 1칸 + 몸통 2칸, 총 길이 3으로 시작합니다.
        self.body = deque(
            [
                (start_x, start_y),  # 머리
                (start_x - 1, start_y),  # 몸통 1
                (start_x - 2, start_y),  # 꼬리
            ]
        )
        self.direction = RIGHT
        # deque.clear(): 대기열 안에 남아 있던 이전 방향 입력을 모두 비웁니다.
        self.input_queue.clear()

    @property
    def head(self) -> Position:
        """현재 뱀의 머리 좌표를 반환합니다."""
        return self.body[0]

    def _is_opposite(self, dir1: Direction, dir2: Direction) -> bool:
        """두 방향이 정반대인지(예: 오른쪽 ↔ 왼쪽) 확인합니다."""
        return dir1[0] == -dir2[0] and dir1[1] == -dir2[1]

    def queue_direction(self, new_dir: Direction) -> None:
        """사용자가 누른 방향키를 대기열에 추가합니다.

        예: 오른쪽으로 가다가 한 프레임 안에 '위 → 왼쪽'을 빠르게 누르면,
        바로 적용할 때 생기는 '정반대 방향 역주행' 버그를 막아 줍니다.
        """
        # 너무 많은 입력이 쌓이지 않도록 최대 2개까지만 기억합니다.
        if len(self.input_queue) >= 2:
            return

        # 대기열에 이미 방향이 있으면 그 마지막 방향을 기준으로 비교합니다.
        last_dir = self.input_queue[-1] if self.input_queue else self.direction

        # 같은 방향이거나 정반대 방향이면 무시합니다.
        # deque.append(값): 대기열의 맨 뒤(오른쪽 끝)에 새 방향을 추가합니다.
        if new_dir != last_dir and not self._is_opposite(new_dir, last_dir):
            self.input_queue.append(new_dir)

    def apply_next_direction(self) -> None:
        """대기열에서 가장 먼저 들어온 방향을 꺼내 현재 방향으로 적용합니다."""
        # deque.popleft(): 대기열의 맨 앞(왼쪽 끝) 값을 꺼내고 삭제합니다. (선입선출, FIFO)
        if self.input_queue:
            self.direction = self.input_queue.popleft()

    def next_head(self) -> Position:
        """현재 방향으로 한 칸 이동했을 때 머리가 도착할 좌표를 계산합니다."""
        head_x, head_y = self.head
        dx, dy = self.direction
        return (head_x + dx, head_y + dy)

    def is_outside_board(self, pos: Position) -> bool:
        """좌표가 게임판(벽) 밖으로 나갔는지 확인합니다."""
        x, y = pos
        return not (0 <= x < GRID_COLS and 0 <= y < GRID_ROWS)

    def will_hit_self(self, next_pos: Position, will_grow: bool) -> bool:
        """다음 머리 위치가 자기 몸통과 부딪히는지 확인합니다.

        먹이를 먹지 않는 턴(will_grow=False)에는 꼬리가 앞으로 빠지므로,
        지금 꼬리가 있는 칸으로 머리가 들어가도 부딪히지 않은 것으로 봅니다.
        """
        body_to_check = self.body if will_grow else list(self.body)[:-1]
        return next_pos in body_to_check

    def move(self, next_pos: Position, grow: bool) -> None:
        """뱀을 한 칸 앞으로 이동시킵니다."""
        # deque.appendleft(값): 새 머리 칸을 맨 앞(왼쪽 끝)에 추가합니다.
        self.body.appendleft(next_pos)

        # deque.pop(): 먹이를 먹지 않았으면 맨 뒤(오른쪽 끝) 꼬리를 1칸 지워 길이를 유지합니다.
        # (먹이를 먹었으면 꼬리를 지우지 않으므로 자연스럽게 1칸 길어집니다!)
        if not grow:
            self.body.pop()
