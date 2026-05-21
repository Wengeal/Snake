"""
- draw_board-strukturen er bevart fra del 2 (iterasjon over ruter, 3 fargekategorier, info_mode-tekst).
- Del 8 i denne fila er kun en liten visuell tilleggseffekt: øyne på slangehodet.
"""


def draw_board(canvas, x1, y1, x2, y2, board, info_mode):
    # Del 2: tegn rutenettet basert på board og info_mode.
    rows = len(board)
    cols = len(board[0])

    # Fra 2D-modell til pikselkoordinater.
    cell_width = (x2 - x1) / cols
    cell_height = (y2 - y1) / rows

    # Del 8: finn hodet (stoerste positive verdi) for å kunne tegne øyne.
    head_value = 0
    for row in range(rows):
        for col in range(cols):
            if board[row][col] > head_value:
                head_value = board[row][col]

    for row in range(rows):
        for col in range(cols):
            value = board[row][col]  # (row, col)-posisjon i datastrukturen.

            # Del 2: tre fargekategorier for tom rute, slange og eple.
            # Del 8: jeg bruker bare litt penere fargenyanser enn minimumsløsningen.
            if value == 0:
                color = 'lightgray'
            elif value > 0:
                color = 'orange'
            else:
                color = 'cyan'

            cx1 = x1 + col * cell_width  # venstre kant
            cy1 = y1 + row * cell_height  # øvre kant
            cx2 = x1 + (col + 1) * cell_width  # høyre kant
            cy2 = y1 + (row + 1) * cell_height  # nedre kant

            # Del 2: hver rute tegnes som et rektangel.
            canvas.create_rectangle(
                cx1,
                cy1,
                cx2,
                cy2,
                fill=color,
                outline='white',
                width=1,
                )

            # Del 8: enkel visuell forbedring med to øyne på slangehodet.
            if value > 0 and value == head_value:
                eye_radius = min(cell_width, cell_height) * 0.10
                eye_y = cy1 + cell_height * 0.22
                left_eye_x = cx1 + cell_width * 0.28
                right_eye_x = cx1 + cell_width * 0.72
                canvas.create_oval(
                    left_eye_x - eye_radius,
                    eye_y - eye_radius,
                    left_eye_x + eye_radius,
                    eye_y + eye_radius,
                    fill='black',
                    outline='black'
                )
                canvas.create_oval(
                    right_eye_x - eye_radius,
                    eye_y - eye_radius,
                    right_eye_x + eye_radius,
                    eye_y + eye_radius,
                    fill='black',
                    outline='black'
                )

            if info_mode:
                # Del 2: skriv posisjon og verdi i hver rute i informasjonsmodus.
                canvas.create_text(
                    (cx1 + cx2) / 2,
                    (cy1 + cy2) / 2,
                    text=f'({row}, {col})\n{value}'
                )





if __name__ == '__main__':
    from uib_inf100_graphics.simple import canvas, display

    test_board = [
        [1, 2, 3, 0, 5, 4, -1, -1, 1, 2, 3],
        [0, 4, 0, 7, 0, 3, -1, 0, 0, 4, 0],
        [0, 5, 0, 8, 1, 2, -1, -1, 0, 5, 0],
        [0, 6, 0, 9, 0, 0, 0, -1, 0, 6, 0],
        [0, 7, 0, 10, 11, 12, -1, -1, 0, 7, 0],
    ]

    draw_board(canvas, 25, 80, 375, 320, test_board, True)
    display(canvas)
    