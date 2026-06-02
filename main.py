import random
import flet as ft

BG = ft.Colors.GREY_900
CARD = ft.Colors.GREY_800
BTN = ft.Colors.GREY_700
ACCENT = ft.Colors.TEAL_400
WIN_COLOR = ft.Colors.AMBER_400
X_COLOR = ft.Colors.LIGHT_BLUE_300
O_COLOR = ft.Colors.PINK_300


@ft.component
def Square(value: str, on_click, highlighted: bool = False):
    if value == "O":
        icon = ft.Icon(ft.Icons.CIRCLE_OUTLINED, color=WIN_COLOR if highlighted else O_COLOR, size=28)
    elif value == "X":
        icon = ft.Icon(ft.Icons.CLOSE, color=WIN_COLOR if highlighted else X_COLOR, size=28)
    else:
        icon = ft.Container(width=28, height=28)

    return ft.Button(
        icon,
        width=60,
        height=60,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=0,
            bgcolor=WIN_COLOR if highlighted else BTN,
            overlay_color=ft.Colors.WHITE_10,
        ),
        on_click=on_click,
    )


@ft.component
def Board(x_is_next: bool, squares: list[str], on_play, size: int):
    winner, winning_line = calculate_winner(squares, size)
    is_draw = not winner and all(s != "" for s in squares)

    if winner:
        status = f"Winner: {winner}"
    elif is_draw:
        status = "Draw!"
    else:
        status = f"Next: {'X' if x_is_next else 'O'}"

    def make_handler(i):
        def handle_click(e):
            if squares[i] or winner:
                return
            next_squares = squares[:]
            next_squares[i] = "X" if x_is_next else "O"
            on_play(next_squares)
        return handle_click

    return ft.Column([
        ft.Container(
            ft.Text(status, size=18, weight=ft.FontWeight.BOLD,
                    color=WIN_COLOR if (winner or is_draw) else ft.Colors.WHITE),
            padding=ft.Padding(0, 0, 0, 12),
        ),
        ft.Column([
            ft.Row([
                Square(
                    squares[row * size + col],
                    make_handler(row * size + col),
                    highlighted=winning_line is not None and (row * size + col) in winning_line,
                )
                for col in range(size)
            ], spacing=4)
            for row in range(size)
        ], spacing=4),
    ])


@ft.component
def Game():
    size, set_size = ft.use_state(3)
    # historyはプレイヤーの手とCPUの手を別エントリで管理
    history, set_history = ft.use_state([[""] * 9])
    current_move, set_current_move = ft.use_state(0)
    scores, set_scores = ft.use_state({"X": 0, "O": 0})
    cpu_mode, set_cpu_mode = ft.use_state(False)
    first_is_x, set_first_is_x = ft.use_state(True)

    # current_moveの偶奇でX/O判定（CPUの手も1エントリとして記録するため偶奇は維持される）
    x_is_next = (current_move % 2 == 0) == first_is_x
    current_squares = history[current_move]

    def handle_play(next_squares: list[str]):
        next_history = history[: current_move + 1] + [next_squares]
        new_scores = {**scores}

        w, _ = calculate_winner(next_squares, size)
        if w:
            new_scores[w] += 1
            set_scores(new_scores)
            set_history(next_history)
            set_current_move(len(next_history) - 1)
            return

        # CPUモード: プレイヤーがXを置いた直後(x_is_next==True)にCPUがOを置く
        if cpu_mode and x_is_next:
            empty = [i for i, v in enumerate(next_squares) if not v]
            if empty:
                cpu_squares = next_squares[:]
                cpu_squares[random.choice(empty)] = "O"
                cpu_history = next_history + [cpu_squares]
                w2, _ = calculate_winner(cpu_squares, size)
                if w2:
                    new_scores[w2] += 1
                    set_scores(new_scores)
                set_history(cpu_history)
                set_current_move(len(cpu_history) - 1)
                return

        set_history(next_history)
        set_current_move(len(next_history) - 1)

    def jump_to(move: int):
        set_current_move(move)

    def change_size(new_size: int):
        set_size(new_size)
        set_history([[""] * (new_size * new_size)])
        set_current_move(0)

    def swap_first():
        set_first_is_x(not first_is_x)
        set_history([[""] * (size * size)])
        set_current_move(0)

    def chip(label, active, on_click):
        return ft.TextButton(
            label, on_click=on_click,
            style=ft.ButtonStyle(
                bgcolor=ACCENT if active else BTN,
                color=ft.Colors.BLACK if active else ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=6),
                padding=ft.Padding(12, 6, 12, 6),
            ),
        )

    moves = [
        ft.TextButton(
            ft.Text(f"#{move}" if move > 0 else "Start",
                    color=ACCENT if move == current_move else ft.Colors.WHITE_70, size=12),
            on_click=lambda e, m=move: jump_to(m),
        )
        for move, _ in enumerate(history)
    ]

    first_label = "X が先手" if first_is_x else "O が先手"

    return ft.SafeArea(
        content=ft.Container(
            ft.Column([
                ft.Text("Tic Tac Toe", size=24, weight=ft.FontWeight.BOLD, color=ACCENT),
                ft.Container(
                    ft.Column([
                        ft.Row([
                            ft.Text("Size:", color=ft.Colors.WHITE_70),
                            chip("3x3", size == 3, lambda e: change_size(3)),
                            chip("4x4", size == 4, lambda e: change_size(4)),
                            chip("5x5", size == 5, lambda e: change_size(5)),
                        ], spacing=6),
                        ft.Row([
                            ft.Text("CPU (O):", color=ft.Colors.WHITE_70),
                            ft.Switch(value=cpu_mode, active_color=ACCENT,
                                      on_change=lambda e: set_cpu_mode(bool(e.control.value))),
                            ft.Container(width=16),
                            ft.Text("先手:", color=ft.Colors.WHITE_70),
                            ft.TextButton(
                                first_label,
                                on_click=lambda e: swap_first(),
                                style=ft.ButtonStyle(
                                    bgcolor=BTN,
                                    color=X_COLOR if first_is_x else O_COLOR,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding(12, 6, 12, 6),
                                ),
                            ),
                        ], spacing=6),
                    ], spacing=8),
                    bgcolor=CARD, padding=12, border_radius=10,
                ),
                ft.Container(
                    ft.Row([
                        ft.Text(f"X: {scores['X']}", size=16, weight=ft.FontWeight.BOLD, color=X_COLOR),
                        ft.Container(width=20),
                        ft.Text(f"O: {scores['O']}", size=16, weight=ft.FontWeight.BOLD, color=O_COLOR),
                        ft.Container(width=20),
                        ft.TextButton("Reset", on_click=lambda e: set_scores({"X": 0, "O": 0}),
                                      style=ft.ButtonStyle(color=ft.Colors.WHITE_54)),
                    ]),
                    bgcolor=CARD, padding=ft.Padding(12, 8, 12, 8), border_radius=10,
                ),
                ft.Row([
                    ft.Container(
                        Board(x_is_next, current_squares, handle_play, size),
                        bgcolor=CARD, padding=16, border_radius=12,
                    ),
                    ft.Container(
                        ft.Column(moves, spacing=2, scroll=ft.ScrollMode.AUTO),
                        bgcolor=CARD, padding=8, border_radius=12,
                        width=90, height=size * 64 + 50,
                    ),
                ], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
            ], spacing=12, scroll=ft.ScrollMode.AUTO),
            bgcolor=BG, padding=16, expand=True,
        )
    )


def calculate_winner(squares: list[str], size: int = 3):
    lines = []
    for r in range(size):
        lines.append([r * size + c for c in range(size)])
    for c in range(size):
        lines.append([r * size + c for r in range(size)])
    lines.append([i * size + i for i in range(size)])
    lines.append([i * size + (size - 1 - i) for i in range(size)])
    for line in lines:
        vals = [squares[i] for i in line]
        if vals[0] and all(v == vals[0] for v in vals):
            return vals[0], line
    return None, None


if __name__ == "__main__":
    ft.run(lambda page: page.render(Game))
