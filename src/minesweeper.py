import pygame
import random
from collections import deque

pygame.init()

BOARD_ROWS = 16
BOARD_COLUMNS = 16
CELL_COUNT = BOARD_ROWS * BOARD_COLUMNS

CELL_SIZE = 60
SCREEN_WIDTH = CELL_SIZE * BOARD_COLUMNS
SCREEN_HEIGHT = CELL_SIZE * BOARD_ROWS

GRID_THICKNESS = max(1, CELL_SIZE // 25)

MINE_PERCENT = 15.63
MINE_COUNT = int(CELL_COUNT * (MINE_PERCENT / 100))
MINE = -1

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Minesweeper")

NUMBER_FONT_SIZE = int(CELL_SIZE * 1.1)
number_font = pygame.font.Font("../fonts/LiberationSans-Bold.ttf", NUMBER_FONT_SIZE)
info_font = pygame.font.Font("../fonts/LiberationSans-Bold.ttf", NUMBER_FONT_SIZE // 2)

flag_img = pygame.image.load("../images/flag.png").convert_alpha()
flag_img = pygame.transform.scale(flag_img, (CELL_SIZE, CELL_SIZE))

mine_img = pygame.image.load("../images/mine.png").convert_alpha()
mine_img = pygame.transform.scale(mine_img, (CELL_SIZE, CELL_SIZE))

closed_tile_img = pygame.image.load("../images/closed_tile.png").convert_alpha()
closed_tile_img = pygame.transform.scale(closed_tile_img, (CELL_SIZE, CELL_SIZE))

LOSE_SURFACE = info_font.render("You lost. Press enter to play again.", True, (200, 0, 0))
WIN_SURFACE = info_font.render("You won! Press enter to play again.", True, (0, 180, 0))

NUMBER_COLORS = [
    (0, 0, 255),
    (0, 128, 0),
    (255, 0, 0),
    (0, 0, 128),
    (128, 0, 0),
    (0, 128, 128),
    (0, 0, 0),
    (128, 128, 128)
]

NUMBER_SURFACES = []
for i in range(8):
    color = NUMBER_COLORS[i]
    surface = number_font.render(str(i + 1), True, color)
    NUMBER_SURFACES.append(surface)


def is_valid_tile(tile_row, tile_column):
    row_valid = tile_row >= 0 and tile_row < BOARD_ROWS
    column_valid = tile_column >= 0 and tile_column < BOARD_COLUMNS
    return row_valid and column_valid


def count_mine_neighbors(board, tile_row, tile_column):
    neighbor_mine_count = 0
    for row_offset in (-1, 0, 1):
        for column_offset in (-1, 0, 1):
            
            if row_offset == column_offset == 0:
                continue
            
            neighbor_row = tile_row + row_offset
            neighbor_column = tile_column + column_offset
            
            if is_valid_tile(neighbor_row, neighbor_column):
                if board[neighbor_row][neighbor_column] == MINE:
                    neighbor_mine_count += 1

    return neighbor_mine_count


def create_board(first_click_row, first_click_column):
    board = [[0] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]
    
    first_click_position = first_click_row * BOARD_COLUMNS + first_click_column
    potential_mine_positions = list(range(CELL_COUNT))
    potential_mine_positions.remove(first_click_position)
    
    mine_positions = random.sample(potential_mine_positions, MINE_COUNT)
    
    for mine_position in mine_positions:
        mine_row = mine_position // BOARD_COLUMNS
        mine_column = mine_position % BOARD_COLUMNS
        
        board[mine_row][mine_column] = MINE
        
    for row in range(BOARD_ROWS):
        for column in range(BOARD_COLUMNS):
            
            if board[row][column] == MINE:
                continue
            
            board[row][column] = count_mine_neighbors(board, row, column)
        
    return board


def tile_from_position(screen_x, screen_y):
    tile_row = screen_y // CELL_SIZE
    tile_column = screen_x // CELL_SIZE
    
    tile_row = max(tile_row, 0)
    tile_row = min(tile_row, BOARD_ROWS - 1)
    tile_column = max(tile_column, 0)
    tile_column = min(tile_column, BOARD_COLUMNS - 1)
    
    return tile_row, tile_column


def print_board(board):
    for row in board:
        for value in row:
            print(f"{value:2}", end=" ")
        print()


def flood_fill(board, opened, flags, start_row, start_column):
    
    opened[start_row][start_column] = True
    tiles_revealed = 1
    
    queue = deque()
    queue.append((start_row, start_column))
    
    while queue:
        
        current_row, current_column = queue.popleft()
        
        for row_offset in (-1, 0, 1):
            for column_offset in (-1, 0, 1):
                
                if row_offset == column_offset == 0:
                    continue
   
                neighbor_row = current_row + row_offset
                neighbor_column = current_column + column_offset
                 
                if is_valid_tile(neighbor_row, neighbor_column):
                    
                    if not opened[neighbor_row][neighbor_column]:
                        
                        opened[neighbor_row][neighbor_column] = True
                        flags[neighbor_row][neighbor_column] = False
                        tiles_revealed += 1
                        
                        if board[neighbor_row][neighbor_column] == 0:
                            
                            queue.append((neighbor_row, neighbor_column))

    return tiles_revealed


def draw_grid():
    for i in range(BOARD_ROWS):
        line_y = i * CELL_SIZE
        pygame.draw.line(screen, (80, 80, 80), (0, line_y), (SCREEN_WIDTH, line_y), GRID_THICKNESS)
        
    for i in range(BOARD_COLUMNS):
        line_x = i * CELL_SIZE
        pygame.draw.line(screen, (80, 80, 80), (line_x, 0), (line_x, SCREEN_HEIGHT), GRID_THICKNESS)


def draw_board(board, opened, flags):
    for row in range(BOARD_ROWS):
        for column in range(BOARD_COLUMNS):
            screen_x = column * CELL_SIZE
            screen_y = row * CELL_SIZE
            
            tile_value = board[row][column]
            
            if not opened[row][column]:
                
                if lost and tile_value == MINE:
                    screen.blit(mine_img, (screen_x, screen_y))
                    continue
                
                screen.blit(closed_tile_img, (screen_x, screen_y))
                
                if flags[row][column]:
                    screen.blit(flag_img, (screen_x, screen_y))
                
                continue
            
            if tile_value == MINE:
                pygame.draw.rect(screen, (160, 0, 0), (screen_x, screen_y, CELL_SIZE, CELL_SIZE))
                screen.blit(mine_img, (screen_x, screen_y))
            
            elif tile_value > 0:
                number_surface = NUMBER_SURFACES[tile_value - 1]
                tile_center_x = screen_x + CELL_SIZE // 2
                tile_center_y = screen_y + CELL_SIZE // 2
                text_rect = number_surface.get_rect(center=(tile_center_x, tile_center_y))
                screen.blit(number_surface, text_rect)
                

def draw_info_text(won, lost):
    if won:
        text_rect = WIN_SURFACE.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(WIN_SURFACE, text_rect)
    elif lost:
        text_rect = LOSE_SURFACE.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(LOSE_SURFACE, text_rect)

                
opened = [[False] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]
flags = [[False] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]
board = [[0] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]

revealed_count = 0

won = False
lost = False

clock = pygame.time.Clock()
run = True

while run:
    clock.tick(30)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False 
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if won or lost:
                    won = False
                    lost = False
                    revealed_count = 0
                    flags = [[False] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]
                    opened = [[False] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]
                    board = [[0] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            
            if won or lost:
                continue
            
            mouse_x, mouse_y = event.pos
            tile_row, tile_column = tile_from_position(mouse_x, mouse_y)
            
            if event.button == 1:
                
                if opened[tile_row][tile_column] or flags[tile_row][tile_column]:
                    continue
                
                if revealed_count == 0:
                    board = create_board(tile_row, tile_column)
                
                tile_value = board[tile_row][tile_column]
                
                if tile_value == MINE:
                    opened[tile_row][tile_column] = True
                    lost = True
                    continue
                
                if tile_value == 0:
                    revealed_count += flood_fill(board, opened, flags, tile_row, tile_column)
                else:
                    opened[tile_row][tile_column] = True
                    revealed_count += 1
                    
                if revealed_count == CELL_COUNT - MINE_COUNT:
                    won = True
                
            elif event.button == 3:
                if not opened[tile_row][tile_column]:
                    flags[tile_row][tile_column] = not flags[tile_row][tile_column]
    
    
    screen.fill((210, 210, 210))

    draw_grid()
    draw_board(board, opened, flags)
    draw_info_text(won, lost)
    
    pygame.display.update()       


pygame.quit()
