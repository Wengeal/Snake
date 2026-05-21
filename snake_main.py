import random
from snake_view import draw_board


# Sensor-notat:
# - Del 0-7 er bevart som grunnlogikk (state, snake_size, head_pos, move_snake, is_legal_move, timer).
# - Del 8 er lagt oppå som tillegg (meny, vanskelighetsvalg, pause, restart, jevnere input).
# - Den eneste bevisste flyt-endringen i oppstart er velkomstskjermen (show_menu=True).

# Del 8: motsatte retninger brukes for å filtrere ugyldige raske vendinger.
OPPOSITE = {
    'north': 'south',
    'south': 'north',
    'west': 'east',
    'east': 'west',
}


# Del 0-7: hovedfunksjoner:

def app_started(app):
    # Modellen.
    # Denne funksjonen kalles én gang ved programmets oppstart.
    # Her skal vi __opprette__ variabler i som behøves i app.
    app.state = 'active'
    app.snake_size = 3
    app.head_pos = (3, 4)
    app.direction = 'east'
    app.info_mode = True
    app.timer_delay = 200
    app.board = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, -1, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 2, 3, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]

    # Del 8: ekstra funksjonalitet.
    app.show_menu = True
    app.is_paused = False
    app.pending_directions = []
    app.steps = 0
    # Del 8: tre nivåer med ulik brettstørrelse og fart (timer_delay).
    app.difficulties = [
        {'label': 'Easy', 'rows': 12, 'cols': 16, 'timer_delay': 220},
        {'label': 'Normal', 'rows': 16, 'cols': 22, 'timer_delay': 150},
        {'label': 'Hard', 'rows': 20, 'cols': 28, 'timer_delay': 100},
    ]
    app.menu_index = 1
    app.current_difficulty = app.difficulties[app.menu_index]


def timer_fired(app):
    # En kontroller.
    # Denne funksjonen kalles ca 10 ganger per sekund som standard.
    # Funksjonen kan __endre på__ eksisterende variabler i app.
    # Del 8: ingen automatisk bevegelse i meny eller mens spillet er pauset.
    if app.show_menu or app.is_paused:
        return

    if (not app.info_mode) and app.state == 'active':
        move_snake(app)


def key_pressed(app, event):
    # En kontroller.
    # Denne funksjonen kalles hver gang brukeren trykker på tastaturet.
    # Funksjonen kan __endre på__ eksisterende variabler i app.
    if event.key == 'i':
        app.info_mode = not app.info_mode
        return

    # Del 8: velkomstskjerm.
    if app.show_menu:
        if event.key == 'Up':
            app.menu_index = (app.menu_index - 1) % len(app.difficulties)
        elif event.key == 'Down':
            app.menu_index = (app.menu_index + 1) % len(app.difficulties)
        elif event.key in ('Enter', 'Return', 'Space'):
            start_new_game(app, app.difficulties[app.menu_index])
        return

    if app.state == 'active':
        # Del 8: pause som ekstra funksjon.
        if event.key == 'p':
            app.is_paused = not app.is_paused
            return

        if event.key == 'Up':
            enqueue_direction(app, 'north')
        elif event.key == 'Down':
            enqueue_direction(app, 'south')
        elif event.key == 'Left':
            enqueue_direction(app, 'west')
        elif event.key == 'Right':
            enqueue_direction(app, 'east')

        # Del 4: ta ett steg per mellomromstast.
        if event.key == 'Space' and app.info_mode:
            move_snake(app)

    elif app.state == 'gameover':
        # Del 8: replay-flyt via meny etter game over.
        if event.key in ('Enter', 'Return'):
            app.show_menu = True
            app.is_paused = False


def redraw_all(app, canvas):
    # Visningen.
    # Denne funksjonen tegner vinduet. Funksjonen kalles hver gang
    # modellen har endret seg, eller vinduet har forandret størrelse.
    # Funksjonen kan __lese__ variabler fra app, men har ikke lov til
    # å endre på dem.
    # Del 8: meny tegnes før selve spillet starter.
    if app.show_menu:
        draw_menu_screen(app, canvas)
        return

    if app.state == 'active':
        draw_board(
            canvas,
            25,
            25,
            app.width - 25,
            app.height - 25,
            app.board,
            app.info_mode,
        )

        if app.info_mode:
            canvas.create_text(
                app.width / 2,
                12,
                text=f'{app.head_pos=} {app.snake_size=} {app.direction=} {app.state=}',
                font='Arial 10 bold'
            )

        if app.is_paused:
            canvas.create_text(
                app.width / 2,
                app.height / 2,
                text='Pause',
                font='Arial 28 bold'
            )

    elif app.state == 'gameover':
        canvas.create_text(
            app.width / 2,
            app.height / 2 - 10,
            text='Game Over',
            font='Arial 28 bold'
        )
        canvas.create_text(
            app.width / 2,
            app.height / 2 + 20,
            text='Trykk Enter for å gå tilbake til menyen',
            font='Arial 12'
        )


def move_snake(app):
    # Del 4b + 5 + 6: oppdater head_pos, sjekk eple, flytt kroppen.
    # Del 8: bruk evt. neste retning i kø (rask input-håndtering).
    if app.pending_directions:
        app.direction = app.pending_directions.pop(0)

    next_head_pos = get_next_head_position(app.head_pos, app.direction)

    if not is_legal_move(next_head_pos, app.board):
        app.state = 'gameover'
        app.is_paused = False
        return

    app.head_pos = next_head_pos
    row, col = app.head_pos
    app.steps += 1

    if app.board[row][col] == -1:
        app.snake_size += 1
        add_apple_at_random_location(app.board)
    else:
        subtract_one_from_all_positives(app.board)

    app.board[row][col] = app.snake_size


def get_next_head_position(head_pos, direction):
    row, col = head_pos

    if direction == 'north':
        row -= 1
    elif direction == 'south':
        row += 1
    elif direction == 'west':
        col -= 1
    elif direction == 'east':
        col += 1

    return (row, col)


def subtract_one_from_all_positives(grid):
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] > 0:
                grid[row][col] -= 1


def add_apple_at_random_location(grid):
    empty_positions = []
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] == 0:
                empty_positions.append((row, col))

    if not empty_positions:
        return

    row, col = random.choice(empty_positions)
    grid[row][col] = -1


def is_legal_move(pos, board):
    row, col = pos

    if 0 <= row < len(board) and 0 <= col < len(board[0]):
        return board[row][col] <= 0

    return False



# Del 8: ekstra hjelpefunksjoner

def create_empty_board(rows, cols):
    return [[0 for _ in range(cols)] for _ in range(rows)]


def start_new_game(app, difficulty):
    rows = difficulty['rows']
    cols = difficulty['cols']

    app.board = create_empty_board(rows, cols)
    app.current_difficulty = difficulty
    # Del 8: valgt vanskelighetsgrad styrer spillhastighet.
    app.timer_delay = difficulty['timer_delay']

    app.state = 'active'
    app.show_menu = False
    app.is_paused = False
    app.info_mode = False
    app.direction = 'east'
    app.pending_directions = []
    app.snake_size = 3
    app.steps = 0

    center_row = rows // 2
    center_col = cols // 2
    app.head_pos = (center_row, center_col)

    app.board[center_row][center_col - 2] = 1
    app.board[center_row][center_col - 1] = 2
    app.board[center_row][center_col] = 3

    add_apple_at_random_location(app.board)


def enqueue_direction(app, new_direction):
    reference_direction = app.direction
    if app.pending_directions:
        reference_direction = app.pending_directions[-1]

    # Del 8: unngå duplikater og direkte 180-graders vending.
    if new_direction == reference_direction:
        return
    if OPPOSITE[new_direction] == reference_direction:
        return

    # Del 8: kort input-kø gir jevnere styring ved raske tastetrykk.
    app.pending_directions.append(new_direction)
    if len(app.pending_directions) > 3:
        app.pending_directions.pop(0)


def draw_menu_screen(app, canvas):
    # Del 8: rosa bakgrunn for startskjermen.
    canvas.create_rectangle(0, 0, app.width, app.height, fill='#ffd6e7', width=0)

    canvas.create_text(
        app.width / 2,
        70,
        text='SNAKE',
        fill='black',
        font='Arial 32 bold'
    )

    canvas.create_text(
        app.width / 2,
        110,
        text='Velg vanskelighetsgrad med piltastene og start med Enter',
        font='Arial 12'
    )

    top = 170
    # Del 8: menyvalg med piltaster (visuell markering med >).
    for index, difficulty in enumerate(app.difficulties):
        prefix = '>' if index == app.menu_index else ' '
        canvas.create_text(
            app.width / 2,
            top + index * 30,
            text=f'{prefix} {difficulty["label"]}: {difficulty["rows"]}x{difficulty["cols"]}',
            font='Arial 16 bold' if index == app.menu_index else 'Arial 16'
        )

    # Del 8: enkel ramme rundt kontroll-teksten nederst.
    box_margin = 20
    box_top = app.height - 72
    box_bottom = app.height - 12
    canvas.create_rectangle(
        box_margin,
        box_top,
        app.width - box_margin,
        box_bottom,
        fill='#ffeaf3',
        outline='#b54f7a',
        width=2,
    )

    canvas.create_text(
        app.width / 2,
        app.height - 38,
        text='Kontroller: Piltaster for styring, trykk p for pause og p igjen for play, Trykk i for info, Trykk Enter etter game over for ny spillrunde.',
        width=app.width - 60,
        font='Arial 11'
    )


if __name__ == '__main__':
    from uib_inf100_graphics.event_app import run_app
    run_app(width=500, height=400, title='Snake')
