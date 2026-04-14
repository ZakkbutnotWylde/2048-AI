import numpy as np
import copy
import constants as c
import logic
import random
from multiprocessing.pool import ThreadPool

pool = ThreadPool(4)
transposition_table = {}

commands = {c.KEY_UP: logic.up,
            c.KEY_DOWN: logic.down,
            c.KEY_LEFT: logic.left,
            c.KEY_RIGHT: logic.right}


def AI_play(matrix, max_depth):
    
    # scores = pool.starmap( score_toplevel_move, [(key, matrix, max_depth) for key in commands.keys()] )

    # max_index = np.argmax(np.array(scores))
    # keys = list(commands.keys())

    # return keys[max_index]

    bestscore=-1000000
    best_key=None
    # best_key = list(commands.keys())[random.randint(0,3)]
    # return best_key
    for key in commands.keys():
        tmp_score = score_toplevel_move(key, matrix, max_depth)
        if tmp_score>bestscore:
            bestscore = tmp_score
            best_key = key

    return best_key


def score_toplevel_move(key, board, max_depth):
    """
    Entry Point to score the first move.
    """
    newboard = commands[key](board)[0]

    if board == newboard:
        return -1000000

    # With many empty tiles calculation of many nodes would take to long and not improve the selected move
    # Less empty tiles allow for a deeper search to find a better move
    if max_depth == -1:
        empty_tiles = sum(sum(np.array(newboard)==0))

        if empty_tiles > 12:
            max_depth = 1
            
        elif empty_tiles > 7:
            max_depth = 2
            
        elif empty_tiles > 4:
            max_depth = 3
            
        elif empty_tiles >= 1:
            max_depth = 4
            
        elif empty_tiles >= 0:
            max_depth = 6
        else:
            max_depth = 2

    score = calculate_chance(newboard, 0, max_depth)
    return score


def calculate_chance(board, curr_depth, max_depth):
    if curr_depth >= max_depth:
        return get_heuristics(board)
  
    possible_boards_2 = []
    possible_boards_4 = []

    for x in range(c.GRID_LEN):
        for y in range(c.GRID_LEN):
            if board[x][y] == 0:
                new_board = copy.deepcopy(board)
                new_board[x][y] = 2
                possible_boards_2.append(new_board)

                new_board = copy.deepcopy(board)
                new_board[x][y] = 4
                possible_boards_4.append(new_board)
    
    total_score = 0
    for possible_board in possible_boards_2:
        total_score = total_score + (c.TWO_LIKELIHOOD * calculate_max(possible_board, curr_depth + 1, max_depth))
    for possible_board in possible_boards_4:
        total_score = total_score + (c.FOUR_LIKELIHOOD * calculate_max(possible_board, curr_depth + 1, max_depth))
    total_score = total_score / (len(possible_boards_2) + len(possible_boards_4))
    return total_score


def calculate_max(board, curr_depth, max_depth):
    if curr_depth >= max_depth:
        return get_heuristics(board)

    best_score = 0
        
    for key in commands.keys():
        successor = commands[key](board)[0]
        if board == successor:
            continue
        score = calculate_chance(successor, curr_depth + 1, max_depth)
        if best_score < score:
            best_score = score

    return best_score


def get_heuristics(board):
    total = 10 * heuristic_empty_tile(board)
    total += 4 * heuristic_corner(board)
    total += 8 * heuristic_empty_and_merge(board)
    total += 18 * monotonicity_heuristic(board)
    total += 4 * closeness_heuristic(board)


    # total = n_empty_tiles(board)
    # total = snake_heurestic(board)
    return total


## Heuristics
def n_empty_tiles(matrix):
    return sum(sum(np.array(matrix) == 0))

def heuristic_empty_tile(matrix: list[list[int]]) -> float:
    """
    Counts how many empty cells are on the board. The more empty cells are next to each other, the higher the score,
    prioritizing bigger empty spaces rather than small air pockets
    """
    score = 0
    for i in range(c.GRID_LEN):
        for x in range(c.GRID_LEN):
            if matrix[i][x] == 0:
                score += get_neighbors_score(matrix, (i, x)) 

    if score == 0:
        return 0
    # dividing the score to make it uniform with scores from other heurestic functions
    return 100 // (144 / max(score, 1))

def get_neighbors_score(matrix: list[list[int]], position: tuple[int, int]) -> int:
    empty_neighbors = 0
    i,x = position
    possible_neighbors = [(i+1, x),(i-1,x), (i, x+1), (i, x-1)]
    for neighbor in possible_neighbors:
        if neighbor[0] >= 0 and neighbor[0] < c.GRID_LEN and neighbor[1] >= 0 and neighbor[1] < c.GRID_LEN:
            if matrix[neighbor[0]][neighbor[1]] == 0:
                empty_neighbors += 1
    return 2 ** empty_neighbors

def heuristic_corner(matrix):
    highest_number = 0
    last_highest_number = 0
    
    highest_number_pos = (-1, -1)
    highest_number_pos_array = []
    
    for x in range(c.GRID_LEN):
        for y in range(c.GRID_LEN):
            number = matrix[x][y]
            number_pos = (x,y)
            if number > highest_number:
                highest_number = number
                # highest_number_pos = number_pos
                
            if number == highest_number:
                if highest_number > last_highest_number:
                   highest_number_pos_array = []
                last_highest_number = highest_number
                highest_number_pos_array.append(number_pos)
    
    score = 0
    scores = []            
    for highest_number_pos in highest_number_pos_array:
        
        
        if (highest_number_pos[0] == 0 or highest_number_pos[0] == 3) and (highest_number_pos[1] == 0 or highest_number_pos[1] == 3): # checks if the highest value is located in the corner of the board
            scores.append(100)
        elif (highest_number_pos[0] != 0 and highest_number_pos[0] != 3) and (highest_number_pos[1] == 0 or highest_number_pos[1] == 3): # checks if the highest value is located on the left or right edges of the board (y axis)
            scores.append(70)
        elif (highest_number_pos[0] == 0 or highest_number_pos[0] == 3) and (highest_number_pos[1] != 0 and highest_number_pos[1] != 3): # checks if the highest value is located on the left or right edges of the board (x axis)
            scores.append(70)
        else: # checks if the highest value is located in the middle of the board
            scores.append(30)
    
    score = max(scores)
    
    return score

def merge_potential(matrix):
    """
    Count the number of possible merges.
    """
    count = 0
    for i in range(c.GRID_LEN):
        for j in range(c.GRID_LEN):
            if matrix[i][j] == 0:
                continue
            if j + 1 < c.GRID_LEN and matrix[i][j] == matrix[i][j + 1]:
                count += 1
            if i + 1 < c.GRID_LEN and matrix[i][j] == matrix[i + 1][j]:
                count += 1
    return count

def heuristic_empty_and_merge(matrix):
    """
    Heuristic = number of empty tiles and merge opportunities.
    """
    empty = n_empty_tiles(matrix) 
    merges = merge_potential(matrix)
    # the amount of empty squares is negligible 
    scaled_merges = 100 // (24 / max(merges, 1))
    return empty + scaled_merges

def monotonicity_heuristic(matrix):
    """
    Reward grids where numbers increase or decrease consistently 
    along rows and columns.
    """
    mat = np.array(matrix)

    score = 0

    # Check rows
    for row in mat:
        # Left to right monotonicity
        inc = sum(row[i] >= row[i+1] for i in range(len(row)-1))
        dec = sum(row[i] <= row[i+1] for i in range(len(row)-1))
        score += max(inc, dec)

    # Check columns
    for col in mat.T:
        inc = sum(col[i] >= col[i+1] for i in range(len(col)-1))
        dec = sum(col[i] <= col[i+1] for i in range(len(col)-1))
        score += max(inc, dec)

    scaled_score = 100 // (24 / max(score, 1))
    return scaled_score

def snake_heurestic(board):
    score = 0
    snake_mult = [[52, 56, 60, 64],[48, 44, 40, 36],[20, 24, 28, 32],[16, 8, 4, 0]]
    for i in range(c.GRID_LEN):
        for x in range(c.GRID_LEN):
            score += snake_mult[i][x] * board[i][x]
    return score

def closeness_heuristic(board):
        score = 0   
        for i in range(4):
            for j in range(4):
                tile = board[i][j]
                if tile == 0:
                    continue
                if j < 3:
                    right = board[i][j + 1]
                    if right > 0 and tile == right:
                        score += 2
                    elif right > 0 and ((tile * 2 == right) or (right * 2 == tile)):
                        score += 1
                if i < 3:
                    down = board[i + 1][j]
                    if down > 0 and tile == down:
                        score += 2
                    elif down > 0 and ((tile * 2 == down) or (down * 2 == tile)):
                        score += 1
        scaled_score = 100 // (48 / max(score, 1))
        return scaled_score