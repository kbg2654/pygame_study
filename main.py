"""스네이크 게임 실행 시작 파일입니다.

프로젝트 파일 구조 (기능별 분리):
- main.py     : 프로그램을 시작하는 입구 (이 파일)
- settings.py : 화면 크기, 속도, 색상, 조작키 등 설정값 모음
- snake.py    : 뱀의 위치, 이동, 방향 전환, 충돌 검사
- food.py     : 먹이(사과) 랜덤 생성
- renderer.py : 점수바, 게임판, 뱀, 먹이, 안내창 화면 그리기
- game.py     : 입력 처리, 게임 규칙 판정, 메인 루프 관리

실행 방법:
    python main.py

게임 방법:
- 빨간 먹이(사과)를 먹으면 점수가 1점 오르고 뱀이 1칸 길어집니다.
- 먹이를 4개 먹을 때마다 이동 속도가 조금씩 빨라집니다.
- 벽이나 자기 몸통에 부딪히면 게임 오버, 게임판을 모두 채우면 승리합니다.

조작키:
- 이동          : 방향키 (↑ ↓ ← →) 또는 W / A / S / D
- 일시정지/재개 : P 또는 Space
- 재시작        : R (게임 오버/승리 화면에서는 Enter, Space도 가능)
- 종료          : Esc (또는 창 닫기 버튼)
"""

# [직접 만든 모듈] 같은 폴더의 game.py에서 게임 전체를 관리하는 SnakeGame 클래스를 가져옵니다.
# 참고: random, sys, collections.deque, pygame 같은 라이브러리는
#       각 역할에 맞는 파일(food.py, snake.py, settings.py, renderer.py, game.py) 안에서 불러와 사용합니다.
from game import SnakeGame


# '-> None'은 이 함수가 따로 돌려주는 값(return)이 없다는 뜻의 타입 힌트입니다.
def main() -> None:
    """게임 객체를 만들고 실행합니다."""
    # SnakeGame(): game.py의 SnakeGame.__init__()을 실행해 게임 창, 뱀, 먹이, 점수를 준비합니다.
    game = SnakeGame()
    # game.run(): 입력 처리 -> 규칙 계산 -> 화면 그리기 -> 속도 맞추기를 반복하는 메인 루프를 시작합니다.
    game.run()


# __name__은 파이썬이 자동으로 넣어 주는 변수입니다.
# - 터미널에서 'python main.py'로 직접 실행하면 __name__ 값이 "__main__"이 됩니다.
# - 다른 파일에서 'import main'으로 불러오면 __name__ 값이 "main"이 되어 자동 실행을 막아 줍니다.
if __name__ == "__main__":
    main()
