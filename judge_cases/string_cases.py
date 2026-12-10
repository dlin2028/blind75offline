"""Additional judge cases for strings, trees, tries, heaps, and codecs."""

from collections import Counter, deque
from itertools import combinations_with_replacement, product
from random import Random
from statistics import median
from string import ascii_lowercase


def words(alphabet, min_length, max_length):
    for size in range(min_length, max_length + 1):
        for letters in product(alphabet, repeat=size):
            yield "".join(letters)


def substrings(text):
    for start in range(len(text)):
        for end in range(start + 1, len(text) + 1):
            yield text[start:end]


def longest_distinct():
    for text in words("a0 ", 0, 4):
        longest = max((len(s) for s in substrings(text) if len(set(s)) == len(s)), default=0)
        yield [text], longest
    yield ["abba"], 2
    yield ["a!a?B!"], 4
    alphabet = "".join(chr(code) for code in range(32, 127))
    yield [(alphabet * 527)[:50_000]], 95
    yield ["a" * 49_999 + "b"], 2


def character_replacement():
    for text in words("AB", 1, 5):
        for replacements in sorted({0, 1, len(text) - 1, len(text)}):
            longest = max(len(s) for s in substrings(text)
                          if len(s) - max(Counter(s).values()) <= replacements)
            yield [text, replacements], longest
    yield ["ABBCCDEFFFGGHHIIJJKKLLMMN", 3], 6
    yield ["ZZZZAXAXAXAXACCCCC", 2], 7
    yield ["ABCBBCBAB", 2], 6
    yield ["AB" * 50_000, 23_456], 46_913
    yield ["A" * 49_999 + "B" * 50_001, 1], 50_002
    cyclic = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 3_847)[:100_000]
    yield [cyclic, 100_000], 100_000
    yield [cyclic, 48_000], 49_921


def minimum_window():
    rng = Random(76)
    for _ in range(120):
        source = "".join(rng.choices("ABCabc", k=rng.randint(1, 12)))
        if rng.randrange(2):
            target = "".join(rng.sample(source, k=rng.randint(1, min(5, len(source)))))
        else:
            target = "".join(rng.choices("ABab", k=rng.randint(1, 5)))
        needed = Counter(target)
        candidates = [s for s in substrings(source) if not needed - Counter(s)]
        shortest = min(map(len, candidates), default=0)
        answers = [s for s in candidates if len(s) == shortest]
        if len(answers) <= 1:
            yield [source, target], answers[0] if answers else ""
    yield ["baAaBAcAA", "AAa"], "AaBA"
    yield ["XACCAAABZBCA", "ABC"], "BCA"
    yield ["BAAABAC", "AABC"], "ABAC"
    yield ["ABcCba", "aBC"], "BcCba"
    yield ["abcabx", "abcx"], "cabx"
    yield ["aaaa", "aaaaa"], ""
    yield ["A" * 49_999 + "B" + "a" * 49_999 + "C", "ABC"], "AB" + "a" * 49_999 + "C"
    yield ["a" * 100_000, "a" * 99_999 + "A"], ""
    yield ["aB" * 50_000, "Ba" * 50_000], "aB" * 50_000


def valid_anagram():
    rng = Random(242)
    for _ in range(64):
        source = rng.choices("aazbcd", k=rng.randint(1, 40))
        target = rng.sample(source, k=len(source))
        if rng.randrange(2):
            target[rng.randrange(len(target))] = rng.choice("abcdefz")
        yield ["".join(source), "".join(target)], sorted(source) == sorted(target)
    yield ["ab", "aab"], False
    yield ["afabef", "beabef"], False
    full_alphabet = (ascii_lowercase * 1_924)[:50_000]
    yield ["".join(sorted(full_alphabet)), full_alphabet[::-1]], True
    yield ["a" * 49_999 + "b", "b" + "a" * 49_999], True
    yield ["a" * 49_999 + "b", "a" * 49_998 + "bb"], False


def group_anagrams():
    rng = Random(49)
    originals = list(words("abc", 0, 3))
    for _ in range(48):
        selected = rng.choices(originals, k=rng.randint(1, 30))
        groups = {}
        for word in selected:
            signature = frozenset(Counter(word).items())
            groups.setdefault(signature, []).append(word)
        yield [selected], list(groups.values())
    one, two = "a" + "b" * 11, "a" * 11 + "b"
    yield [[one, two, one[::-1], two[::-1], one, ""]], [[one, one[::-1], one], [two, two[::-1]], [""]]
    yield [["ad", "bc", "da", "cb", "ad"]], [["ad", "da", "ad"], ["bc", "cb"]]
    groups = [["a" * n + "b" * (100 - n), "b" * (100 - n) + "a" * n] * 50
              for n in range(100)]
    selected = [word for group in groups for word in group]
    rng.shuffle(selected)
    yield [selected], groups

    distinct = []
    for letters in combinations_with_replacement(ascii_lowercase, 4):
        distinct.append("x" * 96 + "".join(letters))
        if len(distinct) == 10_000:
            break
    yield [distinct], [[word] for word in distinct]


def valid_parentheses():
    pairs = ("()", "[]", "{}")
    texts = set(words("([)]", 1, 3))
    for outer, inner in product(pairs, repeat=2):
        texts.update((outer + inner, outer[0] + inner + outer[1], outer[0] + inner + inner[1] + outer[1]))
    texts.update(("{[()]}", "([{)]}", "}{", "{]", "([{", "}])", "([])}", "[()]()"))
    for text in sorted(texts):
        remaining = text
        for _ in text:
            for pair in pairs:
                remaining = remaining.replace(pair, "")
        yield [text], not remaining
    prefix = "([{" * 1_666 + "(["
    suffix = "])" + "}])" * 1_666
    yield [prefix + suffix], True
    yield [prefix + suffix[:-2] + suffix[-2:][::-1]], False
    yield ["()[]{}" * 1_666 + "()[]"], True
    yield ["(" * 10_000], False
    yield ["()" * 4_999 + "]["], False


def valid_palindrome():
    rng = Random(125)
    for _ in range(64):
        half = "".join(rng.choices("ab02", k=rng.randint(1, 21)))
        text = half + rng.choice(("", "0", "b")) + half[::-1]
        if rng.randrange(2):
            index = rng.randrange(len(text))
            text = text[:index] + rng.choice("xyz9") + text[index + 1:]
        decorated = "".join(rng.choice((c, c.upper() + "! ", ":" + c.upper())) for c in text)
        yield [decorated], text == text[::-1]
    yield ["!# <$>?:@'"], True
    yield ["`" * 200_000], True
    yield ["_A"], True
    half = "A1!" * 33_333
    yield [half + "xY" + half[::-1].lower()], False
    yield [half + "X_" + half[::-1].lower()], True


def longest_palindrome():
    for text in words("ab1", 1, 4):
        palindromes = {s for s in substrings(text) if s == s[::-1]}
        longest = max(map(len, palindromes))
        yield [text], sorted(s for s in palindromes if len(s) == longest)
    yield ["a" * 1_000], ["a" * 1_000]
    yield ["a" * 499 + "bb" + "a" * 498 + "1"], ["a" * 498 + "bb" + "a" * 498]
    yield ["abc1" * 250], ["1", "a", "b", "c"]
    yield ["aA0aa"], ["aa"]
    yield ["abacdfgdcaba"], ["aba"]
    yield ["Aa0aA"], ["Aa0aA"]
    yield ["ab" * 500], ["ab" * 499 + "a", "ba" * 499 + "b"]


def count_palindromes():
    for text in words("ab", 1, 6):
        yield [text], sum(s == s[::-1] for s in substrings(text))
    yield ["z" * 1_000], 500_500
    yield ["abc" * 333 + "a"], 1_000
    yield ["ab" * 500], 250_500
    yield ["a" * 499 + "bb" + "a" * 499], 250_002
    yield ["a" * 499 + "bc" + "a" * 499], 249_502
    yield ["abcbaabc"], 13


def string_codec():
    items = ["", "0", "0#", "#", "\\", "\n", "𐐷", "😀", "中文", "e\u0301", "é", '[""]', "9:#"]
    for i, j in product(range(len(items)), repeat=2):
        if (i + j) % 2 == 0:
            values = [items[i], "", items[j], items[i]]
            yield [values], values[:]
    yield [[]], []
    yield [[""] * 200], [""] * 200
    values = [((f"{n}😀:#\\\n\t\0" * 200)[:200]) for n in range(200)]
    yield [values], values[:]
    lengths = (0, 1, 9, 10, 99, 100, 199, 200)
    payload = "12#9:0|\0\x1e\x1f\t\n\r\u2028\u2029é𐐷😀"
    values = [(payload * 12)[:length] for length in lengths] * 25
    yield [values], values[:]


def random_tree(values, rng):
    if not values:
        return None
    split = rng.randrange(len(values))
    return (values[split], random_tree(values[:split], rng),
            random_tree(values[split + 1:], rng))


def encode_tree(root):
    pending = deque([root])
    encoded = []
    while pending:
        node = pending.popleft()
        if node is None:
            encoded.append(None)
        else:
            value, left, right = node
            encoded.append(value)
            pending.extend((left, right))
    while encoded and encoded[-1] is None:
        encoded.pop()
    return encoded


def chain(values, left=False):
    values = iter(values)
    encoded = [next(values)]
    for value in values:
        encoded.extend((value, None) if left else (None, value))
    if left and encoded[-1] is None:
        encoded.pop()
    return encoded


def trees(seed, low=-10, high=10, *, min_size=0):
    rng = Random(seed)
    population = range(low, high + 1)
    for _ in range(64):
        yield random_tree(rng.choices(population, k=rng.randint(min_size, 30)), rng)


def tree_depth(root):
    if root is None:
        return 0
    return 1 + max(tree_depth(root[1]), tree_depth(root[2]))


def max_depth():
    for root in trees(104):
        yield [encode_tree(root)], tree_depth(root)
    yield [[0] * 10_000], 14
    yield [[-100] + [None, 100, -100, None] * 4_999 + [None, 100]], 10_000
    canopy_with_branch = [0] * 8_191 + [None] * 8_191 + [1] + [None, 1] * 1_808
    yield [canopy_with_branch], 1_822


def same_tree():
    for first, second in zip(trees(100, -1, 1), trees(101, -1, 1)):
        yield [encode_tree(first), encode_tree(second)], first == second
        yield [encode_tree(first), encode_tree(first)], True
    yield [[0, None, 0], [0, 0]], False
    skinny = chain([-10_000] * 100)
    yield [skinny, skinny[:]], True
    yield [skinny, skinny[:-1] + [10_000]], False
    yield [skinny, skinny[:-2] + [-10_000]], False
    full = [0] * 100
    yield [full, full[:-1] + [None, 0]], False
    yield [[0, -10_000, 10_000], [0, 10_000, -10_000]], False
    yield [[0], []], False


def mirror(root):
    if root is None:
        return None
    value, left, right = root
    return value, mirror(right), mirror(left)


def invert_tree():
    for root in trees(226, -100, 100):
        yield [encode_tree(root)], encode_tree(mirror(root))
    values = list(range(-100, 100, 2))
    yield [chain(values, left=True)], chain(values)
    yield [chain(values)], chain(values, left=True)
    yield [[-100, 0, 100, None, 0, -100, None, 100, None, None, 0]], [
        -100, 100, 0, None, -100, 0, None, 0, None, None, 100
    ]
    padded = values + [None] * 27
    reflected = [value for depth in range(7)
                 for value in reversed(padded[2 ** depth - 1:2 ** (depth + 1) - 1])]
    yield [values], reflected


def downward_path_sums(root):
    if root is None:
        return
    value, left, right = root
    yield value
    for child in (left, right):
        for path in downward_path_sums(child):
            yield value + path


def path_sum(root):
    value, left, right = root
    left_best = max(downward_path_sums(left), default=0)
    right_best = max(downward_path_sums(right), default=0)
    through_root = value + max(0, left_best) + max(0, right_best)
    return max([through_root] + [path_sum(child) for child in (left, right) if child is not None])


def maximum_path_sum():
    for root in trees(124, min_size=1):
        yield [encode_tree(root)], path_sum(root)
    yield [[-1000, -1000, -999, -1000, -1000, -1000, 1000]], 1000
    yield [[10, 3, 2, 4, 5]], 20
    yield [[4, 5, 6, -100, -100, -100, -100]], 15
    yield [[-10, -20, 15, None, None, -2, 3, 30]], 46
    yield [chain([1000] * 8000 + [-1000] * 10_000 + [1000] * 12_000)], 12_000_000
    yield [[1000] * 30_000], 29_000
    yield [chain([1] * 30_000)], 30_000


def tree_levels(root, levels, depth=0):
    if root is None:
        return
    if len(levels) == depth:
        levels.append([])
    levels[depth].append(root[0])
    for child in root[1:]:
        tree_levels(child, levels, depth + 1)


def level_order():
    for root in trees(102):
        levels = []
        tree_levels(root, levels)
        yield [encode_tree(root)], levels
    values = list(range(-999, 1001))
    yield [values], [values[2 ** level - 1:2 ** (level + 1) - 1] for level in range(11)]
    yield [chain(values)], [[value] for value in values]
    yield [[0, 8, -8, None, 3, -3, None, 10, None, None, -10]], [[0], [8, -8], [3, -3], [10, -10]]
    yield [[0, -1000, -1000, None, 1000, 1000]], [[0], [-1000, -1000], [1000, 1000]]
    canopy = list(range(511, -512, -1))
    branch = [-1000, 1000] * 488 + [-1000]
    level_values = [canopy[2 ** level - 1:2 ** (level + 1) - 1] for level in range(10)]
    yield [canopy + [None] * 1023 + chain(branch)], level_values + [[value] for value in branch]


def tree_codec():
    for root in trees(297, -1000, 1000):
        raw = encode_tree(root)
        yield [raw], raw[:]
    full = [index % 2001 - 1000 for index in range(10_000)]
    yield [full], full[:]
    skinny = chain(full)
    yield [skinny], skinny[:]
    collision_pair = ([0, -1000, -1000, None, 23, -1],
                      [0, -1000, -1000, 23, None, None, -1])
    for raw in collision_pair:
        yield [raw], raw[:]
    comb = [0, -1000, 1] + [None, None, -1000, 1] * 4_998 + [None, None, -1000]
    yield [comb], comb[:]


def descendants(root):
    if root is not None:
        yield root
        for child in root[1:]:
            yield from descendants(child)


def subtree():
    for root, other in zip(trees(572, -2, 2, min_size=1), trees(573, -2, 2, min_size=1)):
        candidates = list(descendants(root))
        subroot = candidates[len(candidates) // 2]
        yield [encode_tree(root), encode_tree(subroot)], True
        yield [encode_tree(root), encode_tree(other)], other in candidates
    yield [chain([1] * 2000), chain([1] * 1000)], True
    yield [chain([1] * 2000), chain([1] * 999 + [2])], False
    yield [chain([1] * 1999 + [2]), chain([1] * 999 + [2])], True
    yield [[1, 1, 1, 1, None, None, 1], [1, None, 1]], True
    yield [[12], [2]], False
    yield [[1, 2], [1, None, 2]], False
    yield [[-10_000], [-10_000, None, 10_000]], False
    wide = [42] + [1] * 1510 + [None] * 24 + [1] * 489
    yield [wide, [1] * 1000], True
    yield [wide, [1] * 999 + [None, 1]], False


def preorder(root):
    if root is not None:
        yield root[0]
        yield from preorder(root[1])
        yield from preorder(root[2])


def inorder(root):
    if root is not None:
        yield from inorder(root[1])
        yield root[0]
        yield from inorder(root[2])


def build_tree():
    rng = Random(105)
    for size in range(1, 65):
        root = random_tree(rng.sample(range(-3000, 3001), size), rng)
        yield [list(preorder(root)), list(inorder(root))], encode_tree(root)
    ascending = list(range(-1500, 1500))
    yield [ascending, ascending[:]], chain(ascending)
    descending = ascending[::-1]
    yield [descending, ascending], chain(descending, left=True)
    zigzag = [ascending[0]]
    for i, value in enumerate(ascending[1:], 1):
        zigzag.extend((None, value) if i % 2 else (value, None))
    yield [ascending, ascending[::2] + ascending[1::2][::-1]], zigzag
    yield [[0, 3000, -21, 43, 17, -3000, 36, -11],
           [3000, 43, -21, 0, -3000, 17, -11, 36]], [
        0, 3000, 17, None, -21, -3000, 36, 43, None, None, None, -11
    ]


def bst_nodes(seed, max_value):
    rng = Random(seed)
    for size in range(1, 65):
        ordered = sorted(rng.sample(range(max_value + 1), size))
        yield ordered, random_tree(ordered, rng)


def validate_bst():
    for _, root in bst_nodes(98, 100):
        value, left, right = root
        yield [encode_tree(root)], True
        if left is not None or right is not None:
            yield [encode_tree((value, right, left))], False
    for root in trees(99, -10, 10, min_size=1):
        order = list(inorder(root))
        yield [encode_tree(root)], order == sorted(set(order))
    yield [[0, -2 ** 31, 2 ** 31 - 1]], True
    yield [[5, 2, 8, None, None, 5, 10]], False
    yield [[5, 2, 8, None, 6, 7, 10]], False
    minimum, maximum = -(2 ** 31), 2 ** 31 - 1
    yield [[minimum, None, maximum, minimum + 1]], True
    yield [[minimum, None, maximum, minimum]], False
    yield [[maximum, minimum, None, None, maximum - 1]], True
    yield [[maximum, minimum, None, None, maximum]], False
    prefix = chain([*range(9998), 10_000])
    yield [prefix + [9999]], True
    yield [prefix + [0]], False


def kth_smallest():
    for ordered, root in bst_nodes(230, 10_000):
        for k in sorted({1, (len(ordered) + 1) // 2, len(ordered)}):
            yield [encode_tree(root), k], ordered[k - 1]
    values = list(range(10_000))
    yield [chain(values[::-1], left=True), 10_000], 9999
    yield [chain(values), 9999], 9998
    raw = [12, 4, 99, None, 8, 15, 10_000, 7, None, None, 23]
    yield [raw, 4], 12
    yield [raw, 5], 15


def path_to(root, target):
    if root is None:
        return []
    if root[0] == target:
        return [target]
    for child in root[1:]:
        path = path_to(child, target)
        if path:
            return [root[0]] + path
    return []


def bst_ancestor():
    rng = Random(235)
    for ordered, root in bst_nodes(236, 999):
        if len(ordered) > 1:
            p, q = rng.sample(ordered, 2)
            q_ancestors = set(path_to(root, q))
            ancestor = next(value for value in reversed(path_to(root, p)) if value in q_ancestors)
            yield [encode_tree(root), p, q], ancestor
    yield [[0, -4, 5, -9, -1, 1, 7], -1, -4], -4
    yield [[0, -4, 5, -9, -1, 1, 7], 7, -9], 0
    yield [[-1_000_000, None, 1_000_000], 1_000_000, -1_000_000], -1_000_000
    yield [[1_000_000, -1_000_000], -1_000_000, 1_000_000], 1_000_000
    yield [[-50, -100, 0, None, -75, -20, 20, -80, None, -30, -10], -10, -30], -20
    deepest_split = chain(range(0, 199_996, 2)) + [199_993, 199_995]
    yield [deepest_split, 199_995, 199_993], 199_994


def base26(number, width=4):
    letters = []
    for _ in range(width):
        number, digit = divmod(number, 26)
        letters.append(ascii_lowercase[digit])
    return "".join(reversed(letters))


def operation_trace(class_name, steps):
    operations, arguments, expected = [class_name], [[]], [None]
    for method, args, result in steps:
        operations.append(method)
        arguments.append(args)
        expected.append(result)
    return [operations, arguments], expected


def trie():
    rng = Random(208)
    pool = list(words("abc", 1, 4))
    for _ in range(48):
        stored = set()
        steps = []
        for _ in range(48):
            word = rng.choice(pool)
            method = rng.choice(("insert", "search", "startsWith"))
            if method == "insert":
                stored.add(word)
                result = None
            elif method == "search":
                result = word in stored
            else:
                result = any(item.startswith(word) for item in stored)
            steps.append((method, [word], result))
        yield operation_trace("Trie", steps)

    long = "a" * 1999 + "b"
    yield operation_trace("Trie", [
        ("startsWith", ["a"], False),
        ("insert", [long], None),
        ("search", [long], True),
        ("search", [long[:-1]], False),
        ("startsWith", [long[:-1]], True),
        ("search", [long[:-1] + "c"], False),
        ("insert", [long[:-1]], None),
        ("search", [long[:-1]], True),
        ("insert", [long], None),
        ("startsWith", [long], True),
    ])

    steps = [("insert", [base26(n) + "z"], None) for n in range(15_000)]
    for n in range(14_998, -1, -1):
        prefix = base26(n) if n % 2 else base26(n) + "y"
        steps.append(("startsWith", [prefix], bool(n % 2)))
    yield operation_trace("Trie", steps)

    stem = "m" * 1920
    long_words = [stem + base26(n) + "z" * 76 for n in range(1850)]
    steps = [("insert", [word], None) for word in long_words]
    for word in (long_words[0], long_words[924], long_words[-1]):
        steps.extend((
            ("search", [word], True),
            ("search", [word[:-1]], False),
            ("startsWith", [word[:-1]], True),
            ("startsWith", [word[:-1] + "y"], False),
        ))
    yield operation_trace("Trie", steps)


def word_dictionary():
    rng = Random(211)
    pool = list(words("abc", 1, 4))
    for _ in range(48):
        stored = set()
        steps = []
        for _ in range(48):
            word = rng.choice(pool)
            if rng.randrange(3) == 0:
                stored.add(word)
                steps.append(("addWord", [word], None))
                continue
            pattern = list(word)
            for i in rng.sample(range(len(word)), rng.randint(0, min(2, len(word)))):
                pattern[i] = "."
            result = any(len(item) == len(pattern) and
                         all(p == "." or p == c for p, c in zip(pattern, item))
                         for item in stored)
            steps.append(("search", ["".join(pattern)], result))
        yield operation_trace("WordDictionary", steps)

    word = "z" * 24 + "a"
    yield operation_trace("WordDictionary", [
        ("search", [".."], False),
        ("addWord", [word], None),
        ("search", [".."], False),
        ("search", ["." + word[1:-1] + "."], True),
        ("search", [word[:-2] + ".."], True),
        ("search", [word[:-1] + "."], True),
        ("search", [word[:-2] + "."], False),
        ("addWord", [word[:-1]], None),
        ("search", [word[:-2] + "."], True),
    ])

    steps = [("addWord", [base26(n) + "a" * 21], None) for n in range(5000)]
    for n in range(2499):
        steps.append(("search", [base26(n) + "a" * 19 + ".."], True))
        steps.append(("search", [base26(n) + "a" * 18 + "..b"], False))
    steps.append(("search", ["a" * 24 + "b"], False))
    yield operation_trace("WordDictionary", steps)

    middle = "m" * 22
    steps = [("addWord", [a + b + middle + "x"], None)
             for a, b in product(ascii_lowercase, repeat=2)]
    steps.extend((
        ("search", [".." + middle + "y"], False),
        ("search", [".." + middle], False),
        ("search", [".." + middle + "x"], True),
        ("addWord", ["zz" + middle + "y"], None),
        ("search", [".." + middle + "y"], True),
    ))
    yield operation_trace("WordDictionary", steps)


def on_board(board, word):
    height, width = len(board), len(board[0])

    def remaining(row, col, rest, used):
        if not rest:
            return True
        for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            i, j = row + di, col + dj
            if (0 <= i < height and 0 <= j < width and (i, j) not in used
                    and board[i][j] == rest[0]):
                if remaining(i, j, rest[1:], used | {(i, j)}):
                    return True
        return False

    return any(board[row][col] == word[0] and remaining(row, col, word[1:], {(row, col)})
               for row, col in product(range(height), range(width)))


def word_search():
    rng = Random(212)
    pool = list(words("abc", 1, 4))
    for _ in range(64):
        width = rng.randint(1, 4)
        board = [rng.choices("abc", k=width) for _ in range(rng.randint(1, 4))]
        dictionary = rng.sample(pool, k=rng.randint(1, 45))
        yield [board, dictionary], [word for word in dictionary if on_board(board, word)]

    board = [[ascii_lowercase[row + col] for col in range(12)] for row in range(12)]
    present = ["a", "ab", "abcdefghij", "jihgfedcba", "mn", "wvu", "z" * 10]
    distractors = ["abcdez" + base26(n) for n in range(30_000 - len(present))]
    yield [board, distractors + present], present[:-1]
    yield [[list("xyz"), list("abc")], ["xa", "yb", "zc", "xb", "xc", "bay", "byx", "xax", "cc"]], [
        "xa", "yb", "zc", "byx"
    ]
    yield [[list("aba"), list("bbb")], ["a", "ab", "aba", "abb", "abba", "abab", "abbba", "abbbbbba"]], [
        "a", "ab", "aba", "abb", "abab", "abbba"
    ]

    board = [[ascii_lowercase[(row + 7 * col) % 26] for col in range(12)] for row in range(12)]
    paths = [(r, c, board[r][c], 1 << (12 * r + c))
             for r, c in product(range(12), repeat=2)]
    found = set()
    while paths and len(found) < 30_000:
        row, col, word, seen = paths.pop()
        if len(word) == 10:
            found.add(word)
            continue
        for i, j in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
            if 0 <= i < 12 and 0 <= j < 12:
                cell = 1 << (12 * i + j)
                if not seen & cell:
                    paths.append((i, j, word + board[i][j], seen | cell))
    dictionary = sorted(found)
    yield [board, dictionary], dictionary[:]


def top_k():
    rng = Random(347)
    for _ in range(64):
        values = rng.sample(range(-10, 11), rng.randint(1, 15))
        count_by_value = {value: rng.randint(1, 5) for value in values}
        ordered = sorted(values, key=count_by_value.get, reverse=True)
        valid = [i for i in range(1, len(ordered))
                 if count_by_value[ordered[i - 1]] > count_by_value[ordered[i]]]
        k = rng.choice(valid + [len(ordered)])
        nums = [value for value in values for _ in range(count_by_value[value])]
        rng.shuffle(nums)
        yield [nums, k], ordered[:k]

    once = list(range(-10_000, 0))
    heavy = list(range(1, 10_001))
    nums = once + heavy * 9
    rng.shuffle(nums)
    yield [nums, 10_000], heavy
    yield [[-10_000, 10_000, -10_000, 10_000, 0, 0, 0], 1], [0]
    pool = list(range(-10_000, 10_001))
    yield [pool, len(pool)], pool[:]
    yield [pool * 4 + pool[:19_994] + [10_000, 10_000], 1], [10_000]


def median_finder():
    rng = Random(295)
    for _ in range(64):
        values = []
        steps = []
        for _ in range(rng.randint(1, 40)):
            if not values or rng.randrange(3):
                value = rng.choice((-100_000, -1, 0, 0, 1, 100_000, rng.randint(-30, 30)))
                steps.append(("addNum", [value], None))
                values.append(value)
            if rng.randrange(2):
                steps.append(("findMedian", [], median(values)))
        steps.extend([("findMedian", [], median(values))] * 2)
        yield operation_trace("MedianFinder", steps)

    values = [0, -100_000, 100_000, -100_000, 100_000, -1, -1, 1, 1]
    medians = [0, -50_000, 0, -50_000, 0, -0.5, -1, -0.5, 0]
    steps = []
    for value, current in zip(values, medians):
        steps.extend((("addNum", [value], None), ("findMedian", [], current)))
    yield operation_trace("MedianFinder", steps)

    magnitudes = list(range(87_501, 100_001))
    rng.shuffle(magnitudes)
    smallest = 100_000
    steps = []
    for i, value in enumerate(magnitudes):
        smallest = min(smallest, value)
        steps.extend((("addNum", [value], None), ("findMedian", [], smallest)))
        if i + 1 < len(magnitudes):
            steps.extend((("addNum", [-value], None), ("findMedian", [], 0)))
    steps.append(("findMedian", [], smallest))
    yield operation_trace("MedianFinder", steps)


CASES = {
    3: longest_distinct,
    424: character_replacement,
    76: minimum_window,
    242: valid_anagram,
    49: group_anagrams,
    20: valid_parentheses,
    125: valid_palindrome,
    5: longest_palindrome,
    647: count_palindromes,
    271: string_codec,
    104: max_depth,
    100: same_tree,
    226: invert_tree,
    124: maximum_path_sum,
    102: level_order,
    297: tree_codec,
    572: subtree,
    105: build_tree,
    98: validate_bst,
    230: kth_smallest,
    235: bst_ancestor,
    208: trie,
    211: word_dictionary,
    212: word_search,
    347: top_k,
    295: median_finder,
}
