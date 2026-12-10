"""Run a submission and its case adapters in a separate Python process."""

import json
import sys
import tokenize
import traceback
from collections import Counter, defaultdict, deque
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from itertools import chain
from pathlib import Path
from typing import List, Optional


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Node:
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = [] if neighbors is None else neighbors


def make_list(values):
    head = None
    for value in reversed(values):
        head = ListNode(value, head)
    return head


def make_cycle(spec):
    values, position = spec
    head = make_list(values)
    if position >= 0:
        nodes = []
        node = head
        while node is not None:
            nodes.append(node)
            node = node.next
        nodes[-1].next = nodes[position]
    return head


def list_nodes(head):
    seen = set()
    while head is not None:
        if id(head) in seen:
            raise ValueError("The returned linked list contains a cycle.")
        seen.add(id(head))
        yield head
        head = head.next


def read_list(head):
    return [node.val for node in list_nodes(head)]


def list_validator(problem, args):
    if problem.get("relink") == "merge":
        original = {id(node): (node, node.val) for head in args for node in list_nodes(head)}

        def validate(head):
            nodes = list(list_nodes(head))
            if {id(node): (node, node.val) for node in nodes} != original:
                raise ValueError("Merge the original nodes by changing their next pointers.")
            return [node.val for node in nodes]

        return validate

    if problem.get("relink") == "reorder":
        nodes = list(list_nodes(args[0]))
        order = []
        for left in range(len(nodes) // 2):
            order.extend((nodes[left], nodes[-left - 1]))
        if len(nodes) % 2:
            order.append(nodes[len(nodes) // 2])
        original = [(node, node.val) for node in order]

        def validate(head):
            nodes = list(list_nodes(head))
            if [(node, node.val) for node in nodes] != original:
                raise ValueError("Reorder the original nodes without changing their values.")
            return [node.val for node in nodes]

        return validate

    return None


def make_tree(values):
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    parents = deque([root])
    for index in range(1, len(values), 2):
        parent = parents.popleft()
        for side, value in zip(("left", "right"), values[index:index + 2]):
            if value is not None:
                child = TreeNode(value)
                setattr(parent, side, child)
                parents.append(child)
    return root


def read_tree(root):
    values, seen = [], set()
    pending = deque([root])
    while pending:
        node = pending.popleft()
        if node is None:
            values.append(None)
            continue
        if id(node) in seen:
            raise ValueError("The returned tree contains a cycle or a shared child.")
        seen.add(id(node))
        values.append(node.val)
        pending.extend((node.left, node.right))
    while values and values[-1] is None:
        values.pop()
    return values


def find_bst_node(root, value):
    while root is not None and root.val != value:
        root = root.left if value < root.val else root.right
    return root


def make_graph(adjacency):
    if not adjacency:
        return None
    nodes = [Node(value) for value in range(1, len(adjacency) + 1)]
    for node, neighbors in zip(nodes, adjacency):
        node.neighbors = [nodes[value - 1] for value in neighbors]
    return nodes[0]


def graph_nodes(root):
    pending = [] if root is None else [root]
    by_label = {}
    while pending:
        node = pending.pop()
        if node.val in by_label:
            if by_label[node.val] is not node:
                raise ValueError("The returned graph has multiple nodes with the same label.")
            continue
        by_label[node.val] = node
        pending.extend(node.neighbors)
    return by_label


def read_graph(root, originals):
    nodes = graph_nodes(root)
    if any(id(node) in originals for node in nodes.values()):
        raise ValueError("The result contains nodes from the input graph. Return a deep copy.")
    if root is not None and root.val != 1:
        raise ValueError("Return the clone of the starting node.")
    if set(nodes) != set(range(1, len(nodes) + 1)):
        raise ValueError("The returned graph has incorrect node labels.")
    return [sorted(neighbor.val for neighbor in nodes[label].neighbors) for label in sorted(nodes)]


def identical(value):
    return value


INPUT_ADAPTERS = {
    None: identical,
    "tree": make_tree,
    "list": make_list,
    "lists": lambda rows: [make_list(row) for row in rows],
    "cycle": make_cycle,
    "graph": make_graph,
}

OUTPUT_ADAPTERS = {None: identical, "tree": read_tree, "list": read_list}


def solution_case(problem, namespace, raw_arguments):
    args = deepcopy(raw_arguments)
    for index, adapter in enumerate(problem.get("inputs", [])):
        if adapter == "bst_value":
            args[index] = find_bst_node(args[0], args[index])
        else:
            args[index] = INPUT_ADAPTERS[adapter](args[index])

    method = getattr(namespace["Solution"](), problem["method"])
    output = problem.get("output")
    originals = {}
    if output == "graph":
        originals = {id(node): node for node in graph_nodes(args[0]).values()}
    validate_list = list_validator(problem, args)
    actual = method(*args)
    if "mutation" in problem:
        if actual is not None:
            raise ValueError("Modify the input in place and return None.")
        actual = args[problem["mutation"]]
    if validate_list is not None:
        return validate_list(actual)
    if output == "graph":
        return read_graph(actual, originals)
    if output == "node_value":
        if actual is None or find_bst_node(args[0], actual.val) is not actual:
            raise ValueError("Return a node from the input tree.")
        return actual.val
    return OUTPUT_ADAPTERS[output](actual)


def operation_case(problem, namespace, raw_arguments):
    operations, arguments = deepcopy(raw_arguments)
    instance = namespace[problem["class_name"]](*arguments[0])
    return [None] + [getattr(instance, name)(*args) for name, args in zip(operations[1:], arguments[1:])]


def tree_codec_case(problem, namespace, raw_arguments):
    codec = namespace[problem["class_name"]]
    data = codec().serialize(make_tree(raw_arguments[0]))
    if not isinstance(data, str):
        raise TypeError("serialize must return a string.")
    return read_tree(codec().deserialize(data))


def string_codec_case(problem, namespace, raw_arguments):
    codec = namespace[problem["class_name"]]
    data = codec().encode(deepcopy(raw_arguments[0]))
    if not isinstance(data, str):
        raise TypeError("encode must return a string.")
    return codec().decode(data)


MODES = {
    "solution": solution_case,
    "operations": operation_case,
    "tree_codec": tree_codec_case,
    "string_codec": string_codec_case,
}


def comparable(value):
    if isinstance(value, (list, tuple)):
        return tuple(comparable(item) for item in value)
    if value is None or isinstance(value, (str, int, float, bool)):
        kind = "number" if type(value) in (float, int) else type(value).__name__
        return kind, value
    raise TypeError(f"Cannot compare a result of type {type(value).__name__}.")


def matches_alien(actual, expected, args):
    if not isinstance(actual, str):
        return False
    if expected == "":
        return actual == ""
    words = args[0]
    ranks = {letter: index for index, letter in enumerate(actual)}
    if set(ranks) != set("".join(words)) or len(ranks) != len(actual):
        return False
    reordered = [tuple(ranks[letter] for letter in word) for word in words]
    return reordered == sorted(reordered)


def matches(problem, actual, expected, args):
    comparison = problem.get("compare", "exact")
    if comparison == "alien":
        return matches_alien(actual, expected, args)
    if comparison == "any_of":
        return any(comparable(actual) == comparable(option) for option in expected)
    if comparison in ("unordered", "nested_unordered"):
        if not isinstance(actual, (list, tuple)):
            return False
        if comparison == "nested_unordered":
            return Counter(frozenset(Counter(map(comparable, row)).items()) for row in actual) == Counter(
                frozenset(Counter(map(comparable, row)).items()) for row in expected
            )
        return Counter(map(comparable, actual)) == Counter(map(comparable, expected))
    if problem.get("output") == "graph":
        expected = [sorted(row) for row in expected]
    return comparable(actual) == comparable(expected)


class CapturedOutput:
    limit = 2000
    encoding = "utf-8"

    def __init__(self):
        self.text = ""
        self.truncated = False

    def write(self, text):
        remaining = self.limit - len(self.text)
        self.text += text[:remaining]
        self.truncated |= len(text) > remaining
        return len(text)

    def flush(self):
        pass

    def display(self):
        return self.text + ("\n… output truncated" if self.truncated else "")


def display(value):
    try:
        text = json.dumps(value, ensure_ascii=False)
    except (TypeError, ValueError, OverflowError):
        text = repr(value)
    return text if len(text) <= 600 else text[:600] + "…"


def error_details(error, source):
    if isinstance(error, SyntaxError):
        return "".join(traceback.format_exception_only(type(error), error)).strip()
    frames = traceback.extract_tb(error.__traceback__)
    user_frames = [frame for frame in frames if frame.filename == str(source)]
    formatted = traceback.format_list(user_frames[-8:])
    return "".join(formatted + traceback.format_exception_only(type(error), error)).strip()[:2000]


def run(payload, generated=()):
    problem = payload["problem"]
    examples_only = payload.get("examples_only", False)
    cases = problem["cases"]
    if examples_only:
        cases = cases[:2]
    else:
        cases = chain(cases, generated)
    source = Path(payload["source"])
    namespace = {
        "__name__": "__solution__", "__file__": str(source),
        "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node,
        "List": List, "Optional": Optional, "Counter": Counter, "defaultdict": defaultdict, "deque": deque,
    }
    setup_output = CapturedOutput()
    try:
        with tokenize.open(source) as handle:
            compiled = compile(handle.read(), str(source), "exec")
        with redirect_stdout(setup_output), redirect_stderr(setup_output):
            exec(compiled, namespace)
    except MemoryError:
        return {"memory_exceeded": True}
    except BaseException as error:
        return {"error": error_details(error, source), "stdout": setup_output.display()}

    results = []
    evaluate = MODES[problem.get("mode", "solution")]
    for args, expected in cases:
        captured = CapturedOutput()
        case = {}
        try:
            with redirect_stdout(captured), redirect_stderr(captured):
                actual = evaluate(problem, namespace, args)
                case["passed"] = matches(problem, actual, expected, args)
                if not case["passed"]:
                    case["actual"] = display(actual)
        except MemoryError:
            return {"memory_exceeded": True}
        except BaseException as error:
            case.update(passed=False, error=error_details(error, source))
        if not case["passed"]:
            case.update(input=display(args), expected=display(expected))
        case["stdout"] = captured.display()
        results.append(case)
        if not case["passed"] and not examples_only:
            break
    return {"results": results, "stdout": setup_output.display()}


if __name__ == "__main__":
    # Isolated Python excludes the script directory. Load trusted judge modules
    # from here, then restore the isolated path before importing the solution.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from judge_memory import peak_memory

    request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    generated = ()
    if not request["examples_only"]:
        from judge_cases import SUITES

        generated = SUITES[request["problem"]["id"]]()
    sys.path.pop(0)

    if sys.version_info >= (3, 11):
        sys.setrecursionlimit(100_100)
    response = run(request, generated)
    if peak_memory() > request["memory_limit"]:
        response = {"memory_exceeded": True}
    Path(sys.argv[2]).write_text(json.dumps(response), encoding="utf-8")
