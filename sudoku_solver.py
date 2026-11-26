from itertools import combinations
import random

sudoku_board = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

# check if a number is valid
def is_valid(board, rowNum, colNum, value):
    #check if value in row
    if value in board[rowNum]:
        return False
    #check if value in column
    for i in range(9):
        if board[i][colNum] == value:
            return False
    #check if value in row
    for i in range(rowNum // 3 * 3, rowNum // 3 * 3+ 3):
        for j in range(colNum // 3 * 3, colNum // 3 * 3+ 3):
            if board[i][j] == value:
                return False
    return True


def check(board):
    #check if sudoku_board is correct, so all cells have one value, and every value is valid
    if check_rows(board) == False:
        return False
    if check_cols(board) == False:
        return False
    if check_boxes(board) == False:
        return False
    return True
    #eventually locate the errors

def check_rows(board):
    for i in range(9):
        nums = set()
        for j in range(9):
            if board[i][j] == 0:
                return False
            else:
                nums.add(board[i][j])
        if len(nums) != 9:
            return False
    return True;       
    

def check_cols(board):
    for j in range(9):
        nums = set()
        for i in range(9):
            if board[i][j] == 0:
                return False
            else:
                nums.add(board[i][j])
        if len(nums) != 9:
            return False
    return True


def check_boxes(board):
    for box in range(9):
        nums = set()
        for row in range(box // 3 * 3, box // 3 * 3 + 3):
            for col in range(box % 3 * 3, box % 3 * 3 + 3):
                if board[row][col] == 0:
                    return False
                else:
                    nums.add(board[row][col])
        if len(nums) != 9:
            return False
    return True


def solve(board):
    candidates = {} #python dictionaries are like a Java HashMap
    #candidates[(0,0)] = {1, 3 , 7} #key is (0,0), a cell location. Set its value equal to a HashSet (just Set in python) of candidate values

    #populate candidates with starting values
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                candidates[(i,j)] = {1,2,3,4,5,6,7,8,9}
                #remove originally present candidates
                candidates = update_candidates_cell(board, candidates, i, j)

    steps = list() #contains list of cells solved: [[list of cells], value_placed (0 if none), strategy, [[row, col, candidates discarded],...] (list of cells and their updated candidates)]
    new_board = [row[:] for row in board]
    new_board, candidates = updateBoard(new_board, candidates, steps)
    #always returns (board, steps, solved); on failure board/steps hold the partial progress
    return new_board, steps, check(new_board)

#updates candidates for a particular cell.
def update_candidates_cell(board, candidates, i, j):
    if (i, j) in candidates:
        candidates[(i,j)] = candidates[(i,j)] - get_row_candidates(board, i)
        candidates[(i,j)] = candidates[(i,j)] - get_col_candidates(board, j)
        candidates[(i,j)] = candidates[(i,j)] - get_box_candidates(board, i, j)
    return candidates

def get_row_candidates(board, i):
    row_candidates = set()
    for j in range(9):
        if board[i][j] != 0:
            row_candidates.add(board[i][j])
    return row_candidates

def get_col_candidates(board, j):
    col_candidates = set()
    for i in range(9):
        if board[i][j] != 0:
            col_candidates.add(board[i][j])
    return col_candidates

def get_box_candidates(board, i, j):
    box_candidates = set()
    for row in range(i // 3 * 3, i // 3 * 3 + 3):
        for col in range(j // 3 * 3, j // 3 * 3 + 3):
            if board[row][col] != 0:
                box_candidates.add(board[row][col])
    return box_candidates

#helper method for solve(board)
def updateBoard(board, candidates, steps):
    #copying board and candidates so I don't change the parameters and can compare new with old in solve(board)
    new_board = [row[:] for row in board]
    new_candidates = {key: set(value) for key, value in candidates.items()}

    #strategies ordered simple -> complex. After any strategy makes progress, restart from the simplest.
    strategies = [naked_singles, hidden_singles, naked_pairs, hidden_pairs, pointing_pairs,
                  naked_triples, hidden_triples, box_line_reduction, x_wing, skyscraper, simple_coloring, swordfish, jellyfish, xy_wing, xyz_wing]

    #placing a value deletes a key and eliminating only shrinks sets, so this changes iff progress was made
    def progress_marker():
        return (len(new_candidates), sum(len(v) for v in new_candidates.values()))

    progress = True
    while progress:
        progress = False
        for strategy in strategies:
            marker = progress_marker()
            new_board, new_candidates = strategy(new_board, new_candidates, steps)
            if progress_marker() != marker:
                progress = True
                break
    return new_board, new_candidates
        
def get_discards(candidates, cells_to_check, values_to_remove):
    discarded = []
    for (r, c) in cells_to_check:
        if (r, c) in candidates:
            for v in values_to_remove:
                if v in candidates[(r, c)]:
                    discarded.append([r, c, v])
    return discarded

#solves for naked singles in place, which is okay becuase I put new_board and new_candidates in as parameters
def naked_singles(board, candidates, steps):
    for i in range(9):
        for j in range(9):
            #identify candidate sets with only 1 value
            if board[i][j] == 0:
                if len(candidates[(i,j)]) == 1:
                    #remove value and set as board value
                    value = next(iter(candidates[(i,j)]))
                    board[i][j] = value
                    del candidates[(i,j)]
                    cells_to_check = (
                        [(i, col) for col in range(9) if col != j and (i, col) in candidates] +
                        [(row, j) for row in range(9) if row != i and (row, j) in candidates] +
                        [(r, c) for r in range(i // 3 * 3, i // 3 * 3 + 3)
                                for c in range(j // 3 * 3, j // 3 * 3 + 3)
                                if (r, c) != (i, j) and (r, c) in candidates]
                    )
                    discarded = get_discards(candidates, cells_to_check, {value})
                    steps.append([[[i, j]], value, "naked single", discarded])
                    #now update candidates around
                    candidates = update_candidates_around_one(board, candidates, i, j, board[i][j])
    return board, candidates

def hidden_singles(board, candidates, steps):
    #will have to check separately for rows, cols, and boxes
    #making a new dict where the candidate values are the keys
    nums = {} #candidate -> frequency

    #check rows
    for row in range(9):
        #adding keys 1-9
        for num in range(1,10):
            nums[num] = set()
        for col in range(9):
            if (row, col) in candidates:
                for i in candidates[(row, col)]:
                    nums[i].add((row, col))
        for num in range(1, 10):
            if len(nums[num]) == 1:
                (i, j) = next(iter(nums[num]))
                cells_to_check = (
                    [(i, c) for c in range(9) if c != j and (i, c) in candidates] +
                    [(r, j) for r in range(9) if r != i and (r, j) in candidates] +
                    [(r, c) for r in range(i // 3 * 3, i // 3 * 3 + 3)
                             for c in range(j // 3 * 3, j // 3 * 3 + 3)
                             if (r, c) != (i, j) and (r, c) in candidates]
                )
                discarded = get_discards(candidates, cells_to_check, {num})
                steps.append([[[i, j]], num, "hidden single", discarded])
                board[i][j] = num
                del candidates[(i, j)]
                candidates = update_candidates_around_one(board, candidates, i, j, num)

    # check cols
    for col in range(9):
        for num in range(1, 10):
            nums[num] = set()
        for row in range(9):
            if (row, col) in candidates:
                for i in candidates[(row, col)]:
                    nums[i].add((row, col))
        for num in range(1, 10):
            if len(nums[num]) == 1:
                (i, j) = next(iter(nums[num]))
                cells_to_check = (
                    [(i, c) for c in range(9) if c != j and (i, c) in candidates] +
                    [(r, j) for r in range(9) if r != i and (r, j) in candidates] +
                    [(r, c) for r in range(i // 3 * 3, i // 3 * 3 + 3)
                             for c in range(j // 3 * 3, j // 3 * 3 + 3)
                             if (r, c) != (i, j) and (r, c) in candidates]
                )
                discarded = get_discards(candidates, cells_to_check, {num})
                steps.append([[[i, j]], num, "hidden single", discarded])
                board[i][j] = num
                del candidates[(i, j)]
                candidates = update_candidates_around_one(board, candidates, i, j, num)

    #check boxes
    # 0 1 2
    # 3 4 5
    # 6 7 8
    for box in range(9):
        #adding keys 1-9
        for num in range(1,10):
            nums[num] = set()
        for row in range(box // 3 * 3, box // 3 * 3 + 3):
            for col in range((box % 3) * 3, (box % 3) * 3 + 3):
                if (row, col) in candidates:
                    for i in candidates[(row, col)]:
                        nums[i].add((row, col))
        for num in range(1, 10):
            if len(nums[num]) == 1:
                (i, j) = next(iter(nums[num]))
                cells_to_check = (
                    [(i, col) for col in range(9) if col != j and (i, col) in candidates] +
                    [(row, j) for row in range(9) if row != i and (row, j) in candidates] +
                    [(r, c) for r in range(i // 3 * 3, i // 3 * 3 + 3)
                             for c in range(j // 3 * 3, j // 3 * 3 + 3)
                             if (r, c) != (i, j) and (r, c) in candidates]
                )
                discarded = get_discards(candidates, cells_to_check, {num})
                steps.append([[[i, j]], num, "hidden single", discarded])
                board[i][j] = num
                del candidates[(i, j)]
                candidates = update_candidates_around_one(board, candidates, i, j, num)
    return board, candidates

def naked_pairs(board, candidates, steps):
    #create a set called keys with tuples of candidates
    #only add boxes with two candidates
    #see if any keys in keys have exactly 2 boxes
    #must check every row, column, and box
    #check rows
    for row in range(9):
        keys = {} #candidate -> location
        for col in range(9):
            #adding all cells with two candidates into dict keys
            if (row, col) in candidates:
                if len(candidates[(row,col)]) == 2:
                    key = frozenset(candidates[(row, col)])
                    if key in keys:
                            keys[key].append((row, col))
                    else:
                        keys[key] = [(row, col)]
        for key, cells in keys.items():
            #seeing if there are two cells with the same two candidates
            if len(cells) == 2:
                cell_one, cell_two = cells
                p, q = key
                cells_to_check = [(row, col) for col in range(9) 
                    if col != cell_one[1] and col != cell_two[1]
                    and (row, col) in candidates]
                discarded = get_discards(candidates, cells_to_check, {p, q})
                if discarded:
                    steps.append([
                        [[cell_one[0], cell_one[1]], [cell_two[0], cell_two[1]]],
                        0,
                        "naked pair",
                        discarded
                    ])
                candidates = update_candidates_around_two_in_a_row(board, candidates, row, cell_one[1], cell_two[1], p, q)
    #check columns
    for col in range(9):
        keys = {} #candidate -> location
        for row in range(9):
            #adding all cells with two candidates into dict keys
            if (row, col) in candidates:
                if len(candidates[(row, col)]) == 2:
                    key = frozenset(candidates[(row, col)])
                    if key in keys:
                            keys[key].append((row, col))
                    else:
                        keys[key] = [(row, col)]
        for key, cells in keys.items():
            #seeing if there are two cells with the same two candidates
            if len(cells) == 2:
                cell_one, cell_two = cells
                p, q = key
                cells_to_check = [(row, col) for row in range(9) 
                    if row != cell_one[0] and row != cell_two[0]
                    and (row, col) in candidates]
                discarded = get_discards(candidates, cells_to_check, {p, q})
                if discarded:
                    steps.append([
                        [[cell_one[0], cell_one[1]], [cell_two[0], cell_two[1]]],
                        0,
                        "naked pair",
                        discarded
                    ])
                candidates = update_candidates_around_two_in_a_col(board, candidates, cell_one[0], cell_two[0], col, p, q)       
    #check boxes
    for box in range (9):
        keys = {}
        for row in range(box // 3 * 3, box // 3 * 3+ 3):
            for col in range(box % 3 * 3, box % 3 * 3+ 3):
            #adding all cells with two candidates into dict keys
                if (row, col) in candidates:
                    if len(candidates[(row, col)]) == 2:
                        key = frozenset(candidates[(row, col)])
                        if key in keys:
                            keys[key].append((row, col))
                        else:
                            keys[key] = [(row, col)]
        for key, cells in keys.items():
            #seeing if there are two cells with the same two candidates
            if len(cells) == 2:
                cell_one, cell_two = cells
                p, q = key
                box_row_start = cell_one[0] // 3 * 3
                box_col_start = cell_one[1] // 3 * 3
                cells_to_check = [(r,c) for r in range(box_row_start, box_row_start + 3)
                    for c in range(box_col_start, box_col_start + 3)
                    if (r,c) != cell_one and (r,c) != cell_two and ((r, c) in candidates)
                ]
                discarded = get_discards(candidates, cells_to_check, {p, q})
                if discarded:
                    steps.append([
                        [[cell_one[0], cell_one[1]], [cell_two[0], cell_two[1]]],
                        0,
                        "naked pair",
                        discarded
                    ])
                candidates = update_candidates_around_two_in_a_box(board, candidates, cell_one[0], cell_two[0], cell_one[1], cell_two[1], p, q)       
    return board, candidates

def hidden_pairs(board, candidates, steps):
    #if nothing else can be two candidates except in two cells
    #add all potential candidates to a dict and count times they appear so candidate:frequency
    #then locate the two cells with the two candidates if possible
    #rows
    for row in range(9):
        candidate_cells = {}  # candidate -> list of cells it appears in
        for col in range(9):
            if (row, col) in candidates:
                for candidate in candidates[(row,col)]:
                    if candidate in candidate_cells:
                        candidate_cells[candidate].append((row, col))
                    else:
                        candidate_cells[candidate] = [(row,col)]
        twice = {candidate: cells for candidate, cells in candidate_cells.items() if len(cells) == 2}
        #make a dictionary candidate -> cells if the length of the candidate locations is 2
        #candidate_cells.items() returns a tuple (candidate, list of cells)
        for cand_1 in twice:
            for cand_2 in twice:
                if cand_1 < cand_2: #avoid duplicates
                    if twice[cand_1] == twice[cand_2]: #since the order of the location tuples will be the same
                    #update candidates
                        cell_one, cell_two = twice[cand_1]
                        discarded = get_discards(candidates, [cell_one, cell_two], (candidates[cell_one] | candidates[cell_two]) - {cand_1, cand_2})
                        if discarded:
                            steps.append([[[cell_one[0], cell_one[1]], [cell_two[0], cell_two[1]]], 0, "hidden pair", discarded])
                        candidates[cell_one] = {cand_1, cand_2}
                        candidates[cell_two] = {cand_1, cand_2}
                        candidates = update_candidates_around_two_in_a_row(board, candidates, row, cell_one[1], cell_two[1], cand_1, cand_2)

    #columns
    for col in range(9):
        candidate_cells = {}  # candidate -> list of cells it appears in
        for row in range(9):
            if (row, col) in candidates:
                for candidate in candidates[(row,col)]:
                    if candidate in candidate_cells:
                        candidate_cells[candidate].append((row, col))
                    else:
                        candidate_cells[candidate] = [(row,col)]
        twice = {candidate: cells for candidate, cells in candidate_cells.items() if len(cells) == 2}
        #make a dictionary candidate -> cells if the length of the candidate locations is 2
        #candidate_cells.items() returns a tuple (candidate, list of cells)
        for cand_1 in twice:
            for cand_2 in twice:
                if cand_1 < cand_2: #avoid duplicates
                    if twice[cand_1] == twice[cand_2]: #since the order of the location tuples will be the same
                    #update candidates
                        cell_one, cell_two = twice[cand_1]
                        discarded = get_discards(candidates, [cell_one, cell_two], (candidates[cell_one] | candidates[cell_two]) - {cand_1, cand_2})
                        if discarded:
                            steps.append([[[cell_one[0], cell_one[1]], [cell_two[0], cell_two[1]]], 0, "hidden pair", discarded])
                        candidates[cell_one] = {cand_1, cand_2}
                        candidates[cell_two] = {cand_1, cand_2}
                        candidates = update_candidates_around_two_in_a_col(board, candidates, cell_one[0], cell_two[0], col, cand_1, cand_2)
    #boxes
    for box in range(9):
        candidate_cells = {}  # candidate -> list of cells it appears in
        for row in range(box // 3 * 3, box // 3 * 3 + 3):
            for col in range(box % 3 * 3, box % 3 * 3 + 3):
                if (row, col) in candidates:
                    for candidate in candidates[(row,col)]:
                        if candidate in candidate_cells:
                            candidate_cells[candidate].append((row, col))
                        else:
                            candidate_cells[candidate] = [(row,col)]
        twice = {candidate: cells for candidate, cells in candidate_cells.items() if len(cells) == 2}
        #make a dictionary candidate -> cells if the length of the candidate locations is 2
        #candidate_cells.items() returns a tuple (candidate, list of cells)
        for cand_1 in twice:
            for cand_2 in twice:
                if cand_1 < cand_2: #avoid duplicates
                    if twice[cand_1] == twice[cand_2]: #since the order of the location tuples will be the same
                    #update candidates
                        cell_one, cell_two = twice[cand_1]
                        discarded = get_discards(candidates, [cell_one, cell_two], (candidates[cell_one] | candidates[cell_two]) - {cand_1, cand_2})
                        if discarded:
                            steps.append([[[cell_one[0], cell_one[1]], [cell_two[0], cell_two[1]]], 0, "hidden pair", discarded])
                        candidates[cell_one] = {cand_1, cand_2}
                        candidates[cell_two] = {cand_1, cand_2}
                        candidates = update_candidates_around_two_in_a_box(board, candidates, cell_one[0], cell_two[0], cell_one[1], cell_two[1], cand_1, cand_2)
    return board, candidates

#pointing pairs: if a candidate IN A BOX only appears in ONE row or col IN THAT BOX, it can be eliminated from that row/col outside of the box
def pointing_pairs(board, candidates, steps):
    for box in range(9):
        candidate_cells = {}  # candidate -> list of cells it appears in
        for row in range(box // 3 * 3, box // 3 * 3 + 3):
            for col in range(box % 3 * 3, box % 3 * 3 + 3):
                if (row, col) in candidates:
                    for candidate in candidates[(row,col)]:
                        if candidate in candidate_cells:
                            candidate_cells[candidate].append((row, col))
                        else:
                            candidate_cells[candidate] = [(row,col)]
        for candidate in candidate_cells:
            cells = candidate_cells[candidate]
            if len(cells) <= 3:  # only 2 or 3 cells can form a pointing pair
                rows = list()
                cols = list()
                for i in range(len(cells)):
                    rows.append(cells[i][0])
                    cols.append(cells[i][1])
                r, c = rows[0], cols[0]
                same_row = all(x == r for x in rows)
                same_col = all(x == c for x in cols)
                if same_row == True:
                    cells_to_check = [(r, j) for j in range(9)
                        if (j < box % 3 * 3 or j >= box % 3 * 3 + 3)
                        and (r, j) in candidates]
                    discarded = get_discards(candidates, cells_to_check, {candidate})
                    if discarded:
                        steps.append([[list(cell) for cell in cells], 0, "pointing pair", discarded])
                    for (r2, j) in cells_to_check:
                        candidates[(r2, j)].discard(candidate)
                if same_col == True:
                    cells_to_check = [(i, c) for i in range(9)
                        if (i < box // 3 * 3 or i >= box // 3 * 3 + 3)
                        and (i, c) in candidates]
                    discarded = get_discards(candidates, cells_to_check, {candidate})
                    if discarded:
                        steps.append([[list(cell) for cell in cells], 0, "pointing pair", discarded])
                    for (i, c2) in cells_to_check:
                        candidates[(i, c2)].discard(candidate)
    return board, candidates

def naked_triples(board, candidates, steps):
    #rows
    for row in range(9):
        potential_cells = [(row, col) for col in range(9) if (row, col) in candidates and len(candidates[(row,col)]) <= 3]
        for (c1, c2, c3) in combinations(potential_cells, 3):
            union = candidates[c1] | candidates[c2] | candidates[c3]
            if len(union) == 3:
                val_one, val_two, val_three = union
                cells_to_check = [(row, col) for col in range(9)
                    if (row, col) in candidates
                    and (row, col) not in (c1, c2, c3)]
                discarded = get_discards(candidates, cells_to_check, union)
                if discarded:
                    steps.append([[list(c1), list(c2), list(c3)], 0, "naked triple", discarded])
                candidates = update_candidates_around_three_in_a_row(board, candidates, row, c1[1], c2[1], c3[1], val_one, val_two, val_three)
    #columns
    for col in range(9):
        potential_cells = [(row, col) for row in range(9) if (row, col) in candidates and len(candidates[(row,col)]) <= 3]
        for (c1, c2, c3) in combinations(potential_cells, 3):
            union = candidates[c1] | candidates[c2] | candidates[c3]
            if len(union) == 3:
                val_one, val_two, val_three = union       
                cells_to_check = [(row, col) for row in range(9)
                    if (row, col) in candidates
                    and (row, col) not in (c1, c2, c3)]
                discarded = get_discards(candidates, cells_to_check, union)
                if discarded:
                    steps.append([[list(c1), list(c2), list(c3)], 0, "naked triple", discarded])
                candidates = update_candidates_around_three_in_a_col(board, candidates, c1[0], c2[0], c3[0], col, val_one, val_two, val_three)
    #boxes
    for box in range(9):
        potential_cells = [(row, col) for row in range(box // 3 * 3, box // 3 * 3 + 3) for col in range (box % 3 * 3, box % 3 * 3 + 3) if (row, col) in candidates and len(candidates[(row,col)]) <= 3]
        for (c1, c2, c3) in combinations(potential_cells, 3):
            union = candidates[c1] | candidates[c2] | candidates[c3]
            if len(union) == 3:
                val_one, val_two, val_three = union       
                box_row_start = c1[0] // 3 * 3
                box_col_start = c1[1] // 3 * 3
                cells_to_check = [(r, c)
                    for r in range(box_row_start, box_row_start + 3)
                    for c in range(box_col_start, box_col_start + 3)
                    if (r, c) in candidates and (r, c) not in (c1, c2, c3)]
                discarded = get_discards(candidates, cells_to_check, union)
                if discarded:
                    steps.append([[list(c1), list(c2), list(c3)], 0, "naked triple", discarded])
                candidates = update_candidates_around_three_in_a_box(board, candidates, c1[0], c2[0], c3[0], c1[1], c2[1], c3[1], val_one, val_two, val_three)
    return board, candidates

    #box line reduction: if a candidate IN A ROW/COL only appears in ONE box IN THE ROW/COL, it can be eliminated from that BOX outside of the ROW/COL
def box_line_reduction(board, candidates, steps):
    #check row
    for row in range(9):
        candidate_cells = {} #candidates -> cells
        for col in range(9):
            if (row, col) in candidates:
                for candidate in candidates[(row, col)]:
                    if candidate in candidate_cells:
                        candidate_cells[candidate].append((row, col))
                    else:
                        candidate_cells[candidate] = [(row,col)]
        potential = {candidate: cells for candidate, cells in candidate_cells.items() if len(cells) <= 3}
        #if cells are all in the same box
        for candidate, cells in potential.items():
            boxes = set(cell[1] // 3 for cell in cells) 
            same_box = len(boxes) == 1
            if same_box:
                (i, j) = cells[0]
                cells_to_check = [(r, c) for r in range(i // 3 * 3, i // 3 * 3 + 3)
                    for c in range(j // 3 * 3, j // 3 * 3 + 3)
                    if r != row and (r, c) in candidates]
                discarded = get_discards(candidates, cells_to_check, {candidate})
                if discarded:
                    steps.append([[list(cell) for cell in cells], 0, "box line reduction", discarded])
                for (r, c) in cells_to_check:
                    candidates[(r, c)].discard(candidate)

    #check col
    for col in range(9):
        candidate_cells = {} #candidates -> cells
        for row in range(9):
            if (row, col) in candidates:
                for candidate in candidates[(row, col)]:
                    if candidate in candidate_cells:
                        candidate_cells[candidate].append((row, col))
                    else:
                        candidate_cells[candidate] = [(row,col)]
        potential = {candidate: cells for candidate, cells in candidate_cells.items() if len(cells) <= 3}
        #if cells are all in the same box
        for candidate, cells in potential.items():
            boxes = set(cell[0] // 3 for cell in cells) 
            same_box = len(boxes) == 1
            if same_box:
                (i, j) = cells[0]
                cells_to_check = [(r, c) for r in range(i // 3 * 3, i // 3 * 3 + 3)
                    for c in range(j // 3 * 3, j // 3 * 3 + 3)
                    if c != col and (r, c) in candidates]
                discarded = get_discards(candidates, cells_to_check, {candidate})
                if discarded:
                    steps.append([[list(cell) for cell in cells], 0, "box line reduction", discarded])
                for (r, c) in cells_to_check:
                    candidates[(r, c)].discard(candidate)
    return board, candidates

#all 27 units (9 rows, 9 columns, 9 boxes) as lists of (row, col) cells
UNITS = (
    [[(r, c) for c in range(9)] for r in range(9)] +
    [[(r, c) for r in range(9)] for c in range(9)] +
    [[(r, c) for r in range(b // 3 * 3, b // 3 * 3 + 3) for c in range(b % 3 * 3, b % 3 * 3 + 3)] for b in range(9)]
)

#hidden triples: three digits that only fit in the same three cells of a unit must fill those cells,
#so every other candidate in those cells can be eliminated
def hidden_triples(board, candidates, steps):
    for unit in UNITS:
        changed = True
        while changed:
            #recompute after each elimination so later triples never use stale cell lists
            changed = False
            cells_for = {}  #digit -> cells in this unit where it is still a candidate
            for cell in unit:
                if cell in candidates:
                    for digit in candidates[cell]:
                        cells_for.setdefault(digit, []).append(cell)
            #digits with one cell are hidden singles, handled earlier
            digits = [d for d, cells in cells_for.items() if 2 <= len(cells) <= 3]
            for trio in combinations(digits, 3):
                cells = set()
                for digit in trio:
                    cells.update(cells_for[digit])
                if len(cells) != 3:
                    continue
                keep = set(trio)
                discarded = [[r, c, v] for (r, c) in sorted(cells) for v in sorted(candidates[(r, c)] - keep)]
                if discarded:
                    steps.append([[list(cell) for cell in sorted(cells)], 0, "hidden triple", discarded])
                    for r, c, v in discarded:
                        candidates[(r, c)].discard(v)
                    changed = True
                    break
    return board, candidates

#Fish (X-wing = size 2, Swordfish = size 3): pick `size` rows where a candidate appears in only 2..size cells.
#If those cells together cover exactly `size` columns, the candidate must land in those columns, so it can be
#eliminated from those columns in every other row. The same logic works with rows and columns swapped.
def fish(board, candidates, steps, size, name):
    for value in range(1, 10):
        for by_row in (True, False):
            def cell_at(line, cross):
                return (line, cross) if by_row else (cross, line)
            #line -> list of cross positions where value is still a candidate
            lines = {}
            for line in range(9):
                cross = [x for x in range(9)
                    if cell_at(line, x) in candidates and value in candidates[cell_at(line, x)]]
                if 2 <= len(cross) <= size:
                    lines[line] = cross
            for base in combinations(lines, size):
                cover = set()
                for line in base:
                    cover.update(lines[line])
                if len(cover) != size:
                    continue
                cells_to_check = [cell_at(line, x) for x in cover for line in range(9)
                    if line not in base and cell_at(line, x) in candidates]
                discarded = get_discards(candidates, cells_to_check, {value})
                if discarded:
                    key_cells = [list(cell_at(line, x)) for line in base for x in lines[line]]
                    steps.append([key_cells, 0, name, discarded])
                    for cell in cells_to_check:
                        candidates[cell].discard(value)
    return board, candidates

def x_wing(board, candidates, steps):
    return fish(board, candidates, steps, 2, "x-wing")

def swordfish(board, candidates, steps):
    return fish(board, candidates, steps, 3, "swordfish")

def jellyfish(board, candidates, steps):
    return fish(board, candidates, steps, 4, "jellyfish")

#Skyscraper: a digit has exactly two cells in each of two rows, and one column is shared (the base).
#The other two cells (the roof ends) are in different columns. If the digit is not in one end it is in the
#other, so it can be eliminated from any cell that sees both ends. Also works with rows and columns swapped.
def skyscraper(board, candidates, steps):
    for value in range(1, 10):
        for by_row in (True, False):
            def cell_at(line, cross):
                return (line, cross) if by_row else (cross, line)
            #line -> positions of value, for lines where it has exactly two cells (a strong link)
            links = {}
            for line in range(9):
                cross = [x for x in range(9)
                    if cell_at(line, x) in candidates and value in candidates[cell_at(line, x)]]
                if len(cross) == 2:
                    links[line] = set(cross)
            for line_one, line_two in combinations(links, 2):
                shared = links[line_one] & links[line_two]
                if len(shared) != 1:
                    continue  #no shared base, or both shared (that is an X-wing)
                base = next(iter(shared))
                end_one = cell_at(line_one, next(iter(links[line_one] - shared)))
                end_two = cell_at(line_two, next(iter(links[line_two] - shared)))
                cells_to_check = [cell for cell in candidates
                    if value in candidates[cell]
                    and cell != end_one and cell != end_two
                    and sees(cell[0], cell[1], end_one[0], end_one[1])
                    and sees(cell[0], cell[1], end_two[0], end_two[1])]
                discarded = get_discards(candidates, cells_to_check, {value})
                if discarded:
                    key_cells = [list(cell_at(line_one, base)), list(cell_at(line_two, base)),
                                 list(end_one), list(end_two)]
                    steps.append([key_cells, 0, "skyscraper", discarded])
                    for cell in cells_to_check:
                        candidates[cell].discard(value)
    return board, candidates

#Simple coloring: for one digit, a unit where it fits in exactly two cells is a strong link (exactly one of the two
#is true). Linked cells form chains that can be colored in two alternating colors, and in each chain one whole
#color is true and the other is false.
#  wrap: two cells of the same color see each other, so that color is false -> remove the digit from all of it.
#  trap: a cell outside the chain sees both colors, so it can't hold the digit either way.
def simple_coloring(board, candidates, steps):
    for value in range(1, 10):
        #restart after every elimination, because it can break the links of other chains
        while coloring_step(candidates, steps, value):
            pass
    return board, candidates

def coloring_step(candidates, steps, value):
    #strong links: units where value has exactly two cells
    links = {}
    for unit in UNITS:
        cells = [cell for cell in unit if cell in candidates and value in candidates[cell]]
        if len(cells) == 2:
            a, b = cells
            links.setdefault(a, set()).add(b)
            links.setdefault(b, set()).add(a)
    seen = set()
    for start in links:
        if start in seen:
            continue
        color = {start: 0}
        queue = [start]
        while queue:
            cell = queue.pop()
            for neighbor in links[cell]:
                if neighbor not in color:
                    color[neighbor] = 1 - color[cell]
                    queue.append(neighbor)
        seen.update(color)
        groups = [sorted(c for c in color if color[c] == k) for k in (0, 1)]
        chain_cells = [list(c) for c in sorted(color)]

        #wrap: a color with two cells that see each other must be the false one
        for group in groups:
            if any(sees(a[0], a[1], b[0], b[1]) for a, b in combinations(group, 2)):
                discarded = get_discards(candidates, group, {value})
                steps.append([chain_cells, 0, "simple coloring", discarded])
                for cell in group:
                    candidates[cell].discard(value)
                return True

        #trap: an outside cell that sees both colors
        targets = [cell for cell in sorted(candidates)
            if value in candidates[cell] and cell not in color
            and any(sees(cell[0], cell[1], g[0], g[1]) for g in groups[0])
            and any(sees(cell[0], cell[1], g[0], g[1]) for g in groups[1])]
        if targets:
            discarded = get_discards(candidates, targets, {value})
            steps.append([chain_cells, 0, "simple coloring", discarded])
            for cell in targets:
                candidates[cell].discard(value)
            return True
    return False

#a cell sees another if it is in the same row, col, or box
def sees(r1, c1, r2, c2):
    return r1 == r2 or c1 == c2 or (r1 // 3 == r2 // 3 and c1 // 3 == c2 // 3)

#XY-wing: only works for cells with two candidates. Take "pivot" cell that sees cells 1 and 2. Cells 1 and 2 each contain two candidates, B and C, and A and C. They must have candidates in common with pivot (which has, say A, B). Then any cells that see with cells 1 and 2 cannot have C.
#see: share row/col/box with a cell
def xy_wing(board, candidates, steps):
    #cells that start with two candidates. Eliminations below shrink the live sets, so every use
    #re-checks the cell still has exactly two candidates instead of trusting this list.
    two_candidates = [cell for cell in candidates if len(candidates[cell]) == 2]

    #Try every 2-candidate cell as the pivot
    for (row, col) in two_candidates:
        if len(candidates[(row, col)]) != 2:
            continue
        pivot_cands = set(candidates[(row, col)])
        #Find all valid wings for this pivot: cells that are not the pivot itself, see the pivot, and share exactly one candidate with it
        wings = [(i, j) for (i, j) in two_candidates
            if (i != row or j != col)
            and len(candidates[(i, j)]) == 2
            and sees(row, col, i, j)
            and len(candidates[(i, j)] & pivot_cands) == 1]

        #try every pair of wings
        for idx, (i_one, j_one) in enumerate(wings):
            for (i_two, j_two) in wings[idx + 1:]:
                #eliminations from earlier pairs may have changed these cells
                if len(candidates[(i_one, j_one)]) != 2 or len(candidates[(i_two, j_two)]) != 2:
                    continue
                if candidates[(row, col)] != pivot_cands:
                    continue

                #make sure the two wings share a candidate with each other but not with the pivot
                wing_set = candidates[(i_one, j_one)] & candidates[(i_two, j_two)]
                if len(wing_set) == 1 and not (wing_set & pivot_cands):
                    #get where the two wings intersect
                    val = next(iter(wing_set))
                    #eliminate the candidate where the two wings intersect from every cell that sees both wings
                    cells_to_check = [(i, j) for i in range(9) for j in range(9)
                        if (i, j) in candidates
                        and (i != i_one or j != j_one)
                        and (i != i_two or j != j_two)
                        and sees(i, j, i_one, j_one)
                        and sees(i, j, i_two, j_two)]
                    discarded = get_discards(candidates, cells_to_check, {val})
                    if discarded:
                        steps.append([
                            [[row, col], [i_one, j_one], [i_two, j_two]],
                            0, "xy-wing", discarded
                        ])
                    for (i, j) in cells_to_check:
                        candidates[(i, j)].discard(val)
    return board, candidates

#XYZ-wing: the pivot has three candidates {X, Y, Z}. One wing {X, Z} and another wing {Y, Z} both see the pivot.
#Whichever way the pivot goes, Z ends up in the pivot or a wing, so Z can be eliminated from every cell that sees all three.
def xyz_wing(board, candidates, steps):
    pivots = [cell for cell in candidates if len(candidates[cell]) == 3]
    for (row, col) in pivots:
        #eliminations earlier in this call may have changed the pivot, so re-check it is still live
        if len(candidates[(row, col)]) != 3:
            continue
        pivot_cands = set(candidates[(row, col)])
        wings = [(i, j) for (i, j) in candidates
            if len(candidates[(i, j)]) == 2
            and candidates[(i, j)] < pivot_cands
            and sees(row, col, i, j)]
        for idx, (i_one, j_one) in enumerate(wings):
            for (i_two, j_two) in wings[idx + 1:]:
                if candidates[(row, col)] != pivot_cands:
                    break
                wing_one, wing_two = candidates[(i_one, j_one)], candidates[(i_two, j_two)]
                if len(wing_one) != 2 or len(wing_two) != 2:
                    continue
                shared = wing_one & wing_two
                if len(shared) != 1 or (wing_one | wing_two) != pivot_cands:
                    continue
                val = next(iter(shared))
                cells_to_check = [(i, j) for (i, j) in candidates
                    if (i, j) not in ((row, col), (i_one, j_one), (i_two, j_two))
                    and sees(i, j, row, col)
                    and sees(i, j, i_one, j_one)
                    and sees(i, j, i_two, j_two)]
                discarded = get_discards(candidates, cells_to_check, {val})
                if discarded:
                    steps.append([[[row, col], [i_one, j_one], [i_two, j_two]], 0, "xyz-wing", discarded])
                    for (i, j) in cells_to_check:
                        candidates[(i, j)].discard(val)
    return board, candidates

#updates candidates in a cell's row/col/box after that cell has been changed
def update_candidates_around_one(board, candidates, i, j, val):
    #update row
    for col in range(9):
        if (i, col) in candidates:
            candidates[(i,col)].discard(val)
    #update col
    for row in range(9):
        if (row, j) in candidates:
            candidates[(row,j)].discard(val)
    #update box
    for row in range(i // 3 * 3, i // 3 * 3 + 3):
        for col in range(j // 3 * 3, j // 3 * 3 + 3):
            if (row, col) in candidates:
                candidates[(row,col)].discard(val)
    return candidates

#updates candidates in a cell's row/box given a pair in a row
def update_candidates_around_two_in_a_row(board, candidates, i, j_one, j_two, val_one, val_two):
    #update row
    for col in range(9):
        if (i, col) in candidates:
            if col != j_one and col != j_two:
                candidates[(i,col)].discard(val_one)
                candidates[(i,col)].discard(val_two)
    return candidates

#updates candidates in a cell's col/box given a pair in a col
def update_candidates_around_two_in_a_col(board, candidates, i_one, i_two, j, val_one, val_two):
    #update col
    for row in range(9):
        if (row, j) in candidates:
            if row != i_one and row != i_two:
                candidates[(row, j)].discard(val_one)
                candidates[(row, j)].discard(val_two)
    return candidates

#updates candidates in a cell's box given a pair in a box
def update_candidates_around_two_in_a_box(board, candidates, i_one, i_two, j_one, j_two, val_one, val_two):
    #update box
    for row in range(i_one // 3 * 3, i_one // 3 * 3 + 3):
        for col in range(j_one // 3 * 3, j_one // 3 * 3 + 3):
            if (row, col) in candidates:
                if (row, col) != (i_one, j_one) and (row, col) != (i_two, j_two):
                    candidates[(row,col)].discard(val_one)
                    candidates[(row,col)].discard(val_two)
    return candidates

#updates candidates in a cell's row/box given a triple in a row
def update_candidates_around_three_in_a_row(board, candidates, i, j_one, j_two, j_three, val_one, val_two, val_three):
    #update row
    for col in range(9):
        if (i, col) in candidates:
            if col != j_one and col != j_two and col != j_three:
                candidates[(i,col)].discard(val_one)
                candidates[(i,col)].discard(val_two)
                candidates[(i,col)].discard(val_three)
    return candidates

#updates candidates in a cell's col/box given a triple in a col
def update_candidates_around_three_in_a_col(board, candidates, i_one, i_two, i_three, j, val_one, val_two, val_three):
    #update col
    for row in range(9):
        if (row, j) in candidates:
            if row != i_one and row != i_two and row != i_three:
                candidates[(row, j)].discard(val_one)
                candidates[(row, j)].discard(val_two)
                candidates[(row, j)].discard(val_three)
    return candidates

#updates candidates in a cell's box given a pair in a box
def update_candidates_around_three_in_a_box(board, candidates, i_one, i_two, i_three, j_one, j_two, j_three, val_one, val_two, val_three):
    #update box
    for row in range(i_one // 3 * 3, i_one // 3 * 3 + 3):
        for col in range(j_one // 3 * 3, j_one // 3 * 3 + 3):
            if (row, col) in candidates:
                if (row, col) != (i_one, j_one) and (row, col) != (i_two, j_two) and (row,col) != (i_three, j_three):
                    candidates[(row,col)].discard(val_one)
                    candidates[(row,col)].discard(val_two)
                    candidates[(row,col)].discard(val_three)
    return candidates

def has_duplicates(board):
    #True if any row, column, or box contains the same nonzero value twice
    units = []
    for i in range(9):
        units.append([board[i][j] for j in range(9)])
        units.append([board[j][i] for j in range(9)])
        units.append([board[i // 3 * 3 + j // 3][i % 3 * 3 + j % 3] for j in range(9)])
    for unit in units:
        non_zero = [v for v in unit if v != 0]
        if len(non_zero) != len(set(non_zero)):
            return True
    return False

def has_unique_solution(board):
    #a well-formed puzzle: no repeated values and exactly one way to fill it in
    if has_duplicates(board):
        return False
    return count_solutions([row[:] for row in board]) == 1

def validate_board(board):
    #raises ValueError saying specifically why a board is not a valid puzzle
    if has_duplicates(board):
        raise ValueError("A number is repeated in a row, column, or box")
    num_solutions = count_solutions([row[:] for row in board])
    if num_solutions == 0:
        raise ValueError("This board has no solution")
    if num_solutions > 1:
        raise ValueError("This board has more than one solution")

#counts solutions of board, stopping once it reaches 2 (all that uniqueness checks need)
def count_solutions(board, count=0):
    #bitmasks of used digits per row/col/box, so candidates for a cell are one bitwise op
    rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
    empties = []
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            if v == 0:
                empties.append((r, c))
            else:
                bit = 1 << v
                rows[r] |= bit
                cols[c] |= bit
                boxes[r // 3 * 3 + c // 3] |= bit

    def search(remaining, found):
        if found >= 2:
            return found
        if not remaining:
            return found + 1
        #most constrained cell first: fewest options means the smallest search tree
        best_idx, best_mask, best_n = -1, 0, 10
        for idx, (r, c) in enumerate(remaining):
            mask = ~(rows[r] | cols[c] | boxes[r // 3 * 3 + c // 3]) & 0b1111111110
            n = bin(mask).count("1")
            if n < best_n:
                best_idx, best_mask, best_n = idx, mask, n
                if n <= 1:
                    break
        if best_n == 0:
            return found  #dead end
        r, c = remaining[best_idx]
        rest = remaining[:best_idx] + remaining[best_idx + 1:]
        b = r // 3 * 3 + c // 3
        for v in range(1, 10):
            bit = 1 << v
            if best_mask & bit:
                rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
                found = search(rest, found)
                rows[r] &= ~bit; cols[c] &= ~bit; boxes[b] &= ~bit
                if found >= 2:
                    return found
        return found

    return search(empties, count)

def generate_solved_board():
    board = [[0] * 9 for i in range(9)]
    fill_board(board)
    return board

def fill_board(board):
    empty = False
    i, j = 0, 0
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                empty = True
                i, j = row, col
                break
        if empty:
            break
    if empty == False:
        return True
    nums = list(range(1, 10))
    random.shuffle(nums)
    for test in nums:
        if is_valid(board, i, j, test):
            board[i][j] = test
            if fill_board(board):  # did it work?
                return True
            board[i][j] = 0
    return False

DIFFICULTY_CELLS_TO_REMOVE = {"easy": 35, "medium": 45, "hard": 52, "super hard": 58}

def generate_board(difficulty, max_attempts=50):
    #returns a puzzle with a unique solution that the logic strategies in solve() can finish (no guessing)
    if difficulty not in DIFFICULTY_CELLS_TO_REMOVE:
        raise ValueError(f"Unknown difficulty: {difficulty!r}")
    num_to_delete = DIFFICULTY_CELLS_TO_REMOVE[difficulty]

    best = None
    best_deleted = -1
    for attempt in range(max_attempts):
        board = generate_solved_board()
        #try each cell exactly once in random order, so this always terminates
        cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(cells)
        deleted = 0
        for row, col in cells:
            if deleted >= num_to_delete:
                break
            removed = board[row][col]
            board[row][col] = 0
            if has_unique_solution(board):
                deleted += 1
            else:
                board[row][col] = removed  #removal breaks uniqueness, put it back
        if not solve(board)[2]:
            continue  #unique, but needs guessing, so throw it away
        if deleted == num_to_delete:
            return board
        if deleted > best_deleted:
            best, best_deleted = board, deleted
    if best is None:
        raise RuntimeError(f"Could not generate a logic-solvable {difficulty!r} puzzle")
    #couldn't hit the target; return the emptiest logic-solvable puzzle found
    return best

def input_board(board_string):
    #input will be an 81-char string
    board = [[0] * 9 for i in range(9)]
    if len(board_string) != 81:
        raise ValueError("Input must be 81 characters")
    valid_values = {'0', '1', '2', '3', '4', '5', '6', '7', '8', '9'} #set for fast lookup
    for i in range(len(board_string)):
        if board_string[i] not in valid_values:
            raise ValueError("Invalid character")
        board[i // 9][i % 9] = int(board_string[i])
    validate_board(board)
    return board


if __name__ == "__main__":
    print(solve(sudoku_board)[:2])
#only run if I am running this directly

#Next Steps:
# create a GUI to for user to input a sudoku board
# create a GUI to for user to solve sudoku boards
# this gamemode creates sudoku boards of varying difficulty for you to solve
# make a solve method that shows each step as it is solved
# make this solve method pausable so I can go step by step for hints with arrows walking through steps. Think Chess.com strategy walk throughs
# add a help tab explaining each strategy
# so will have two modes: 1 to get the solution to an external sudoku board, another to solve the sudoku on the website and i can get hints and check with the solve method
# hints will highlight the square, show next number will fill in a number

