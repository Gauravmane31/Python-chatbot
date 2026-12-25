"""Upgrade the original 120 (py001-py120) and added 62 (py446-py507) curated entries.

Preserves stable IDs and original questions while:
- Mapping all categories to the 16 canonical categories.
- Fixing 3 AST syntax errors (py066, py487, py500) and weak placeholder examples.
- Enriching metadata: subcategory, topic, alternative_phrasings, short/detailed/beginner
  explanations, expected_output, code_explanation, common_mistakes, prerequisites,
  related_ids, time_complexity, comparison_table, source, python_version, quality_status.
"""

from __future__ import annotations
import json
from pathlib import Path

from .schema import LEGACY_CATEGORY_MAP, SOURCES, DIFFICULTIES

# Per-ID explicit overrides: fixes syntax errors, weak code, category refinements,
# enriches key foundational entries with comparison tables, prerequisites, mistakes, etc.
OVERRIDES: dict[str, dict] = {
    "py012": {
        "code_example": "age, name = 22, 'Ada'\nif age >= 18 and bool(name):\n    print('Eligible:', name)",
        "expected_output": "Eligible: Ada",
    },
    "py051": {
        "code_example": "def set_age(age):\n    if age < 0:\n        raise ValueError('Age cannot be negative')\n    return age\n\ntry:\n    set_age(-3)\nexcept ValueError as e:\n    print('Caught:', e)",
        "expected_output": "Caught: Age cannot be negative",
    },
    "py054": {
        "code_example": "def risky():\n    raise ValueError('bad input')\n\ntry:\n    risky()\nexcept ValueError as exc:\n    print('Handled specifically:', exc)",
        "expected_output": "Handled specifically: bad input",
    },
    "py065": {"category": "Modules & Packages", "subcategory": "Packages", "topic": "Python packages",
              "code_example": "# Package layout:\n# mypackage/\n#   __init__.py\n#   feature.py\n# Usage: from mypackage import feature\nimport collections.abc as abc\nprint('Package:', abc.__package__)",
              "expected_output": "Package: collections",
              "code_validation": "non_runnable_example"},
    "py079": {"category": "Data Science & ML", "subcategory": "scikit-learn", "topic": "scikit-learn estimator API",
              "code_example": "# Conceptual scikit-learn estimator flow:\n# model.fit(X_train, y_train)\n# preds = model.predict(X_test)\nprint('Estimators share fit(), predict(), and/or transform().')",
              "expected_output": "Estimators share fit(), predict(), and/or transform().",
              "code_validation": "non_runnable_example",
              "source": SOURCES["sklearn"], "quality_status": "needs_review"},
    "py084": {
        "code_example": "n = 5\nresult = [x * x for x in range(n)]  # O(n) extra space\nprint(result)",
        "expected_output": "[0, 1, 4, 9, 16]",
        "time_complexity": "O(n) space",
    },
    "py086": {
        "code_example": "def binary_search(items, target):\n    left, right = 0, len(items) - 1\n    while left <= right:\n        mid = (left + right) // 2\n        if items[mid] == target:\n            return mid\n        if items[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1\n\nprint(binary_search([1, 3, 5, 7, 9], 7))",
        "expected_output": "3",
        "time_complexity": "O(log n) time, O(1) space",
    },
    "py087": {
        "code_example": "def bubble_sort(a):\n    n = len(a)\n    for i in range(n):\n        for j in range(n - i - 1):\n            if a[j] > a[j + 1]:\n                a[j], a[j + 1] = a[j + 1], a[j]\n    return a\n\nprint(bubble_sort([5, 1, 4, 2]))",
        "expected_output": "[1, 2, 4, 5]",
        "time_complexity": "O(n²) worst/avg, O(1) space",
    },
    "py088": {
        "code_example": "def selection_sort(a):\n    n = len(a)\n    for i in range(n):\n        j = min(range(i, n), key=a.__getitem__)\n        a[i], a[j] = a[j], a[i]\n    return a\n\nprint(selection_sort([5, 1, 4, 2]))",
        "expected_output": "[1, 2, 4, 5]",
        "time_complexity": "O(n²) all cases, O(1) space",
    },
    "py089": {
        "code_example": "def insertion_sort(a):\n    for i in range(1, len(a)):\n        key = a[i]\n        j = i - 1\n        while j >= 0 and a[j] > key:\n            a[j + 1] = a[j]\n            j -= 1\n        a[j + 1] = key\n    return a\n\nprint(insertion_sort([5, 1, 4, 2]))",
        "expected_output": "[1, 2, 4, 5]",
        "time_complexity": "O(n²) worst, O(n) best (nearly sorted), O(1) space",
    },
    "py090": {
        "code_example": "text = 'racecar'\nprint(text == text[::-1])",
        "expected_output": "True",
        "time_complexity": "O(n)",
    },
    "py091": {
        "code_example": "items = [1, 2, 3, 4]\nprint(items[::-1], list(reversed(items)))",
        "expected_output": "[4, 3, 2, 1] [4, 3, 2, 1]",
    },
    "py092": {
        "code_example": "items = [4, 1, 9, 2]\nprint(max(items))",
        "expected_output": "9",
    },
    "py093": {
        "code_example": "items = [3, 1, 2, 1, 3, 4]\nprint(list(dict.fromkeys(items)))  # preserves order",
        "expected_output": "[3, 1, 2, 4]",
    },
    "py094": {
        "code_example": "from collections import Counter\nwords = ['py', 'ai', 'py', 'ml', 'py']\nprint(dict(Counter(words)))",
        "expected_output": "{'py': 3, 'ai': 1, 'ml': 1}",
    },
    "py105": {
        "code_example": "data = {'a': 1, 'b': 2}\nfor key, value in data.items():\n    print(key, value)",
        "expected_output": "a 1\nb 2",
    },
    "py113": {
        "code_example": "try:\n    try:\n        int('bad')\n    except ValueError as err:\n        raise RuntimeError('parse failed') from err\nexcept RuntimeError as exc:\n    print(type(exc).__name__, 'caused by', type(exc.__cause__).__name__)",
        "expected_output": "RuntimeError caused by ValueError",
    },
    "py115": {
        "code_example": "from pathlib import Path\np = Path('folder') / 'report.txt'\nprint(p.name, p.suffix, p.stem)",
        "expected_output": "report.txt .txt report",
    },
    "py119": {"category": "Data Science & ML", "subcategory": "Pandas", "topic": "Pandas GroupBy",
              "code_example": "# Conceptual — requires pandas:\n# df.groupby('category')['sales'].sum()\nprint('groupby() splits data, applies aggregation, and combines results.')",
              "expected_output": "groupby() splits data, applies aggregation, and combines results.",
              "code_validation": "non_runnable_example",
              "source": SOURCES["pandas"], "quality_status": "needs_review"},
    "py120": {
        "code_example": "n = 12\ndivisors = [i for i in range(1, n + 1) if n % i == 0]\nprint(divisors)",
        "expected_output": "[1, 2, 3, 4, 6, 12]",
    },
    "py478": {
        "code_example": "try:\n    try:\n        int('x')\n    except ValueError as exc:\n        raise RuntimeError('conversion failed') from exc\nexcept RuntimeError as err:\n    print(err, '| cause:', type(err.__cause__).__name__)",
        "expected_output": "conversion failed | cause: ValueError",
    },
    "py486": {
        "code_example": "# Inside a package (e.g. mypkg/sub.py):\n# from . import helper\n# from ..common import utils\nprint('Relative imports use leading dots inside importable packages.')",
        "expected_output": "Relative imports use leading dots inside importable packages.",
        "code_validation": "non_runnable_example",
    },
    "py488": {
        "code_example": "import tomllib\ncfg = tomllib.loads(\"[project]\\nname = 'demo'\\nversion = '0.1.0'\")\nprint(cfg['project'])",
        "expected_output": "{'name': 'demo', 'version': '0.1.0'}",
        "python_version": "Python 3.11+ (tomllib in stdlib)",
    },
    "py001": {
        "category": "Python Fundamentals", "subcategory": "Introduction", "topic": "Introduction to Python",
        "beginner_explanation": "Python is a beginner-friendly programming language designed to read almost like plain English. You can use it for websites, data analysis, automation, and AI.",
        "explanation": "Python is dynamically typed, garbage-collected, and supports procedural, object-oriented, and functional programming styles. CPython compiles source code to bytecode and executes it on the Python virtual machine.",
        "expected_output": "Hello, Python",
        "code_explanation": "print() sends the string literal 'Hello, Python' to standard output.",
        "common_mistakes": ["Confusing Python 2 syntax (print without parentheses) with Python 3.", "Mixing tabs and spaces in indentation."],
        "related_ids": ["py446", "py002", "py003"],
        "alternative_phrasings": ["Introduce Python", "Why is Python popular?", "What is Python programming language?", "python kya hai"],
    },
    "py002": {
        "category": "Python Fundamentals", "subcategory": "Variables", "topic": "Variables and naming",
        "beginner_explanation": "Think of a variable as a name tag stuck onto a value so you can refer to it later.",
        "explanation": "In Python, assignment binds a name to an object reference—no explicit type declaration is needed. Follow PEP 8 snake_case naming and avoid shadowing built-ins like list, str, or id.",
        "code_example": "name = 'Ada'\nage = 28\nprint(f'{name} is {age}')",
        "expected_output": "Ada is 28",
        "common_mistakes": ["Starting variable names with digits (e.g. 2fast).", "Shadowing built-in names such as list = [1, 2]."],
        "prerequisites": ["py001"], "related_ids": ["py003", "py024", "py447"],
        "source": SOURCES["pep8"],
    },
    "py003": {
        "category": "Python Fundamentals", "subcategory": "Data Types", "topic": "Built-in data types",
        "explanation": "Core built-in types include numeric (int, float, complex), boolean (bool), text (str), sequences (list, tuple, range), mappings (dict), sets (set, frozenset), binary (bytes, bytearray), and NoneType.",
        "code_example": "values = [42, 3.14, 'hi', True, None, [1, 2], {'a': 1}]\nprint([type(v).__name__ for v in values])",
        "expected_output": "['int', 'float', 'str', 'bool', 'NoneType', 'list', 'dict']",
        "common_mistakes": ["Remembering bool is a subclass of int (True == 1, False == 0).", "Using == None instead of is None."],
        "prerequisites": ["py002"], "related_ids": ["py004", "py448", "py451"],
    },
    "py004": {
        "category": "Python Fundamentals", "subcategory": "Type Conversion", "topic": "Type conversion (casting)",
        "explanation": "Use constructor functions like int(), float(), str(), bool(), list(), tuple(), and set() to convert values explicitly. int('12.5') raises ValueError—parse as float first if needed.",
        "code_example": "print(int('42') + 8)\nprint(int(float('12.9')))",
        "expected_output": "50\n12",
        "common_mistakes": ["Calling int('3.14') directly raises ValueError.", "Assuming input() returns an int—it always returns str."],
        "prerequisites": ["py003"], "related_ids": ["py006"],
    },
    "py007": {"category": "Control Flow", "subcategory": "Conditionals", "topic": "if, elif, and else",
              "code_example": "score = 82\nif score >= 90:\n    grade = 'A'\nelif score >= 80:\n    grade = 'B'\nelse:\n    grade = 'C'\nprint(grade)",
              "expected_output": "B", "prerequisites": ["py012"], "related_ids": ["py451", "py474"]},
    "py008": {
        "category": "Control Flow", "subcategory": "Loops", "topic": "for vs while loops",
        "comparison_table": {
            "headers": ["Feature", "for loop", "while loop"],
            "rows": [
                ["Best for", "Iterating over a known iterable or range", "Repeating while a condition stays true"],
                ["Termination", "Ends when iterable is exhausted", "Ends when condition becomes False or break"],
                ["Risk", "Rarely infinite unless iterable is infinite", "Easy to create an infinite loop if state never updates"],
            ],
        },
        "code_example": "for i in range(3):\n    print('for', i)\nn = 0\nwhile n < 2:\n    print('while', n)\n    n += 1",
        "expected_output": "for 0\nfor 1\nfor 2\nwhile 0\nwhile 1",
        "alternative_phrasings": ["for vs while", "difference between for loop and while loop", "when to use for vs while in Python"],
    },
    "py009": {"category": "Control Flow", "subcategory": "Loop Control", "topic": "break statement",
              "code_example": "for n in range(5):\n    if n == 3:\n        break\n    print(n)", "expected_output": "0\n1\n2"},
    "py010": {"category": "Control Flow", "subcategory": "Loop Control", "topic": "continue statement",
              "code_example": "for n in range(5):\n    if n == 2:\n        continue\n    print(n)", "expected_output": "0\n1\n3\n4"},
    "py011": {"category": "Control Flow", "subcategory": "Loop Control", "topic": "pass statement",
              "code_example": "def placeholder():\n    pass\n\nprint(placeholder())", "expected_output": "None"},
    "py015": {
        "category": "Data Structures", "subcategory": "Lists", "topic": "Python lists",
        "beginner_explanation": "A list is an ordered, changeable collection written with square brackets, like a shopping list you can add to or edit.",
        "explanation": "Lists are dynamic arrays of object references. They preserve insertion order, allow duplicates, support mixed types, and allow O(1) indexed access and amortized O(1) append.",
        "code_example": "fruits = ['apple', 'banana']\nfruits.append('cherry')\nprint(fruits, fruits[0])",
        "expected_output": "['apple', 'banana', 'cherry'] apple",
        "time_complexity": "Index: O(1) | Append: amortized O(1) | Insert/Delete middle: O(n) | Search: O(n)",
        "common_mistakes": ["Modifying a list while iterating over it directly.", "Using a list as a default function argument."],
        "prerequisites": ["py002", "py003"], "related_ids": ["py018", "py016", "py017", "py104", "py508"],
        "alternative_phrasings": ["What is a list in Python?", "Explain Python lists", "How do Python lists work?", "list kya hoti hai python me"],
    },
    "py018": {
        "category": "Data Structures", "subcategory": "Tuples", "topic": "Python tuples",
        "beginner_explanation": "A tuple is like a locked list: ordered items grouped together that cannot be reassigned after creation.",
        "explanation": "Tuples are immutable sequences, typically used for fixed records, multiple return values, and dictionary keys (when all elements are hashable). A single-element tuple requires a trailing comma: (42,).",
        "code_example": "point = (3, 4)\nx, y = point\nsingle = (42,)\nprint(x, y, type(single).__name__)",
        "expected_output": "3 4 tuple",
        "common_mistakes": ["Writing (42) instead of (42,)—without the comma it is just an int.", "Thinking a tuple containing a mutable list makes the list immutable."],
        "prerequisites": ["py015"], "related_ids": ["py015", "py508", "py024"],
    },
    "py021": {
        "category": "Data Structures", "subcategory": "Dictionaries", "topic": "Python dictionaries",
        "explanation": "Dictionaries map unique hashable keys to values using a hash table. Since Python 3.7, dicts officially guarantee insertion order. Lookup, insertion, and deletion are O(1) on average.",
        "code_example": "user = {'name': 'Ada', 'role': 'engineer'}\nuser['level'] = 'senior'\nprint(user['name'], list(user.keys()))",
        "expected_output": "Ada ['name', 'role', 'level']",
        "time_complexity": "Lookup/Insert/Delete: O(1) average, O(n) worst case",
        "common_mistakes": ["Using mutable objects (lists/dicts) as dictionary keys.", "Raising KeyError by indexing d[key] when d.get(key) is safer."],
        "prerequisites": ["py003"], "related_ids": ["py022", "py105", "py106", "py453"],
        "alternative_phrasings": ["What is a dict?", "How do dictionaries work in Python?", "dictionery in python", "explain hashmap dictionary in python"],
    },
    "py029": {
        "category": "Functions", "subcategory": "Arguments", "topic": "*args (variable positional arguments)",
        "code_example": "def total(*args):\n    return sum(args)\n\nprint(total(1, 2, 3, 4))",
        "expected_output": "10",
        "alternative_phrasings": ["What does *args mean?", "How to use *args in Python?", "variable positional arguments", "star args"],
        "keywords": ["*args", "args", "positional", "variable arguments", "unpacking", "function"],
    },
    "py030": {
        "category": "Functions", "subcategory": "Arguments", "topic": "**kwargs (variable keyword arguments)",
        "code_example": "def describe(**kwargs):\n    return ', '.join(f'{k}={v}' for k, v in kwargs.items())\n\nprint(describe(name='Ada', lang='Python'))",
        "expected_output": "name=Ada, lang=Python",
        "alternative_phrasings": ["What does **kwargs mean?", "How to use **kwargs in Python?", "variable keyword arguments", "double star kwargs"],
        "keywords": ["**kwargs", "kwargs", "keyword arguments", "variable arguments", "unpacking", "function"],
    },
    "py033": {
        "category": "Functions", "subcategory": "Scope", "topic": "Variable scope",
        "related_ids": ["py460", "py109"],
        "code_example": "x = 'global'\ndef show():\n    x = 'local'\n    print(x)\nshow()\nprint(x)",
        "expected_output": "local\nglobal",
    },
    "py040": {
        "category": "Object-Oriented Programming", "subcategory": "Inheritance", "topic": "Inheritance in OOP",
        "code_example": "class Animal:\n    def speak(self):\n        return 'sound'\n\nclass Dog(Animal):\n    def speak(self):\n        return 'woof'\n\nprint(Dog().speak())",
        "expected_output": "woof",
        "related_ids": ["py041", "py044", "py464", "py111"],
    },
    "py061": {"category": "Iterators & Generators", "subcategory": "Iterators", "topic": "Iterators",
              "related_ids": ["py116", "py062", "py469"],
              "code_example": "it = iter([10, 20, 30])\nprint(next(it), next(it))", "expected_output": "10 20"},
    "py062": {"category": "Iterators & Generators", "subcategory": "Generators", "topic": "Generators",
              "related_ids": ["py061", "py470", "py471"],
              "code_example": "def count_up(n):\n    for i in range(n):\n        yield i\n\nprint(list(count_up(4)))", "expected_output": "[0, 1, 2, 3]"},
    "py063": {
        "category": "Functions", "subcategory": "Decorators", "topic": "Python decorators",
        "beginner_explanation": "A decorator wraps a function to add extra behavior—like logging or timing—without editing the original function's body.",
        "explanation": "A decorator is a callable that takes a function and returns a replacement callable. The @dec syntax is shorthand for func = dec(func). Always use @functools.wraps(fn) to preserve metadata like __name__ and __doc__.",
        "code_example": "from functools import wraps\n\ndef log_call(fn):\n    @wraps(fn)\n    def wrapper(*args, **kwargs):\n        print(f'Calling {fn.__name__}')\n        return fn(*args, **kwargs)\n    return wrapper\n\n@log_call\ndef add(a, b):\n    return a + b\n\nprint(add(2, 3))",
        "expected_output": "Calling add\n5",
        "common_mistakes": ["Forgetting to return the result of fn(*args, **kwargs).", "Forgetting @functools.wraps(fn), which loses the wrapped function's name and docstring."],
        "prerequisites": ["py025", "py109", "py462"], "related_ids": ["py109", "py459", "py462"],
        "alternative_phrasings": ["Explain decorators in Python", "How does @decorator work?", "decorater in python", "decorator kaise kaam karta hai"],
        "keywords": ["decorator", "decorators", "@decorator", "wrapper", "functools.wraps", "higher-order function"],
    },
    "py064": {"category": "Modules & Packages", "subcategory": "Modules", "topic": "Python modules"},
    "py066": {
        "category": "Modules & Packages", "subcategory": "Virtual Environments", "topic": "Virtual environments",
        "code_example": "# Shell command (run in terminal, not Python REPL):\n# python3 -m venv .venv\n# source .venv/bin/activate   # Linux/macOS\n# .venv\\Scripts\\activate      # Windows\nimport sys\nprint('Executable:', sys.executable)",
        "expected_output": "Executable: <path-to-python-executable>",
        "code_validation": "shell_command",
        "explanation": "A virtual environment creates an isolated directory with its own site-packages and Python launcher, preventing dependency version conflicts between projects.",
        "related_ids": ["py487", "py488"],
    },
    "py067": {"category": "Data Structures", "subcategory": "Copying", "topic": "Shallow copy",
              "code_example": "import copy\na = [[1, 2], [3, 4]]\nb = copy.copy(a)\nb[0].append(99)\nprint('a:', a, 'b:', b)",
              "expected_output": "a: [[1, 2, 99], [3, 4]] b: [[1, 2, 99], [3, 4]]", "related_ids": ["py068"]},
    "py068": {"category": "Data Structures", "subcategory": "Copying", "topic": "Deep copy",
              "code_example": "import copy\na = [[1, 2], [3, 4]]\nb = copy.deepcopy(a)\nb[0].append(99)\nprint('a:', a, 'b:', b)",
              "expected_output": "a: [[1, 2], [3, 4]] b: [[1, 2, 99], [3, 4]]", "related_ids": ["py067"]},
    "py071": {"category": "Advanced Python", "subcategory": "Context Managers", "topic": "Context manager protocol",
              "related_ids": ["py058", "py472"]},
    "py072": {"category": "Functions", "subcategory": "Typing", "topic": "Type hinting",
              "related_ids": ["py473", "py468"]},
    "py073": {"category": "Data Science & ML", "subcategory": "NumPy", "topic": "NumPy overview", "source": SOURCES["numpy"], "quality_status": "needs_review"},
    "py074": {"category": "Data Science & ML", "subcategory": "NumPy", "topic": "Creating NumPy arrays", "source": SOURCES["numpy"], "quality_status": "needs_review"},
    "py075": {"category": "Data Science & ML", "subcategory": "Pandas", "topic": "Pandas DataFrame", "source": SOURCES["pandas"], "quality_status": "needs_review"},
    "py076": {"category": "Data Science & ML", "subcategory": "Pandas", "topic": "Reading CSV with Pandas", "source": SOURCES["pandas"], "quality_status": "needs_review"},
    "py077": {"category": "Data Science & ML", "subcategory": "Matplotlib", "topic": "Plotting with Matplotlib", "source": SOURCES["matplotlib"], "quality_status": "needs_review"},
    "py078": {"category": "Data Science & ML", "subcategory": "scikit-learn", "topic": "scikit-learn overview", "source": SOURCES["sklearn"], "quality_status": "needs_review"},
    "py080": {"category": "Data Science & ML", "subcategory": "scikit-learn", "topic": "Train-test split", "source": SOURCES["sklearn"], "quality_status": "needs_review"},
    "py081": {"category": "Data Science & ML", "subcategory": "NLP & Retrieval", "topic": "TF-IDF vectorization", "source": SOURCES["sklearn"]},
    "py082": {"category": "Data Science & ML", "subcategory": "NLP & Retrieval", "topic": "Cosine similarity", "source": SOURCES["sklearn"]},
    "py098": {"category": "Python Fundamentals", "subcategory": "Operators", "topic": "Identity operators (is / is not)", "related_ids": ["py447"]},
    "py104": {"category": "Control Flow", "subcategory": "Comprehensions", "topic": "List comprehensions",
              "code_example": "squares = [n * n for n in range(5) if n % 2 == 0]\nprint(squares)", "expected_output": "[0, 4, 16]"},
    "py116": {"category": "Iterators & Generators", "subcategory": "Iterables", "topic": "Iterables", "related_ids": ["py061", "py469"]},
    "py117": {"category": "Modules & Packages", "subcategory": "Imports", "topic": "Package import path"},
    "py118": {"category": "Data Science & ML", "subcategory": "Pandas", "topic": "Pandas Series", "source": SOURCES["pandas"], "quality_status": "needs_review"},
    "py447": {
        "category": "Python Fundamentals", "subcategory": "Operators", "topic": "is vs ==",
        "comparison_table": {
            "headers": ["Operator", "Checks", "Example"],
            "rows": [
                ["is", "Object identity (same memory address / id())", "x is None -> True"],
                ["==", "Value equality (calls __eq__)", "[1, 2] == [1, 2] -> True"],
            ],
        },
        "alternative_phrasings": ["is vs == in Python", "difference between is and ==", "identity vs equality", "when to use is vs =="],
        "keywords": ["is", "==", "identity", "equality", "__eq__", "id()", "comparison"],
    },
    "py458": {
        "category": "Functions", "subcategory": "Arguments", "topic": "Mutable default arguments",
        "code_example": "def bad_add(x, items=[]):\n    items.append(x)\n    return items\n\ndef good_add(x, items=None):\n    if items is None:\n        items = []\n    items.append(x)\n    return items\n\nprint('bad:', bad_add(1), bad_add(2))\nprint('good:', good_add(1), good_add(2))",
        "expected_output": "bad: [1] [1, 2]\ngood: [1] [2]",
        "alternative_phrasings": ["def f(x=[]):", "mutable default argument bug", "why does default list keep growing", "default parameter [] trap"],
        "keywords": ["mutable default", "default argument", "[]", "none", "def", "shared state", "bug"],
    },
    "py474": {"category": "Control Flow", "subcategory": "Pattern Matching", "topic": "Structural pattern matching (match-case)", "python_version": "Python 3.10+"},
    "py479": {
        "category": "Exceptions & Debugging", "subcategory": "Debugging", "topic": "Reading tracebacks",
        "code_example": "def divide(a, b):\n    return a / b\n\ntry:\n    divide(10, 0)\nexcept ZeroDivisionError as exc:\n    print(type(exc).__name__, exc)",
        "expected_output": "ZeroDivisionError division by zero",
    },
    "py482": {
        "category": "File Handling", "subcategory": "Serialization", "topic": "Pickle security",
        "code_example": "import json\npayload = {'user': 'Ada', 'roles': ['reader']}\nencoded = json.dumps(payload)\nprint(json.loads(encoded))",
        "expected_output": "{'user': 'Ada', 'roles': ['reader']}",
    },
    "py487": {
        "category": "Modules & Packages", "subcategory": "Virtual Environments", "topic": "Virtual environment isolation",
        "code_example": "import sys\nprint('Prefix:', sys.prefix)\nprint('Base prefix:', sys.base_prefix)\nprint('In venv:', sys.prefix != sys.base_prefix)",
        "expected_output": "In venv: True (when activated inside a venv)",
    },
    "py489": {
        "category": "Concurrency & Async", "subcategory": "GIL", "topic": "Python GIL (Global Interpreter Lock)",
        "code_example": "import sys, threading\nprint('Active threads:', threading.active_count())\nprint('GIL switch interval (s):', sys.getswitchinterval())",
        "expected_output": "Active threads: 1\nGIL switch interval (s): 0.005",
        "alternative_phrasings": ["What is the GIL?", "Explain Global Interpreter Lock", "Why can't Python threads use multiple CPU cores?", "gil in python"],
        "keywords": ["gil", "global interpreter lock", "cpython", "threading", "cpu-bound", "bytecode"],
    },
    "py490": {
        "category": "Concurrency & Async", "subcategory": "Multiprocessing", "topic": "Multiprocessing",
        "code_example": "from multiprocessing import Pool\n\ndef square(x):\n    return x * x\n\nif __name__ == '__main__':\n    with Pool(2) as p:\n        print(p.map(square, [1, 2, 3, 4]))",
        "expected_output": "[1, 4, 9, 16]",
    },
    "py491": {
        "category": "Concurrency & Async", "subcategory": "Asyncio", "topic": "Coroutines (async/await)",
        "code_example": "import asyncio\n\nasync def greet():\n    await asyncio.sleep(0)\n    return 'hello async'\n\nprint(asyncio.run(greet()))",
        "expected_output": "hello async",
    },
    "py493": {
        "category": "Concurrency & Async", "subcategory": "Synchronization", "topic": "Race conditions and locks",
        "code_example": "import threading\ncounter = 0\nlock = threading.Lock()\ndef inc():\n    global counter\n    with lock:\n        counter += 1\nthreads = [threading.Thread(target=inc) for _ in range(5)]\nfor t in threads: t.start()\nfor t in threads: t.join()\nprint(counter)",
        "expected_output": "5",
    },
    "py494": {"category": "Data Science & ML", "subcategory": "NumPy", "topic": "NumPy vectorization", "source": SOURCES["numpy"], "quality_status": "needs_review"},
    "py495": {"category": "Data Science & ML", "subcategory": "Pandas", "topic": "Pandas loc vs iloc", "source": SOURCES["pandas"], "quality_status": "needs_review"},
    "py496": {"category": "Standard Library", "subcategory": "Regular Expressions", "topic": "Regex anchors (^ and $)", "source": SOURCES["python_library"]},
    "py497": {"category": "Standard Library", "subcategory": "Logging", "topic": "Python logging levels", "source": SOURCES["python_library"]},
    "py498": {"category": "Testing & Software Engineering", "subcategory": "pytest", "topic": "pytest fixtures", "source": SOURCES["pytest"], "quality_status": "needs_review"},
    "py499": {"category": "Testing & Software Engineering", "subcategory": "Testing", "topic": "Unit testing"},
    "py500": {
        "category": "Testing & Software Engineering", "subcategory": "Performance", "topic": "Profiling with cProfile",
        "code_example": "import cProfile, pstats, io\n\ndef work():\n    return sum(i * i for i in range(10000))\n\npr = cProfile.Profile()\npr.enable()\nwork()\npr.disable()\ns = io.StringIO()\npstats.Stats(pr, stream=s).sort_stats('tottime').print_stats(3)\nprint(s.getvalue().splitlines()[0])",
        "expected_output": "1 function call (or similar summary header)",
    },
    "py503": {
        "category": "Algorithms & Interview Prep", "subcategory": "Strings", "topic": "Anagram check",
        "code_example": "from collections import Counter\ndef is_anagram(a, b):\n    return Counter(a.lower()) == Counter(b.lower())\nprint(is_anagram('listen', 'silent'))",
        "expected_output": "True",
        "time_complexity": "O(n)",
    },
    "py504": {"category": "Algorithms & Interview Prep", "subcategory": "Arrays", "topic": "Missing number in sequence", "time_complexity": "O(n) time, O(1) space"},
    "py505": {"category": "File Handling", "subcategory": "Large Files", "topic": "Streaming large files"},
    "py506": {"category": "Object-Oriented Programming", "subcategory": "Special Methods", "topic": "Dunder methods overview", "source": SOURCES["python_datamodel"], "related_ids": ["py070"]},
    "py507": {"category": "Algorithms & Interview Prep", "subcategory": "Hash Maps", "topic": "Two Sum problem", "time_complexity": "O(n) time, O(n) space"},
}


def load_and_upgrade_existing(baseline_path: Path) -> list[dict]:
    raw = json.loads(baseline_path.read_text(encoding="utf-8"))
    upgraded: list[dict] = []
    for idx, rec in enumerate(raw):
        rid = rec["id"]
        # Skip the 325 hollow template scaffolding entries (py121-py445)
        topic_val = str(rec.get("topic", ""))
        if 120 <= idx < 445 and "topic " in topic_val.lower() and topic_val.split()[-1].isdigit():
            continue

        origin = "original_upgraded" if idx < 120 else "added_curated"
        ov = OVERRIDES.get(rid, {})
        orig_cat = rec.get("category", "Python Fundamentals")
        category = ov.get("category") or LEGACY_CATEGORY_MAP.get(orig_cat, "Python Fundamentals")
        subcategory = ov.get("subcategory") or rec.get("subcategory") or orig_cat
        topic = ov.get("topic") or rec.get("topic") or rec["question"].rstrip("?")
        difficulty = ov.get("difficulty") or rec.get("difficulty", "Intermediate")
        if difficulty not in DIFFICULTIES:
            difficulty = "Intermediate"

        short_answer = ov.get("short_answer") or rec.get("short_answer") or rec["answer"]
        explanation = ov.get("explanation") or rec.get("explanation") or ""
        detailed = ov.get("detailed_answer") or rec.get("detailed_answer") or (
            f"{short_answer}\n\n{explanation}".strip() if explanation else short_answer
        )
        alt = ov.get("alternative_phrasings") or rec.get("alternative_phrasings") or rec.get("related_questions") or [
            f"Explain {topic.lower()} in Python",
        ]
        # Clean clunky legacy phrasing like "What should I know about what is python?"
        cleaned_alt = [
            p for p in alt
            if not p.lower().startswith("what should i know about what is")
            and not p.lower().startswith("explain what is")
            and not p.lower().startswith("explain how do i")
        ]
        if not cleaned_alt:
            cleaned_alt = [f"Explain {topic} in Python", f"How does {topic} work?"]

        keywords = list(dict.fromkeys([str(k).lower() for k in (ov.get("keywords") or rec.get("keywords") or [])] + [topic.lower()]))

        upgraded.append({
            "id": rid,
            "category": category,
            "subcategory": subcategory,
            "topic": topic,
            "question": ov.get("question") or rec["question"],
            "alternative_phrasings": cleaned_alt,
            "short_answer": short_answer,
            "answer": detailed,
            "detailed_answer": detailed,
            "beginner_explanation": ov.get("beginner_explanation") or short_answer,
            "explanation": explanation or short_answer,
            "code_example": ov.get("code_example") if "code_example" in ov else rec.get("code_example", ""),
            "expected_output": ov.get("expected_output") if "expected_output" in ov else rec.get("expected_output", ""),
            "code_explanation": ov.get("code_explanation") or "",
            "common_mistakes": ov.get("common_mistakes") or [],
            "comparison_table": ov.get("comparison_table"),
            "time_complexity": ov.get("time_complexity"),
            "prerequisites": ov.get("prerequisites") or [],
            "related_ids": ov.get("related_ids") or [],
            "related_topics": rec.get("related_topics") or [topic, subcategory],
            "related_questions": cleaned_alt,
            "keywords": keywords,
            "difficulty": difficulty,
            "python_version": ov.get("python_version") or "Python 3.12+",
            "source": ov.get("source") or rec.get("source") or SOURCES["python_docs"],
            "content_origin": origin,
            "quality_status": ov.get("quality_status") or "verified",
            "code_validation": ov.get("code_validation") or "pending",
        })
    return upgraded
