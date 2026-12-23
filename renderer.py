"""게임의 모든 화면 요소(점수바, 보드, 뱀, 먹이, 안내창)를 그리는 파일입니다.

계산 로직(snake.py, food.py, game.py)과 그리기 코드(renderer.py)를 분리해 두면
색상이나 디자인을 바꿀 때 이 파일만 수정하면 됩니다.
"""

# [파이썬 기본 기능] 타입 힌트를 구버전 파이썬에서도 오류 없이 쓰기 위해 사용합니다.
from __future__ import annotations

# [외부 라이브러리] 화면(Surface), 도형 그리기(draw), 글꼴(font) 등을 제공하는 pygame입니다.
import pygame

# [직접 만든 모듈] food.py의 Food 클래스를 타입 힌트용으로 가져옵니다.
from food import Food

# [직접 만든 모듈] settings.py에서 칸 크기, 창 크기, 각종 RGB 색상 상수를 가져옵니다.
from settings import (
    CELL_SIZE,
    COLOR_BG,
    COLOR_BOARD_A,
    COLOR_BOARD_B,
    COLOR_BORDER,
    COLOR_EYE,
    COLOR_FOOD,
    COLOR_FOOD_DARK,
    COLOR_HEAD,
    COLOR_HEADER,
    COLOR_LEAF,
    COLOR_OVERLAY,
    COLOR_SUBTEXT,
    COLOR_TEXT,
    COLOR_BODY,
    COLOR_BODY_DARK,
    GRID_COLS,
    GRID_ROWS,
    HEADER_HEIGHT,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)

# [직접 만든 모듈] snake.py에서 Snake 클래스와 방향/좌표 타입 별칭을 가져옵니다.
from snake import Direction, Position, Snake


class GameRenderer:
    """pygame 화면(Surface) 위에 게임 상태를 그려 주는 클래스입니다."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen

        # pygame.font.SysFont(폰트이름, 크기, bold=굵게여부):
        # 컴퓨터에 설치된 시스템 글꼴을 불러옵니다. 쉼표로 여러 개를 적으면 앞에서부터 찾습니다.
        # 영문 텍스트는 깨지지 않도록 consolas/arial을 우선 사용합니다.
        font_names = "consolas,malgungothic,arial"
        self.font_score = pygame.font.SysFont(font_names, 22, bold=True)
        self.font_hint = pygame.font.SysFont(font_names, 15)
        self.font_title = pygame.font.SysFont(font_names, 44, bold=True)
        self.font_info = pygame.font.SysFont(font_names, 20)

    def draw_frame(
        self,
        snake: Snake,
        food: Food,
        score: int,
        high_score: int,
        paused: bool,
        game_over: bool,
        won: bool,
    ) -> None:
        """한 프레임의 전체 화면을 순서대로 그립니다."""
        # 1. Surface.fill(색상): 이전 프레임을 지우고 화면 전체를 배경색으로 덮습니다.
        self.screen.fill(COLOR_BG)

        # 2. 아래쪽 요소부터 위쪽 요소 순서로 그립니다.
        self._draw_header(score, high_score)
        self._draw_board()
        self._draw_food(food)
        self._draw_snake(snake)

        # 3. 일시정지/승리/게임오버 상태라면 반투명 안내창을 덮습니다.
        if paused:
            self._draw_overlay("PAUSED", COLOR_TEXT, "Press P or Space to resume")
        elif won:
            self._draw_overlay(
                "YOU WIN!",
                COLOR_HEAD,
                f"Final Score: {score}  |  Press R or Enter to play again",
            )
        elif game_over:
            self._draw_overlay(
                "GAME OVER",
                COLOR_FOOD,
                f"Score: {score}  |  Press R or Enter to restart",
            )

        # 4. 메모리에 그려 둔 그림을 실제 모니터 화면에 한 번에 보여 줍니다. (더블 버퍼링)
        pygame.display.flip()

    def _cell_rect(self, cell: Position, margin: int = 0) -> pygame.Rect:
        """격자 좌표 (x, y)를 실제 화면 픽셀 사각형(Rect)으로 바꿉니다.

        margin을 주면 칸 안쪽으로 살짝 작게 그려져서 뱀 몸통 사이에 틈이 생깁니다.
        """
        # pygame.Rect(x, y, 가로, 세로): 위치와 크기를 담은 사각형 정보를 만듭니다.
        x, y = cell
        return pygame.Rect(
            x * CELL_SIZE + margin,
            HEADER_HEIGHT + y * CELL_SIZE + margin,
            CELL_SIZE - margin * 2,
            CELL_SIZE - margin * 2,
        )

    def _draw_header(self, score: int, high_score: int) -> None:
        """화면 맨 위에 현재 점수, 최고 점수, 단축키 안내를 그립니다."""
        # pygame.draw.rect(화면, 색, 사각형): 사각형을 그립니다.
        pygame.draw.rect(self.screen, COLOR_HEADER, (0, 0, WINDOW_WIDTH, HEADER_HEIGHT))
        # pygame.draw.line(화면, 색, 시작점, 끝점, 굵기): 직선을 그립니다.
        pygame.draw.line(
            self.screen,
            COLOR_BORDER,
            (0, HEADER_HEIGHT - 1),
            (WINDOW_WIDTH, HEADER_HEIGHT - 1),
            2,
        )

        # render(글자, 부드럽게 그리기 여부, 색상) -> 글자가 그려진 이미지(Surface)
        score_surf = self.font_score.render(f"SCORE: {score}", True, COLOR_TEXT)
        best_surf = self.font_score.render(f"BEST: {high_score}", True, COLOR_SUBTEXT)
        hint_surf = self.font_hint.render("P: Pause  R: Reset", True, COLOR_SUBTEXT)

        # blit(이미지, (x, y)) -> 화면의 원하는 위치에 이미지를 붙입니다.
        self.screen.blit(score_surf, (16, (HEADER_HEIGHT - score_surf.get_height()) // 2))
        self.screen.blit(
            best_surf,
            (
                WINDOW_WIDTH // 2 - best_surf.get_width() // 2,
                (HEADER_HEIGHT - best_surf.get_height()) // 2,
            ),
        )
        self.screen.blit(
            hint_surf,
            (
                WINDOW_WIDTH - hint_surf.get_width() - 16,
                (HEADER_HEIGHT - hint_surf.get_height()) // 2,
            ),
        )

    def _draw_board(self) -> None:
        """격자 칸을 체크무늬로 번갈아 칠해 위치를 읽기 쉽게 만듭니다."""
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                # (x + y)가 짝수면 A색, 홀수면 B색 -> 체크무늬 완성!
                color = COLOR_BOARD_A if (x + y) % 2 == 0 else COLOR_BOARD_B
                pygame.draw.rect(self.screen, color, self._cell_rect((x, y)))

    def _draw_food(self, food: Food) -> None:
        """먹이(빨간 사과와 작은 잎사귀)를 그립니다."""
        if food.position is None:
            return

        rect = self._cell_rect(food.position, margin=2)
        center = rect.center
        radius = rect.width // 2

        # pygame.draw.circle(화면, 색, 중심좌표, 반지름): 원을 그립니다.
        # 어두운 원을 먼저 그리고, 살짝 안쪽에 밝은 원을 그려 입체감을 줍니다.
        pygame.draw.circle(self.screen, COLOR_FOOD_DARK, center, radius)
        pygame.draw.circle(self.screen, COLOR_FOOD, (center[0] - 1, center[1] - 1), radius - 2)
        # pygame.draw.ellipse(화면, 색, 사각형영역): 사각형 안에 꼭 맞는 타원을 그립니다.
        pygame.draw.ellipse(self.screen, COLOR_LEAF, (center[0], rect.top - 2, 7, 4))

    def _draw_snake(self, snake: Snake) -> None:
        """뱀의 머리와 몸통을 순서대로 그립니다."""
        for index, segment in enumerate(snake.body):
            if index == 0:
                # 맨 앞 칸(머리)은 조금 더 밝고 크게 그리고 눈도 붙입니다.
                rect = self._cell_rect(segment, margin=1)
                pygame.draw.rect(self.screen, COLOR_HEAD, rect, border_radius=6)
                self._draw_eyes(rect, snake.direction)
            else:
                # 몸통은 짝수/홀수 색을 번갈아 칠해 움직임이 잘 보이게 합니다.
                rect = self._cell_rect(segment, margin=2)
                color = COLOR_BODY if index % 2 == 1 else COLOR_BODY_DARK
                pygame.draw.rect(self.screen, color, rect, border_radius=5)

    def _draw_eyes(self, head_rect: pygame.Rect, direction: Direction) -> None:
        """뱀이 바라보는 방향 쪽에 눈 두 개를 그립니다."""
        cx, cy = head_rect.center
        dx, dy = direction

        if dx != 0:
            # 왼쪽/오른쪽으로 이동 중일 때
            eye_x = cx + dx * 4
            eyes = [(eye_x, cy - 4), (eye_x, cy + 4)]
        else:
            # 위/아래로 이동 중일 때
            eye_y = cy + dy * 4
            eyes = [(cx - 4, eye_y), (cx + 4, eye_y)]

        for ex, ey in eyes:
            pygame.draw.circle(self.screen, COLOR_EYE, (ex, ey), 2)

    def _draw_overlay(
        self,
        title: str,
        title_color: tuple[int, int, int],
        subtitle: str,
    ) -> None:
        """게임판 위에 반투명 어두운 배경과 안내 메시지를 띄웁니다."""
        board_height = WINDOW_HEIGHT - HEADER_HEIGHT
        # pygame.Surface((가로, 세로), 옵션): 화면에 붙일 별도의 도화지(이미지)를 만듭니다.
        # pygame.SRCALPHA 옵션을 켜야 투명도(Alpha)가 적용됩니다.
        overlay = pygame.Surface((WINDOW_WIDTH, board_height), pygame.SRCALPHA)
        # 도화지 전체를 반투명 어두운 색으로 채웁니다.
        overlay.fill(COLOR_OVERLAY)
        self.screen.blit(overlay, (0, HEADER_HEIGHT))

        center_y = HEADER_HEIGHT + board_height // 2
        title_surf = self.font_title.render(title, True, title_color)
        sub_surf = self.font_info.render(subtitle, True, COLOR_TEXT)

        self.screen.blit(
            title_surf,
            (WINDOW_WIDTH // 2 - title_surf.get_width() // 2, center_y - title_surf.get_height()),
        )
        self.screen.blit(
            sub_surf,
            (WINDOW_WIDTH // 2 - sub_surf.get_width() // 2, center_y + 12),
        )
