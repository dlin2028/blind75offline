"""Generated array, bit manipulation, and dynamic programming cases."""

from itertools import combinations, islice, product
from math import comb, prod
from random import Random


def small_arrays(alphabet, first_length=1, last_length=4):
    for length in range(first_length, last_length + 1):
        for values in product(alphabet, repeat=length):
            yield list(values)


def segments(values):
    for left in range(len(values)):
        for right in range(left + 1, len(values) + 1):
            yield values[left:right]


def subsequences(values):
    for length in range(len(values) + 1):
        yield from combinations(values, length)


def two_sum():
    rng = Random(1)
    for _ in range(90):
        values = rng.choices(range(-15, 16), k=rng.randint(2, 10))
        pairs = {}
        for i, j in combinations(range(len(values)), 2):
            pairs.setdefault(values[i] + values[j], []).append([i, j])
        unique_targets = [target for target, matches in pairs.items() if len(matches) == 1]
        if unique_targets:
            target = rng.choice(unique_targets)
            yield [values, target], pairs[target][0]
    yield [[-10**9, 10**9], 0], [0, 1]
    yield [[0] * 9_998 + [3, 3], 6], [9_998, 9_999]
    yield [list(range(10_000)), 19_997], [9_998, 9_999]
    sparse = [2 * (37 * index % 9_998) + 1 for index in range(9_998)]
    sparse.insert(298, -10**9)
    sparse.append(10**9 - 2)
    yield [sparse, -2], [298, 9_999]

    # Repeated late matches make full pair enumeration exceed the submission budget.
    for offset in (0, 1, 7, 31, 127, 511):
        values = [2 * ((37 * index + offset) % 9_998) - 9_997 for index in range(9_998)]
        yield [values + [-10**9, 500_000_000 + offset], -500_000_000 + offset], [9_998, 9_999]


def stock_profit():
    for prices in small_arrays((0, 2, 7)):
        profit = max((sell - buy for buy, sell in combinations(prices, 2)), default=0)
        yield [prices], max(0, profit)
    yield [[9_999] * 99_998 + [0, 10_000]], 10_000
    yield [[10_000] * 50_000 + [0] * 50_000], 0
    yield [[10_000] + [4_001, 9_998] * 49_999 + [0]], 5_997


def contains_duplicate():
    for values in small_arrays((-1, 0, 1, 2), last_length=3):
        yield [values], len(set(values)) != len(values)
    scattered = [-10**9 + 20_000 * ((33_333 * i) % 100_000) for i in range(100_000)]
    yield [scattered], False
    yield [scattered[:-1] + [scattered[0]]], True


def product_except_self():
    for values in small_arrays((-2, 0, 3), first_length=2):
        yield [values], [prod(values[:i] + values[i + 1:]) for i in range(len(values))]
    values = [-1] * 99_999 + [0]
    yield [values], [0] * 99_999 + [-1]
    yield [[-1] + [1] * 99_999], [1] + [-1] * 99_999
    yield [[-2] + [2] * 30 + [1]], [1 << 30] + [-(1 << 30)] * 30 + [-(1 << 31)]
    yield [[1] * 49_999 + [0, -30] + [1] * 49_999], [0] * 49_999 + [-30] + [0] * 50_000


def max_subarray():
    for values in small_arrays((-5, 0, 3)):
        yield [values], max(map(sum, segments(values)))
    yield [[-10_000] * 100_000], -10_000
    yield [[10_000] * 100_000], 1_000_000_000
    yield [[2, -3, 4, -1] * 25_000], 50_002
    yield [[-10_000] * 49_998 + [9_999, -5_000, 9_999] + [-10_000] * 49_999], 14_998


def max_product_subarray():
    for values in small_arrays((-3, 0, 2)):
        yield [values], max(map(prod, segments(values)))
    yield [[2] * 30], 1 << 30
    yield [[-1] * 9_998 + [-10, 0] + [-1] * 10_000], 10
    yield [[0, -10, -10, 2] * 5_000], 200
    yield [[-2] + [2] * 15 + [1] * 19_969 + [2] * 15], 1 << 30


def shifted(values, offset):
    return values[offset:] + values[:offset]


def rotated_minimum():
    rng = Random(153)
    for length in range(1, 13):
        values = sorted(rng.sample(range(-5_000, 5_001), length))
        for offset in range(length):
            yield [shifted(values, offset)], values[0]
    values = list(range(-5_000, 5_000, 2))
    for offset in (0, 1, 2_500, 4_999):
        yield [shifted(values, offset)], -5_000
    yield [shifted(list(range(-5_000, 0)), 2_501)], -5_000
    yield [shifted(list(range(1, 5_001)), 2_499)], 1


def rotated_search():
    rng = Random(33)
    for length in range(1, 9):
        values = sorted(rng.sample(range(-50, 51), length))
        for offset in range(length):
            nums = shifted(values, offset)
            probes = [*nums, -51, 51]
            if values[-1] - values[0] > length - 1:
                probes.append(next(value for value in range(values[0], values[-1]) if value not in nums))
            for target in probes:
                yield [nums, target], nums.index(target) if target in nums else -1
    nums = shifted(list(range(-5_000, 5_000, 2)), 1)
    for target, expected in ((-5_000, 4_999), (-4_998, 0), (4_998, 4_998), (3, -1)):
        yield [nums, target], expected
    nums = shifted(list(range(-10_000, 10_000, 4)), 4_999)
    for target, expected in ((9_996, 0), (-10_000, 1), (2_000, 3_001), (9_992, 4_999), (9_995, -1)):
        yield [nums, target], expected
    nums = shifted(list(range(-9_996, 10_001, 4)), 2_500)
    for target, expected in ((10_000, 2_499), (-9_996, 2_500), (0, 4_999), (-1, -1)):
        yield [nums, target], expected


def three_sum():
    rng = Random(15)
    for _ in range(96):
        values = rng.choices(range(-10, 11), k=rng.randint(3, 14))
        triples = {tuple(sorted(triple)) for triple in combinations(values, 3) if sum(triple) == 0}
        yield [values], [list(triple) for triple in sorted(triples)]
    yield [[-1, 0, 1] * 1_000], [[-1, 0, 1], [0, 0, 0]]
    # Both signs occur, but the sum of three odd numbers is never zero.
    yield [[2 * value + 1 for value in range(-1_500, 1_500)]], []
    values = [*range(-100, 101), *range(1_000, 3_799)]
    rng.shuffle(values)
    pairs = [(a, b) for a in range(1, 101) for b in range(a + 1, 101 - a)]
    expected = (
        [[-a, 0, a] for a in range(1, 101)]
        + [[-a - b, a, b] for a, b in pairs]
        + [[-b, -a, a + b] for a, b in pairs]
    )
    yield [values], expected
    yield [[-4, -2, 2, 2, 4]], [[-4, 2, 2]]
    yield [[-2, 0, 1]], []
    yield [[-100_000, 100_000, 0, 99_999, 1, -1]], [
        [-100_000, 0, 100_000], [-100_000, 1, 99_999], [-1, 0, 1],
    ]


def container_area():
    for heights in small_arrays((0, 1, 7), first_length=2):
        area = max((j - i) * min(heights[i], heights[j]) for i, j in combinations(range(len(heights)), 2))
        yield [heights], area
    yield [[10_000] + [1] * 99_998 + [10_000]], 999_990_000
    yield [[1, 10_000] + [0] * 99_996 + [10_000, 1]], 999_970_000
    yield [[0, 9, 0, 1, 10, 1, 0, 8, 0]], 48
    heights = [min(index, 99_999 - index) // 5 + 1 for index in range(100_000)]
    yield [heights], 250_045_000


def sum_integers():
    boundaries = (-1_000, -999, -512, -257, -256, -1, 0, 1, 255, 256, 511, 1_000)
    for first, second in product(boundaries, repeat=2):
        yield [first, second], first + second
    for bit in range(2, 8):
        boundary = 1 << bit
        yield [boundary - 1, 1], boundary
        yield [-boundary, boundary], 0
        yield [-boundary, boundary - 1], -1
        yield [1 - boundary, boundary], 1
    yield [341, 682], 1_023
    yield [-682, -683], -1_365


def bit_patterns():
    yield 0
    yield 0xFFFFFFFF
    yield 0x55555555
    yield 0xAAAAAAAA
    for position in range(32):
        bit = 1 << position
        yield bit
        yield 0xFFFFFFFF ^ bit
    rng = Random(191)
    for _ in range(48):
        yield rng.getrandbits(32)


def hamming_weight():
    for value in bit_patterns():
        yield [value], bin(value).count("1")
    for width in range(2, 31):
        ones = (1 << width) - 1
        yield [ones], width
        yield [ones << (32 - width)], width
    yield [0x80018001], 4
    yield [0x01818180], 6


def counting_bits():
    for value in (*range(32), 63, 64, 65, 255, 256, 257, 1_023, 1_024, 1_025, 65_536, 100_000):
        yield [value], [bin(number).count("1") for number in range(value + 1)]


def missing_number():
    rng = Random(268)
    for length in range(1, 15):
        for missing in range(length + 1):
            values = list(range(length + 1))
            values.remove(missing)
            rng.shuffle(values)
            yield [values], missing
    yield [list(range(10_000, 0, -1))], 0
    yield [list(range(9_999, -1, -1))], 10_000
    for length, missing in ((9_997, 1), (9_998, 4_095), (9_999, 8_192), (10_000, 9_999)):
        values = list(range(length + 1))
        values.pop(missing)
        rng.shuffle(values)
        yield [values], missing


def reverse_bits():
    for value in bit_patterns():
        yield [value], int(f"{value:032b}"[::-1], 2)
    yield [0x01234567], 0xE6A2C480
    yield [0x89ABCDEF], 0xF7B3D591
    yield [0x80000001], 0x80000001
    yield [0x00018000], 0x00018000
    yield [0x00FF0020], 0x0400FF00
    yield [0x00810101], 0x80808100


def climbing_stairs():
    for steps in range(1, 46):
        # There are C(steps - twos, twos) orders for any fixed number of two-step moves.
        ways = sum(comb(steps - twos, twos) for twos in range(steps // 2 + 1))
        yield [steps], ways


def min_change(coins, amount):
    # Explore sums by number of coins, so the first visit uses the fewest coins.
    unseen = set(range(1, amount + 1))
    layer = {0}
    count = 0
    while layer:
        if amount in layer:
            return count
        layer = {subtotal + coin for subtotal in layer for coin in coins} & unseen
        unseen.difference_update(layer)
        count += 1
    return -1


def coin_change():
    rng = Random(322)
    for _ in range(96):
        coins = rng.sample(range(1, 24), k=rng.randint(1, 9))
        amount = rng.randrange(61)
        yield [coins, amount], min_change(coins, amount)
    yield [[2, 4, 8, 16, 2**31 - 1], 9_999], -1
    yield [[1, 9_999, 2**31 - 1], 10_000], 2
    yield [list(range(411, 399, -1)), 10_000], 25
    yield [list(range(412, 400, -1)), 10_000], -1
    yield [[1], 10_000], 10_000


def increasing_subsequence():
    rng = Random(300)
    for _ in range(96):
        values = rng.choices(range(-9, 10), k=rng.randint(1, 11))
        longest = max(
            len(sequence) for sequence in subsequences(values)
            if all(a < b for a, b in zip(sequence, sequence[1:]))
        )
        yield [values], longest
    yield [list(range(2_500))], 2_500
    yield [list(range(2_499, -1, -1))], 1
    yield [[10_000, -10_000, 0, 0, 1] * 500], 4
    values = [0] + [value for i in range(1, 1_250) for value in (10_000, i)] + [9_999]
    yield [values], 1_251
    yield [[5, 1, 4, 2, 3]], 3


def common_subsequence():
    rng = Random(1143)
    for _ in range(96):
        first = "".join(rng.choices("abc", k=rng.randint(1, 9)))
        second = "".join(rng.choices("abc", k=rng.randint(1, 9)))
        common = set(subsequences(first)) & set(subsequences(second))
        yield [first, second], max(map(len, common))
    yield ["a" * 1_000, "b" * 1_000], 0
    yield ["a" * 500 + "b" * 500, "b" * 500 + "a" * 500], 500
    yield ["ab" * 500, "ba" * 500], 999
    yield ["z" * 1_000, "z" * 1_000], 1_000
    yield ["az", "z" + "a" * 999], 1
    yield ["z" + "a" * 999, "az"], 1
    yield ["aaab", "baaa"], 3


def segmentable(text, words):
    # Enumerate all cut positions for short strings rather than depending on a greedy split.
    for cuts in subsequences(range(1, len(text))):
        boundaries = (0,) + cuts + (len(text),)
        if all(text[a:b] in words for a, b in zip(boundaries, boundaries[1:])):
            return True
    return False


def word_break():
    rng = Random(139)
    vocabulary = ["".join(word) for word in product("ab", repeat=3)]
    vocabulary += ["a", "b", "aa", "ab", "ba", "bb"]
    for _ in range(96):
        text = "".join(rng.choices("ab", k=rng.randint(1, 10)))
        words = rng.sample(vocabulary, k=rng.randint(1, len(vocabulary)))
        yield [text, words], segmentable(text, set(words))
    prefixes = ["a" * length for length in range(1, 21)]
    distractors = ["".join(word) for word in product("bcdefghijk", repeat=3)][:980]
    yield ["a" * 299 + "z", prefixes + distractors], False
    yield ["a" * 299 + "z", prefixes + distractors[:-1] + ["az"]], True
    unit = "abcdefghijklmnopqrst"
    prefix = unit[:17]
    decoys = [prefix + "".join(suffix) for suffix in islice(product(unit, repeat=3), 998)]
    words = [prefix, *decoys, unit]
    yield [unit * 15, words], True
    yield [unit * 7 + unit[:-1] + "z" + unit * 7, words], False


def ordered_sums(values, target):
    # For small targets, enumerate possible ordered compositions by length.
    applicable = [value for value in values if value <= target]
    if not applicable:
        return 0
    return sum(
        sum(sequence) == target
        for length in range(1, target // min(applicable) + 1)
        for sequence in product(applicable, repeat=length)
    )


def combination_sum():
    rng = Random(377)
    for _ in range(96):
        values = rng.sample(range(1, 10), k=rng.randint(1, 4))
        target = rng.randint(1, 7)
        yield [values, target], ordered_sums(values, target)
    yield [list(range(801, 1_001)), 1_000], 1
    yield [list(range(500, 700)), 1_000], 1
    yield [list(range(501, 701)), 1_000], 0
    yield [[1, 1_000], 1_000], 2
    yield [[1, 2], 45], 1_836_311_903
    yield [[*range(1_000, 801, -1), 7], 1_000], 435
    yield [[997, *range(4, 800, 4)], 999], 0


def robbery_amount(values, circular):
    best = 0
    for houses in subsequences(range(len(values))):
        if any(right - left == 1 for left, right in zip(houses, houses[1:])):
            continue
        if circular and len(houses) > 1 and houses[-1] - houses[0] == len(values) - 1:
            continue
        best = max(best, sum(values[index] for index in houses))
    return best


def house_robber():
    for values in small_arrays((0, 1, 4), last_length=5):
        yield [values], robbery_amount(values, circular=False)
    yield [[400] * 100], 20_000
    yield [[400, 0] * 24 + [400, 0, 0, 400] + [0, 400] * 24], 20_000


def house_robber_circular():
    for values in small_arrays((0, 1, 4), last_length=5):
        yield [values], robbery_amount(values, circular=True)
    yield [[1_000] * 100], 50_000
    yield [[1_000] + [0] * 98 + [1_000]], 1_000
    values = [1] * 100
    values[0], values[3], values[96], values[99] = 1_000, 900, 800, 999
    yield [values], 2_746
    yield [values[::-1]], 2_746


def decode_count(text):
    alphabet = set(map(str, range(1, 27)))
    count = 0
    for cuts in subsequences(range(1, len(text))):
        boundaries = (0,) + cuts + (len(text),)
        if all(text[a:b] in alphabet for a, b in zip(boundaries, boundaries[1:])):
            count += 1
    return count


def decode_ways():
    rng = Random(91)
    for _ in range(96):
        text = "".join(rng.choices("0011122267", k=rng.randint(1, 10)))
        yield [text], decode_count(text)
    for digit in range(10):
        yield [str(digit)], int(digit != 0)
    for number in range(100):
        text = f"{number:02}"
        yield [text], decode_count(text)
    for text in ("100", "1010", "230", "301", "2610"):
        yield [text], decode_count(text)
    yield ["1" * 45], 1_836_311_903
    yield ["10" * 50], 1
    yield ["1" * 45 + "0" * 55], 0
    yield ["3" * 99 + "0"], 0
    yield ["1110" * 25], 1 << 25
    yield ["227" * 30 + "7" * 10], 1 << 30


def unique_paths():
    for rows, columns in product(range(1, 11), repeat=2):
        yield [rows, columns], comb(rows + columns - 2, rows - 1)
    for rows, columns in ((1, 100), (100, 1), (100, 3), (100, 7), (7, 100), (17, 18), (69, 8), (8, 69)):
        yield [rows, columns], comb(rows + columns - 2, rows - 1)


def reachable(values):
    positions = {0}
    for index, jump in enumerate(values):
        if index in positions:
            positions.update(range(index + 1, min(len(values), index + jump + 1)))
    return len(values) - 1 in positions


def jump_game():
    for values in small_arrays((0, 1, 2), last_length=5):
        yield [values], reachable(values)
    yield [[0, 100_000]], False
    yield [[100_000] + [0] * 9_999], True
    yield [[1] * 9_999 + [0]], True
    yield [[1] * 9_998 + [0, 100_000]], False
    yield [[3, 0, 4, 0, 0, 0, 0]], True
    barrier = list(range(9_998, -1, -1)) + [100_000]
    yield [barrier], False
    escaped = barrier.copy()
    escaped[-3] = 2
    yield [escaped], True


CASES = {
    1: two_sum,
    121: stock_profit,
    217: contains_duplicate,
    238: product_except_self,
    53: max_subarray,
    152: max_product_subarray,
    153: rotated_minimum,
    33: rotated_search,
    15: three_sum,
    11: container_area,
    371: sum_integers,
    191: hamming_weight,
    338: counting_bits,
    268: missing_number,
    190: reverse_bits,
    70: climbing_stairs,
    322: coin_change,
    300: increasing_subsequence,
    1143: common_subsequence,
    139: word_break,
    377: combination_sum,
    198: house_robber,
    213: house_robber_circular,
    91: decode_ways,
    62: unique_paths,
    55: jump_game,
}
