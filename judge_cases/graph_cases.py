"""Generated submissions for the graph, interval, linked-list, and matrix problems."""

from itertools import combinations, combinations_with_replacement, islice, permutations, product
from random import Random
from string import ascii_lowercase


def subsets(edges):
    for size in range(len(edges) + 1):
        yield from combinations(edges, size)


def component_count(size, edges):
    # Small-graph oracle: join the labels of any two components that meet.
    labels = list(range(size))
    for left, right in edges:
        old, new = labels[left], labels[right]
        labels = [new if label == old else label for label in labels]
    return len(set(labels))


def graph_cases():
    rng = Random(133)
    for size in range(2, 5):
        for edges in subsets(list(combinations(range(size), 2))):
            if component_count(size, edges) != 1:
                continue
            adjacency = adjacency_lists(size, edges)
            yield [adjacency], adjacency
    for size in range(5, 35):
        edges = {(rng.randrange(node), node) for node in range(1, size)}
        edges.update(tuple(sorted(rng.sample(range(size), 2))) for _ in range(size * 2))
        adjacency = adjacency_lists(size, sorted(edges))
        for row in adjacency:
            rng.shuffle(row)
        yield [adjacency], adjacency

    size = 100
    path = adjacency_lists(size, [(node - 1, node) for node in range(1, size)])
    yield [path], path
    dense = [[other for other in range(1, size + 1) if node != other]
             for node in range(1, size + 1)]
    yield [dense], dense


def adjacency_lists(size, edges):
    adjacency = [[] for _ in range(size)]
    for left, right in edges:
        adjacency[left].append(right + 1)
        adjacency[right].append(left + 1)
    return adjacency


def course_cases():
    size = 3
    orders = [dict(zip(order, range(size))) for order in permutations(range(size))]
    edges = [edge for edge in product(range(size), repeat=2) if edge[0] != edge[1]]
    for prerequisites in subsets(edges):
        possible = any(all(rank[before] < rank[after] for after, before in prerequisites)
                       for rank in orders)
        yield [size, [list(edge) for edge in prerequisites]], possible

    size = 2_000
    chain = [[course, course - 1] for course in range(1, size)]
    yield [size, chain[::-1]], True
    extra = [[course, course - gap] for gap in (2, 3) for course in range(gap, size)]
    dense = chain + extra[:5_000 - len(chain)]
    yield [size, dense[::-1]], True
    # A small back edge hidden at the deepest part of an otherwise valid chain.
    yield [size, dense[:-1] + [[0, size - 1]]], False
    wide = [[course, prerequisite] for course in range(100, 150) for prerequisite in range(100)]
    yield [size, wide], True
    yield [size, wide[:-1] + [[0, 100]]], False


def neighbors(row, col, rows, cols):
    for next_row, next_col in ((row - 1, col), (row, col + 1),
                               (row + 1, col), (row, col - 1)):
        if 0 <= next_row < rows and 0 <= next_col < cols:
            yield next_row, next_col


def grid_from_values(values, cols):
    return [list(values[offset:offset + cols]) for offset in range(0, len(values), cols)]


def water_oracle(grid):
    rows, cols = len(grid), len(grid[0])
    for start in product(range(rows), range(cols)):
        reached, stack = {start}, [start]
        while stack:
            row, col = stack.pop()
            for cell in neighbors(row, col, rows, cols):
                nr, nc = cell
                if cell not in reached and grid[nr][nc] <= grid[row][col]:
                    reached.add(cell)
                    stack.append(cell)
        pacific = any(row == 0 or col == 0 for row, col in reached)
        atlantic = any(row == rows - 1 or col == cols - 1 for row, col in reached)
        if pacific and atlantic:
            yield list(start)


def water_cases():
    diagonal_trap = [[0, 9, 9], [9, 1, 9], [9, 9, 0]]
    yield [diagonal_trap], [[0, 1], [0, 2], [1, 0], [1, 2], [2, 0], [2, 1]]
    rng = Random(417)
    for _ in range(80):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        grid = [[rng.randrange(5) for _ in range(cols)] for _ in range(rows)]
        yield [grid], list(water_oracle(grid))

    size = 200
    uniform = [[100_000] * size for _ in range(size)]
    yield [uniform], [list(cell) for cell in product(range(size), repeat=2)]
    ascending = [[row * size + col for col in range(size)] for row in range(size)]
    yield [ascending], ([[row, size - 1] for row in range(size - 1)]
                        + [[size - 1, col] for col in range(size)])


def islands_oracle(grid):
    rows, cols = len(grid), len(grid[0])
    # Repeatedly absorb any adjacent land until the current component stops growing.
    land = {(row, col) for row, col in product(range(rows), range(cols))
            if grid[row][col] == "1"}
    count = 0
    while land:
        component = {land.pop()}
        while True:
            frontier = {cell for row, col in component
                        for cell in neighbors(row, col, rows, cols)} & land
            if not frontier:
                break
            land -= frontier
            component |= frontier
        count += 1
    return count


def islands_cases():
    for values in product("01", repeat=6):
        grid = grid_from_values(values, 3)
        yield [grid], islands_oracle(grid)
    rng = Random(200)
    for _ in range(36):
        rows, cols = rng.randint(1, 8), rng.randint(1, 8)
        probability = rng.random()
        grid = [["1" if rng.random() < probability else "0" for _ in range(cols)]
                for _ in range(rows)]
        yield [grid], islands_oracle(grid)

    size = 300
    yield [[["1"] * size for _ in range(size)]], 1
    checkerboard = [[str((row + col) % 2) for col in range(size)] for row in range(size)]
    yield [checkerboard], size * size // 2
    snake = [["0" if row % 2 else "1"] * size for row in range(size)]
    for row in range(1, size - 1, 2):
        snake[row][-1 if row % 4 == 1 else 0] = "1"
    snake[149][-1] = "0"
    yield [snake], 2


def consecutive_oracle(nums):
    longest = current = 0
    previous = None
    for value in sorted(set(nums)):
        current = current + 1 if previous is not None and value == previous + 1 else 1
        longest = max(longest, current)
        previous = value
    return longest


def consecutive_cases():
    rng = Random(128)
    for _ in range(100):
        offset = rng.choice((-1_000_000_000, -20, 0, 999_999_940))
        nums = [offset + rng.randrange(50) for _ in range(rng.randrange(60))]
        yield [nums], consecutive_oracle(nums)
    rng = Random(100_128)
    nums = list(range(-50_000, 50_000))
    rng.shuffle(nums)
    yield [nums], 100_000
    # Duplicate copies of the beginning of the run punish rescanning it.
    nums = [0] * 50_001 + list(range(1, 50_000))
    rng.shuffle(nums)
    yield [nums], 50_000
    yield [[-1_000_000_000, 1_000_000_000] * 50_000], 1
    separated_runs = (list(range(-1_000_000_000, -999_960_000))
                      + list(range(999_940_000, 999_980_000))
                      + list(range(999_980_001, 1_000_000_001)))
    rng.shuffle(separated_runs)
    yield [separated_runs], 40_000


def alien_oracle(words):
    letters = sorted(set("".join(words)))
    for order in permutations(letters):
        rank = {letter: index for index, letter in enumerate(order)}
        keys = [tuple(rank[letter] for letter in word) for word in words]
        if keys == sorted(keys):
            return "".join(order)
    return ""


def alien_cases():
    yield [["zaq", "zbq", "yaq", "ybq", "yax"]], ""
    rng = Random(269)
    for sample in range(96):
        letters = "".join(rng.sample(ascii_lowercase, rng.randint(2, 5)))
        words = ["".join(rng.choices(letters, k=rng.randint(1, 7)))
                 for _ in range(rng.randint(1, 9))]
        if sample % 2 == 0:
            rank = {letter: index for index, letter in enumerate(letters)}
            words.sort(key=lambda word: [rank[letter] for letter in word])
        yield [words], alien_oracle(words)

    alphabet = ascii_lowercase[::-1]
    prefix = alphabet[0] * 99
    words = [prefix + letter for letter in alphabet for _ in range(3)]
    words.extend([words[-1]] * (100 - len(words)))
    yield [words], alphabet
    yield [words[:-1] + [words[0]]], ""
    repeated = [alphabet + "z" * 74] * 100
    yield [repeated], alphabet
    prefix = "z" * 98
    yield [[prefix + "ab"] * 99 + [prefix + "a"]], ""


def small_undirected_graphs(seed):
    for size in range(1, 5):
        for edges in subsets(list(combinations(range(size), 2))):
            yield size, [list(edge) for edge in edges]
    rng = Random(seed)
    for _ in range(36):
        size = rng.randint(5, 18)
        edges = list(combinations(range(size), 2))
        edges = rng.sample(edges, rng.randrange(len(edges) + 1))
        yield size, [list(edge[::rng.choice((1, -1))]) for edge in edges]


def valid_tree_cases():
    for size, edges in small_undirected_graphs(261):
        yield [size, edges], len(edges) == size - 1 and component_count(size, edges) == 1
    size = 2_000
    path = [[vertex, vertex - 1] for vertex in range(1, size)]
    yield [size, path], True
    # Correct edge count but a disconnected cycle and an isolated vertex.
    yield [size, path[:-1] + [[size - 2, 0]]], False
    rng = Random(261)
    labels = rng.sample(range(size), size)
    tree = [[labels[index], labels[rng.randrange(index)]] for index in range(1, size)]
    for edge in tree:
        rng.shuffle(edge)
    rng.shuffle(tree)
    yield [size, tree], True


def components_cases():
    for size, edges in small_undirected_graphs(323):
        yield [size, edges], component_count(size, edges)
    size = 2_000
    yield [size, []], size
    yield [size, [[vertex, vertex - 1] for vertex in range(1, size)]], 1
    # A dense component and 1,899 isolated vertices.
    edges = [list(edge) for edge in combinations(range(101), 2)][:5_000]
    yield [size, edges], size - 100
    interleaved = []
    for start in range(100):
        nodes = list(range(start, size, 100))
        interleaved.extend([left, right] for left, right in zip(nodes, nodes[1:]))
        chords = ([left, right] for left, right in combinations(nodes, 2) if right - left > 100)
        interleaved.extend(islice(chords, 31))
    Random(323).shuffle(interleaved)
    yield [size, interleaved], 100


def closed_union(intervals):
    # Include half-integer points to distinguish [1, 1] then [2, 2]
    # from closed intervals that actually touch.
    points = sorted({point for start, end in intervals for point in range(2 * start, 2 * end + 1)})
    merged = []
    for point in points:
        if not merged or point > merged[-1][1] + 1:
            merged.append([point, point])
        else:
            merged[-1][1] = point
    return [[start // 2, end // 2] for start, end in merged]


def random_intervals(rng, count, bound, *, allow_zero=False):
    intervals = []
    minimum_length = 0 if allow_zero else 1
    for _ in range(count):
        start = rng.randrange(bound)
        end = rng.randint(start + minimum_length, bound)
        intervals.append([start, end])
    return intervals


def insert_cases():
    rng = Random(57)
    for _ in range(100):
        intervals = closed_union(random_intervals(rng, rng.randrange(8), 15, allow_zero=True))
        inserted = random_intervals(rng, 1, 15, allow_zero=True)[0]
        yield [intervals, inserted], closed_union(intervals + [inserted])
    intervals = [[3 * i, 3 * i + 1] for i in range(10_000)]
    yield [intervals, [1, intervals[-1][0]]], [[0, intervals[-1][1]]]
    yield [intervals, [100_000, 100_000]], intervals + [[100_000, 100_000]]
    left, right = 2_499, 7_499
    bridge = [intervals[left][1], intervals[right][0]]
    merged = [intervals[left][0], intervals[right][1]]
    yield [intervals, bridge], intervals[:left] + [merged] + intervals[right + 1:]


def merge_intervals_cases():
    rng = Random(56)
    for _ in range(100):
        intervals = random_intervals(rng, rng.randint(1, 12), 25, allow_zero=True)
        yield [intervals], closed_union(intervals)
    touching = [[i, i + 1] for i in range(10_000)]
    rng.shuffle(touching)
    yield [touching], [[0, 10_000]]
    disjoint = [[i, i] for i in range(10_000)]
    yield [disjoint[::-1]], disjoint
    pattern = [(0, 5), (0, 1), (1, 3), (2, 2), (3, 5), (5, 6), (6, 6), (8, 8), (8, 9), (8, 9)]
    offsets = range(0, 10_000, 10)
    mixed = [[base + start, base + end] for base in offsets for start, end in pattern]
    rng.shuffle(mixed)
    yield [mixed], [[base + start, base + end] for base in offsets for start, end in [(0, 6), (8, 9)]]


def interval_overlap(left, right):
    return max(left[0], right[0]) < min(left[1], right[1])


def erase_intervals_cases():
    rng = Random(435)
    for _ in range(100):
        intervals = [[start - 6, end - 6] for start, end in
                     random_intervals(rng, rng.randint(1, 9), 12)]
        largest = max(len(group) for group in subsets(intervals)
                      if not any(interval_overlap(a, b) for a, b in combinations(group, 2)))
        yield [intervals], len(intervals) - largest
    chain = [[i, i + 1] for i in range(-50_000, 50_000)]
    rng.shuffle(chain)
    yield [chain], 0
    yield [[[-50_000, 50_000] for _ in range(100_000)]], 99_999
    # Each group independently retains its two touching halves.
    pattern = [(0, 4), (0, 2), (2, 4), (1, 3)]
    mixed = [[base + start, base + end] for base in range(-50_000, 50_000, 4)
             for start, end in pattern]
    rng.shuffle(mixed)
    yield [mixed], 50_000


def meetings_oracle(intervals):
    return max((sum(start <= time < end for start, end in intervals)
                for time, _ in intervals), default=0)


def small_meetings(seed, minimum):
    rng = Random(seed)
    for case in range(100):
        count = rng.randint(minimum, 12)
        if case % 3 == 0:
            intervals = [[index * 3, index * 3 + rng.randint(1, 3)] for index in range(count)]
            rng.shuffle(intervals)
        else:
            intervals = random_intervals(rng, count, 30)
        yield intervals


def can_attend_cases():
    for intervals in small_meetings(252, 0):
        yield [intervals], meetings_oracle(intervals) <= 1
    meetings = [[100 * index, 100 * index + (1 if index % 2 else 100)]
                for index in range(10_000)]
    overlap = meetings.copy()
    overlap[9_877] = [meetings[9_877][0] - 1, meetings[9_877][1]]
    Random(252).shuffle(meetings)
    Random(252).shuffle(overlap)
    yield [meetings], True
    yield [overlap], False


def meeting_rooms_cases():
    for intervals in small_meetings(253, 1):
        yield [intervals], meetings_oracle(intervals)
    layered = [[index, 1_000_000 - index] for index in range(10_000)]
    yield [layered[::-1]], 10_000
    yield [[[0, 1] for _ in range(5_000)] + [[1, 2] for _ in range(5_000)]], 5_000
    yield [[[index, index + 1] for index in range(9_999, -1, -1)]], 1
    handoff = ([[0, 1_000_000]] * 1_000
               + [[start, 5_000] for start in range(1, 4_001)]
               + [[5_000, end] for end in range(5_001, 10_001)])
    Random(253).shuffle(handoff)
    yield [handoff], 6_000


def reverse_list_cases():
    for length in range(1, 7):
        for values in product((-5_000, 5_000), repeat=length):
            row = list(values)
            yield [row], row[::-1]
    values = list(range(-5_000, 0))
    yield [values], values[::-1]
    values = [0] * 2_497 + [5_000, -5_000, 1] + [0] * 2_499
    yield [values], values[::-1]


def cycle_cases():
    for size in range(1, 13):
        values = [index % 3 for index in range(size)]
        for position in range(-1, size):
            yield [[values, position]], position >= 0
    repeated = [-100_000] * 10_000
    yield [[repeated, -1]], False
    yield [[repeated, 3_333]], True
    yield [[repeated, len(repeated) - 1]], True
    yield [[list(range(-5_000, 5_000)), 0]], True


def merge_two_lists_cases():
    rows = [list(row) for length in range(4)
            for row in combinations_with_replacement((-100, 0, 100), length)]
    rng = Random(21)
    for left, right in rng.sample(list(product(rows, repeat=2)), 100):
        yield [left, right], sorted(left + right)
    yield [list(range(-50, 50, 2)), list(range(-49, 50, 2))], list(range(-50, 50))
    yield [[-100] * 50, [-100] * 50], [-100] * 100
    short, long = [-100, 0, 1], [-99, 0, *range(2, 50)]
    yield [short, long], sorted(short + long)
    yield [long, short], sorted(short + long)


def merge_k_lists_cases():
    rng = Random(23)
    for _ in range(100):
        rows = [sorted(rng.randint(-9, 9) for _ in range(rng.randrange(12)))
                for _ in range(rng.randrange(12))]
        yield [rows], sorted(value for row in rows for value in row)
    values = list(range(-5_000, 5_000))
    rng.shuffle(values)
    yield [[[value] for value in values]], list(range(-5_000, 5_000))
    yield [[[] for _ in range(9_999)] + [[10_000]]], [10_000]
    interleaved = [list(range(start, 10_000, 20)) for start in range(20)]
    yield [interleaved], list(range(10_000))
    middle = list(range(-125, 125))
    rows = ([[] for _ in range(499)] + [[-10_000] for _ in range(4_750)]
            + [[10_000] for _ in range(4_750)] + [[-10_000] * 125 + middle + [10_000] * 125])
    rng.shuffle(rows)
    yield [rows], [-10_000] * 4_875 + middle + [10_000] * 4_875


def remove_nth_cases():
    rng = Random(19)
    for length in list(range(1, 12)) + [29, 30]:
        values = rng.sample(range(101), length)
        for n in range(1, length + 1):
            index = length - n
            yield [values, n], values[:index] + values[index + 1:]
    yield [[100, 0] * 15, 16], [100, 0] * 7 + [0] + [100, 0] * 7


def reordered(values):
    front = values[:(len(values) + 1) // 2]
    back = values[len(front):][::-1]
    return [value for pair in zip(front, back) for value in pair] + front[len(back):]


def reorder_list_cases():
    yield [[42] * 7], [42] * 7
    rng = Random(143)
    for length in range(1, 81):
        values = rng.sample(range(1, 1001), length)
        yield [values], reordered(values)
    for length in (49_999, 50_000):
        values = [rng.randint(1, 1_000) for _ in range(length)]
        yield [values], reordered(values)


def zeroes_oracle(matrix):
    rows = {row for row, values in enumerate(matrix) if 0 in values}
    cols = {col for col, values in enumerate(zip(*matrix)) if 0 in values}
    return [[0 if row in rows or col in cols else value for col, value in enumerate(values)]
            for row, values in enumerate(matrix)]


def zeroes_cases():
    for values in product((0, 1), repeat=6):
        for cols in (2, 3):
            matrix = grid_from_values(values, cols)
            yield [matrix], zeroes_oracle(matrix)
    size = 200
    matrix = [[0 if (row + 2 * col) % 4 == 0 else 2**31 - 1 for col in range(size)]
              for row in range(size)]
    yield [matrix], zeroes_oracle(matrix)
    matrix = [[-2**31 + row * size + col for col in range(size)] for row in range(size)]
    matrix[0][size - 1] = matrix[size - 1][0] = 0
    yield [matrix], zeroes_oracle(matrix)
    values = (-2**31, -1, 1, 2**31 - 1)
    matrix = [[values[(row + 3 * col) % 4] for col in range(199)] for row in range(size)]
    matrix[1][2] = matrix[1][-1] = matrix[-1][2] = 0
    yield [matrix], zeroes_oracle(matrix)


def spiral_oracle(matrix):
    rows, cols = len(matrix), len(matrix[0])
    visited = set()
    row = col = direction = 0
    steps = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    for _ in range(rows * cols):
        visited.add((row, col))
        yield matrix[row][col]
        dr, dc = steps[direction]
        nr, nc = row + dr, col + dc
        if not (0 <= nr < rows and 0 <= nc < cols) or (nr, nc) in visited:
            direction = (direction + 1) % len(steps)
            dr, dc = steps[direction]
        row, col = row + dr, col + dc


def spiral_cases():
    rng = Random(54)
    for rows, cols in product(range(1, 11), repeat=2):
        matrix = grid_from_values(rng.sample(range(-100, 101), rows * cols), cols)
        yield [matrix], list(spiral_oracle(matrix))
    matrix = [[-100, -100, 0, 100], [100, 0, -100, 0], [0, 100, 100, -100]]
    yield [matrix], [-100, -100, 0, 100, 0, -100, 100, 100, 0, 100, 0, -100]


def rotate_cases():
    rng = Random(48)
    for size in range(2, 21):
        for _ in range(2):
            matrix = grid_from_values(rng.sample(range(-1_000, 1_001), size * size), size)
            expected = [list(column) for column in zip(*reversed(matrix))]
            yield [matrix], expected
    matrix = [[0] * 20 for _ in range(20)]
    expected = [[0] * 20 for _ in range(20)]
    for row, col, value in ((0, 0, -1_000), (0, 19, 1_000), (19, 1, 1_000), (8, 13, -1_000)):
        matrix[row][col] = expected[col][19 - row] = value
    yield [matrix], expected


def word_oracle(board, word):
    rows, cols = len(board), len(board[0])
    paths = [((row, col),) for row, col in product(range(rows), range(cols))
             if board[row][col] == word[0]]
    for letter in word[1:]:
        paths = [path + (cell,) for path in paths for cell in neighbors(*path[-1], rows, cols)
                 if cell not in path and board[cell[0]][cell[1]] == letter]
    return bool(paths)


def word_cases():
    for cells in product("Aa", repeat=4):
        board = grid_from_values(cells, 2)
        for letters in product("Aa", repeat=3):
            word = "".join(letters)
            yield [board, word], word_oracle(board, word)
    # Each letter count is sufficient but the two required B cells cannot touch.
    board = [["A"] * 6 for _ in range(6)]
    board[0][0] = board[5][5] = "B"
    yield [board, "A" * 12 + "BBA"], False
    board = grid_from_values("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghij", 6)
    yield [board, "ABCDEFLKJIHGMNO"], True
    yield [board, "ABCDEFLKJIHGMNQ"], False
    # The successful branch must reuse a cell from a failed branch.
    rows = ["ABCEXX", "SFESXX", "aDEEXX", "bXXXXX", "cXXXXX", "deXXXX"]
    word = "ABCESEEEFSabcde"
    yield [[list(row) for row in rows], word], True
    rows[-1] = "dXXXXe"
    yield [[list(row) for row in rows], word], False


CASES = {
    133: graph_cases,
    207: course_cases,
    417: water_cases,
    200: islands_cases,
    128: consecutive_cases,
    269: alien_cases,
    261: valid_tree_cases,
    323: components_cases,
    57: insert_cases,
    56: merge_intervals_cases,
    435: erase_intervals_cases,
    252: can_attend_cases,
    253: meeting_rooms_cases,
    206: reverse_list_cases,
    141: cycle_cases,
    21: merge_two_lists_cases,
    23: merge_k_lists_cases,
    19: remove_nth_cases,
    143: reorder_list_cases,
    73: zeroes_cases,
    54: spiral_cases,
    48: rotate_cases,
    79: word_cases,
}
