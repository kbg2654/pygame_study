"""게임의 전체 흐름(메인 루프, 입력 처리, 규칙 판정)을 총괄하는 파일입니다.

이 파일은 '지휘자' 역할을 합니다.
- snake.py : 뱀의 움직임 계산
- food.py  : 먹이 위치 생성
- renderer.py : 화면에 그리기
"""

# [파이썬 기본 기능] 타입 힌트를 구버전 파이썬에서도 오류 없이 쓰기 위해 사용합니다.
from __future__ import annotations

# [파이썬 표준 라이브러리] 파이썬 시스템 제어용 모듈입니다. 여기서는 sys.exit()로 프로그램을 종료할 때 씁니다.
import sys

# [외부 라이브러리] 게임 창 생성, 이벤트(키보드/창 닫기) 처리, 속도 제어(Clock)를 위한 pygame입니다.
import pygame

# [직접 만든 모듈] 같은 폴더의 각 역할별 파일에서 클래스와 설정값을 가져옵니다.
from food import Food  # 먹이(사과) 관리
from renderer import GameRenderer  # 화면 그리기
from settings import (
    BASE_FPS,  # 시작 속도
    KEY_TO_DIRECTION,  # 키보드 키 -> 방향 매핑
    MAX_FPS,  # 최대 속도
    SPEED_UP_EVERY,  # 속도 증가 기준 점수 간격
    WINDOW_HEIGHT,  # 창 세로 크기
    WINDOW_TITLE,  # 창 제목
    WINDOW_WIDTH,  # 창 가로 크기
)
from snake import Snake  # 뱀의 위치/이동/충돌 관리


class SnakeGame:
    """스네이크 게임 한 판과 메인 루프를 관리하는 클래스입니다."""

    def __init__(self) -> None:
        # pygame.init(): pygame 내부 모듈(그래픽, 폰트, 이벤트 등)을 사용하기 전에 꼭 초기화합니다.
        pygame.init()
        # pygame.display.set_caption(제목): 게임 창 맨 위 제목 표시줄 글자를 정합니다.
        pygame.display.set_caption(WINDOW_TITLE)

        # pygame.display.set_mode((가로, 세로)): 지정한 크기의 게임 창(Surface)을 생성합니다.
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.renderer = GameRenderer(self.screen)
        # pygame.time.Clock(): 게임이 너무 빠르거나 느리지 않도록 FPS(속도)를 맞춰 주는 시계 객체입니다.
        self.clock = pygame.time.Clock()

        # 게임 오브젝트 생성
        self.snake = Snake()
        self.food = Food()

        # 게임을 다시 시작해도 실행 중 최고 점수는 계속 유지합니다.
        self.high_score = 0
        self.score = 0
        self.paused = False
        self.game_over = False
        self.won = False

        self.reset()

    def reset(self) -> None:
        """새 게임을 시작할 수 있도록 상태를 초기화합니다."""
        self.snake.reset()
        self.score = 0
        self.paused = False
        self.game_over = False
        self.won = False
        self.food.spawn(set(self.snake.body))

    def handle_events(self) -> bool:
        """창 닫기, 키보드 입력 같은 이벤트를 확인합니다.

        Returns:
            게임을 계속 진행하면 True, 종료해야 하면 False
        """
        # pygame.event.get(): 방금 사이에 일어난 모든 이벤트(키 입력, 창 닫기 등) 목록을 가져옵니다.
        for event in pygame.event.get():
            # pygame.QUIT: 창의 X 버튼을 눌러 닫으려 할 때 발생하는 이벤트입니다.
            if event.type == pygame.QUIT:
                return False

            # pygame.KEYDOWN: 키보드의 어떤 키든 '눌렀을 때' 발생하는 이벤트입니다.
            # event.key에는 방금 눌린 키의 번호(예: pygame.K_ESCAPE)가 들어 있습니다.
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                # 게임이 끝난 상태에서는 재시작 키만 받습니다.
                if self.game_over or self.won:
                    if event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                        self.reset()
                    continue

                # 일시정지 / 재개
                if event.key in (pygame.K_p, pygame.K_SPACE):
                    self.paused = not self.paused
                    continue

                # 게임 중에도 R 키로 즉시 재시작
                if event.key == pygame.K_r:
                    self.reset()
                    continue

                # 방향키 또는 WASD를 눌렀으면 뱀의 방향 대기열에 추가
                if event.key in KEY_TO_DIRECTION:
                    self.snake.queue_direction(KEY_TO_DIRECTION[event.key])

        return True

    def update(self) -> None:
        """한 프레임 동안 벌어지는 게임 규칙(이동, 충돌, 점수)을 계산합니다."""
        if self.paused or self.game_over or self.won: #일시정지, 게임오버, 게임 클리어시 계산 하지말고 바로 끝냄
            return

        # 1. 예약된 방향이 있으면 뱀의 진행 방향을 바꿉니다.
        self.snake.apply_next_direction()

        # 2. 다음으로 이동할 머리 위치를 미리 계산합니다.
        next_head = self.snake.next_head()

        # 3. 벽에 부딪혔는지 검사합니다. 부딫히면 게임오버 계산 하지 않고 끝냄
        if self.snake.is_outside_board(next_head):
            self.game_over = True
            return

        # 4. 이번 이동으로 먹이를 먹는지 확인합니다.
        ate_food = next_head == self.food.position

        # 5. 자기 몸통과 부딪혔는지 검사합니다. 자기 몸통과 부딫히면 게임오버 계산하지 않고 끝냄
        if self.snake.will_hit_self(next_head, will_grow=ate_food):
            self.game_over = True
            return

        # 6. 이상이 없으면 실제로 뱀을 한 칸 이동시킵니다.
        self.snake.move(next_head, grow=ate_food)

        # 7. 먹이를 먹었으면 점수를 올리고 새 먹이를 만듭니다.
        if ate_food:
            self.score += 1
            if self.score > self.high_score: #현재 스코어가 최고 스코어보다 높으면 최고 스코어 갱신
                self.high_score = self.score

            # 새 먹이를 놓을 빈 칸이 없으면 게임판을 다 채운 것이므로 승리!
            if not self.food.spawn(set(self.snake.body)):
                self.won = True

    def current_fps(self) -> int:
        """현재 점수에 맞는 게임 속도(FPS)를 계산합니다."""
        bonus_speed = self.score // SPEED_UP_EVERY #증가속도 = 점수 / 4 
        return min(MAX_FPS, BASE_FPS + bonus_speed) #가장 작은 값을 반환(최대속도, 기본속도+증가속도 중) -> 게임속도 계산하되 최대속도 넘지못하도록

    def run(self) -> None:
        """게임의 메인 루프입니다.

        대부분의 게임은 아래 4단계를 끝날 때까지 계속 반복합니다.
        1) 입력 처리(handle_events)
        2) 상태 계산(update)
        3) 화면 그리기(draw_frame)
        4) 속도 맞추기(clock.tick)
        """
        running = True
        while running:
            running = self.handle_events() #창 닫기, 키보드 입력등 뭔가 입력된 이벤트
            self.update() #한프레임의 뱀 이동, 충돌 , 점수 상태 계산
            self.renderer.draw_frame(       # 화면 그리는 함수
                snake=self.snake, #뱀
                food=self.food,   #먹이
                score=self.score, #점수
                high_score=self.high_score, #최고점수
                paused=self.paused, #일시정지 화면
                game_over=self.game_over, #게임 오버 화면
                won=self.won, #게임 클리어시 화면
            )
            # clock.tick(FPS): 1초에 지정한 FPS만큼만 루프가 돌도록 잠깐 기다려 속도를 일정하게 유지합니다.
            self.clock.tick(self.current_fps())

        # pygame.quit(): 사용했던 pygame 자원(창, 폰트 등)을 안전하게 해제합니다.
        pygame.quit()
        # sys.exit(): 파이썬 프로그램 자체를 깔끔하게 종료합니다.
        sys.exit()
