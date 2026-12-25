import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def make_entry(number, category, question, answer, keywords, difficulty="Beginner", code=""):
    slug = f"py{number:03d}"
    words = question.lower().replace("?", "").replace("*", "").split()
    related = [
        f"Explain {question.lower()}",
        f"What should I know about {' '.join(words[:5])}?",
    ]
    return {
        "id": slug,
        "category": category,
        "question": question,
        "answer": answer,
        "keywords": keywords,
        "related_questions": related,
        "code_example": code,
        "difficulty": difficulty,
    }


records = []

def add(category, question, answer, keywords, difficulty="Beginner", code=""):
    records.append(make_entry(len(records) + 1, category, question, answer, keywords, difficulty, code))


# Fundamentals
add("Fundamentals", "What is Python?", "Python is a high-level, interpreted, general-purpose programming language with simple syntax, dynamic typing, and automatic memory management.", ["python", "language", "interpreted"], "Beginner", 'print("Hello, Python")')
add("Fundamentals", "How do I create a variable in Python?", "A variable is created by assigning a value with =. Python infers the variable type from the value and uses snake_case for ordinary names.", ["variable", "assignment", "type"], "Beginner", "age = 20\nname = 'Asha'")
add("Fundamentals", "What are Python data types?", "Common built-in types include int, float, bool, str, list, tuple, dict, set, and NoneType.", ["data types", "int", "list", "dictionary"], "Beginner", "x = 10\npi = 3.14\ntext = 'Python'")
add("Fundamentals", "How do I convert a string to an integer?", "Use int(), for example int('42'). The input must represent a valid integer.", ["type conversion", "casting", "int"], "Beginner", "number = int(input('Enter a number: '))")
add("Fundamentals", "What arithmetic operators are available in Python?", "Python provides +, -, *, /, //, %, and ** for arithmetic; // performs floor division and % returns a remainder.", ["operators", "arithmetic", "division"], "Beginner", "print(7 // 2)  # 3\nprint(7 % 2)   # 1")
add("Fundamentals", "How does Python accept user input?", "Use input(), which always returns a string. Convert the result when a number is required.", ["input", "output", "print"], "Beginner", "name = input('Name: ')\nprint('Hello', name)")
add("Fundamentals", "How do if, elif, and else work?", "An if statement executes its block when its condition is true. elif checks another condition, and else handles no match.", ["condition", "if", "elif", "else"], "Beginner", "age = 18\nif age >= 18:\n    print('Adult')\nelse:\n    print('Minor')")
add("Fundamentals", "What is the difference between for and while loops?", "Use for to iterate over a known iterable; use while when execution depends on a condition.", ["loops", "for", "while"], "Beginner", "for i in range(5):\n    print(i)")
add("Fundamentals", "What does break do in a loop?", "break immediately exits the innermost loop.", ["break", "loop"], "Beginner", "for n in range(10):\n    if n == 5:\n        break")
add("Fundamentals", "What does continue do in a loop?", "continue skips the rest of the current loop iteration and starts the next iteration.", ["continue", "loop"], "Beginner", "for n in range(5):\n    if n % 2 == 0:\n        continue")
add("Fundamentals", "What is pass in Python?", "pass is a no-operation placeholder used in syntactically required blocks.", ["pass", "placeholder"], "Beginner", "if True:\n    pass")
add("Fundamentals", "What comparison and logical operators does Python use?", "Comparisons use ==, !=, <, <=, >, >=. Logical operators are and, or, and not.", ["comparison", "logical", "operators"], "Beginner", "if age >= 18 and name:\n    print('Eligible')")

# Data structures
add("Strings", "How do I manipulate a Python string?", "Strings support indexing, slicing, concatenation, repetition, and methods such as lower(), upper(), strip(), split(), replace(), and join().", ["string", "methods", "slicing"], "Beginner", "text = ' Python '\nprint(text.strip().upper())")
add("Strings", "What is string immutability?", "A string cannot be changed in place. Methods that appear to change a string return a new string.", ["string", "immutable"], "Beginner", "a = 'hello'\nb = a.upper()\nprint(a, b)")
add("Lists", "What is a Python list?", "A list is an ordered, mutable sequence that can contain items of different types.", ["list", "mutable", "sequence"], "Beginner", "items = [1, 'two', 3.0]")
add("Lists", "How do I add items to a list?", "Use append() to add one item at the end or insert() at an index. extend() adds all items from an iterable.", ["list", "append", "extend"], "Beginner", "values = [1, 2]\nvalues.append(3)\nvalues.extend([4, 5])")
add("Lists", "How do I remove items from a list?", "Use remove() for a value, pop() for an index and return value, or clear() to remove everything.", ["list", "remove", "pop"], "Beginner", "items = ['a', 'b']\nitems.remove('a')\nprint(items)")
add("Tuples", "What is a tuple in Python?", "A tuple is an ordered, immutable sequence, often used for fixed collections or to return multiple values.", ["tuple", "immutable"], "Beginner", "point = (10, 20)")
add("Sets", "What is a set?", "A set is an unordered collection of unique hashable values. It is useful for deduplication and set operations.", ["set", "unique", "union"], "Beginner", "numbers = {1, 2, 2, 3}\nprint(numbers)")
add("Sets", "How do I perform set union and intersection?", "Use union() or | for union, and intersection() or & for shared values.", ["set", "union", "intersection"], "Intermediate", "a = {1, 2, 3}\nb = {3, 4}\nprint(a & b)")
add("Dictionaries", "What is a Python dictionary?", "A dictionary stores key-value pairs and is mutable. Keys must be hashable and unique.", ["dict", "key", "value"], "Beginner", "student = {'name': 'Asha', 'age': 20}")
add("Dictionaries", "How do I access dictionary values safely?", "Use brackets for required keys and get() when a missing key should return a default.", ["dictionary", "get", "key"], "Beginner", "data = {'id': 1}\nprint(data.get('name', 'Unknown'))")
add("Data Structures", "What is slicing in Python?", "Slicing extracts a subsequence with start:stop:step. The stop index is excluded.", ["slicing", "sequence"], "Beginner", "text = 'Python'\nprint(text[0:3])")
add("Data Structures", "What is mutable and immutable data?", "Mutable objects can be changed after creation, such as lists and dictionaries. Immutable objects cannot, such as strings and tuples.", ["mutable", "immutable"], "Intermediate", "numbers = [1, 2]\nnumbers.append(3)")

# Functions
add("Functions", "How do I define a function?", "Use def, followed by a name, parameters, and a colon. Indented statements form the function body.", ["function", "def"], "Beginner", "def greet(name):\n    print('Hello', name)")
add("Functions", "What is the difference between parameters and arguments?", "Parameters are names declared by a function; arguments are values supplied in a call.", ["parameters", "arguments"], "Beginner", "def add(a, b):\n    return a + b\nprint(add(2, 3))")
add("Functions", "How do default arguments work?", "A default argument supplies a value when no argument is passed. Default values should be immutable or use a safe pattern.", ["default arguments"], "Beginner", "def greet(name='Student'):\n    print(name)")
add("Functions", "How do keyword arguments work?", "Keyword arguments use parameter names in a call, allowing order-independent and readable function calls.", ["keyword arguments"], "Beginner", "def area(width, height):\n    return width * height\nprint(area(height=4, width=3))")
add("Functions", "What is *args?", "*args collects extra positional arguments into a tuple.", ["args", "varargs"], "Intermediate", "def total(*args):\n    return sum(args)")
add("Functions", "What is **kwargs?", "**kwargs collects extra keyword arguments into a dictionary.", ["kwargs", "keyword arguments"], "Intermediate", "def show(**kwargs):\n    print(kwargs)")
add("Functions", "What is a lambda function?", "A lambda is a small anonymous function defined with lambda arguments: expression.", ["lambda", "anonymous function"], "Beginner", "square = lambda x: x * x")
add("Functions", "How does recursion work?", "A recursive function calls itself with simpler input and has a base case that stops the recursion.", ["recursion", "base case"], "Intermediate", "def factorial(n):\n    return 1 if n <= 1 else n * factorial(n-1)")
add("Functions", "What is variable scope in Python?", "Python uses local, enclosing, global, and built-in scopes. Variables assigned inside a function are usually local.", ["scope", "global", "local"], "Intermediate", "x = 10\ndef read():\n    print(x)")
add("Functions", "What does return do?", "return sends a value back to a caller and immediately exits the function.", ["return", "function"], "Beginner", "def double(n):\n    return n * 2")
add("Functions", "What does map do?", "map applies a function to every item of an iterable and returns a lazy iterator.", ["map", "iterable"], "Intermediate", "squares = list(map(lambda x: x*x, [1, 2, 3]))")
add("Functions", "What does filter do?", "filter keeps items for which a function returns true and returns a lazy iterator.", ["filter", "predicate"], "Intermediate", "evens = list(filter(lambda x: x % 2 == 0, range(10)))")

# OOP
add("Object-Oriented Programming", "What is a class in Python?", "A class is a blueprint for objects. It defines attributes and methods that its instances share.", ["class", "object"], "Beginner", "class Student:\n    pass")
add("Object-Oriented Programming", "What is an object?", "An object is an instance of a class with its own state and access to the class methods.", ["object", "instance"], "Beginner", "class Dog: pass\ndog = Dog()")
add("Object-Oriented Programming", "What is __init__?", "__init__ initializes a newly created object and receives the instance as self.", ["init", "constructor", "self"], "Beginner", "class Person:\n    def __init__(self, name):\n        self.name = name")
add("Object-Oriented Programming", "What is inheritance?", "Inheritance allows a child class to reuse and specialize behavior from a parent class.", ["inheritance", "parent", "child"], "Intermediate", "class Animal:\n    pass\nclass Dog(Animal):\n    pass")
add("Object-Oriented Programming", "What is polymorphism?", "Polymorphism lets different classes provide methods with the same interface or behavior name.", ["polymorphism", "override"], "Intermediate", "class Cat:\n    def speak(self): return 'meow'")
add("Object-Oriented Programming", "What is encapsulation?", "Encapsulation restricts direct access to some state and exposes it through methods or properties.", ["encapsulation", "private", "property"], "Intermediate", "class Account:\n    def __init__(self): self._balance = 0")
add("Object-Oriented Programming", "What is abstraction?", "Abstraction exposes essential behavior while hiding implementation details, often using abstract classes or interfaces.", ["abstraction", "abstract"], "Intermediate", "from abc import ABC, abstractmethod")
add("Object-Oriented Programming", "What is method overriding?", "Method overriding defines a subclass method with the same signature as a method in the superclass.", ["override", "inheritance"], "Intermediate", "class A:\n    def show(self): return 'A'\nclass B(A):\n    def show(self): return 'B'")
add("Object-Oriented Programming", "What is a class method?", "A class method receives cls instead of an instance and is defined with @classmethod.", ["class method", "classmethod"], "Intermediate", "class Demo:\n    @classmethod\n    def info(cls):\n        return cls.__name__")
add("Object-Oriented Programming", "What is a static method?", "A static method belongs to a class namespace but does not receive cls or self. It is declared with @staticmethod.", ["static method", "staticmethod"], "Intermediate", "class Math:\n    @staticmethod\n    def add(a, b): return a+b")
add("Object-Oriented Programming", "What is an instance method?", "An instance method receives the current object as self and can access instance attributes.", ["instance method", "self"], "Beginner", "class Box:\n    def volume(self): return 1")
add("Object-Oriented Programming", "What is the difference between class and instance attributes?", "A class attribute belongs to the class and is shared by default; an instance attribute belongs to one object.", ["attributes", "class", "instance"], "Intermediate", "class Item:\n    count = 0\n    def __init__(self):\n        self.name = 'item'")

# Exceptions
add("Exceptions", "How does try and except work?", "Code that may raise an exception goes under try. Matching exceptions are handled by except blocks.", ["try", "except", "exception"], "Beginner", "try:\n    1 / 0\nexcept ZeroDivisionError:\n    print('Cannot divide by zero')")
add("Exceptions", "What is finally used for?", "finally runs whether or not an exception occurred, making it suitable for cleanup.", ["finally", "cleanup"], "Beginner", "try:\n    open('file.txt')\nfinally:\n    print('done')")
add("Exceptions", "How do I raise an exception?", "Use raise with an exception class or instance to signal an error.", ["raise", "exception"], "Intermediate", "if age < 0:\n    raise ValueError('Age cannot be negative')")
add("Exceptions", "How do I create a custom exception?", "Subclass Exception or a more specific built-in exception and optionally define a custom constructor.", ["custom exception", "exception"], "Intermediate", "class AppError(Exception):\n    pass")
add("Exceptions", "What is else in a try statement?", "The try else block runs only when no exception was raised in the try block.", ["try", "else", "exception"], "Intermediate", "try:\n    value = int('2')\nexcept ValueError:\n    pass\nelse:\n    print(value)")
add("Exceptions", "Should I catch Exception broadly?", "Catch specific exceptions when possible. Broad Exception handling can hide bugs and is usually appropriate only at a top-level boundary.", ["exception", "best practice"], "Intermediate", "try:\n    risky()\nexcept ValueError as exc:\n    print(exc)")

# File handling
add("File Handling", "How do I read a text file?", "Open it in read mode and call read(), readline(), or iterate over lines. Encoding should be explicit.", ["file", "read"], "Beginner", "with open('data.txt', 'r', encoding='utf-8') as f:\n    text = f.read()")
add("File Handling", "How do I write a text file?", "Open in w mode and call write() or writelines(). Write mode replaces existing content.", ["file", "write"], "Beginner", "with open('out.txt', 'w', encoding='utf-8') as f:\n    f.write('Hello')")
add("File Handling", "How do I append to a file?", "Open the file in a mode, which adds new content at the end without replacing existing content.", ["file", "append"], "Beginner", "with open('out.txt', 'a', encoding='utf-8') as f:\n    f.write('\\nNew line')")
add("File Handling", "Why should I use a context manager for files?", "A with block closes the file automatically after normal execution or exceptions.", ["context manager", "with", "file"], "Beginner", "with open('data.txt', encoding='utf-8') as f:\n    print(f.readline())")
add("File Handling", "How do I work with CSV files?", "Use csv.reader to read rows or csv.DictReader to use headers as keys. csv.writer writes rows.", ["csv", "file"], "Intermediate", "import csv\nwith open('data.csv', newline='', encoding='utf-8') as f:\n    rows = list(csv.DictReader(f))")
add("File Handling", "How do I read and write JSON?", "Use json.load() to read a JSON file and json.dump() to write a Python object.", ["json", "file"], "Intermediate", "import json\nwith open('data.json', 'w', encoding='utf-8') as f:\n    json.dump({'ok': True}, f)")

# Advanced
add("Advanced", "What is an iterator?", "An iterator is an object returned by iter() that produces values one at a time using next().", ["iterator", "iter", "next"], "Intermediate", "values = iter([1, 2])\nprint(next(values))")
add("Advanced", "What is a generator?", "A generator is a lazy iterator created by a function containing yield or by a generator expression.", ["generator", "yield"], "Intermediate", "def numbers():\n    for i in range(3):\n        yield i")
add("Advanced", "What is a decorator?", "A decorator wraps another callable to add behavior while preserving the original callable's interface, often using functools.wraps.", ["decorator", "wrap"], "Intermediate", "def decorate(fn):\n    def wrapper(*args, **kwargs):\n        return fn(*args, **kwargs)\n    return wrapper")
add("Advanced", "What is a module?", "A module is a .py file that defines reusable functions, classes, and variables.", ["module", "import"], "Beginner", "import math\nprint(math.sqrt(16))")
add("Advanced", "What is a Python package?", "A package is a directory of modules, commonly with __init__.py, organized under an importable name.", ["package", "module"], "Beginner", "from mypackage import feature")
add("Advanced", "Why should I use a virtual environment?", "A virtual environment isolates a project's interpreter and dependencies from system or other project installations.", ["virtual environment", "venv"], "Beginner", "python3.12 -m venv .venv")
add("Advanced", "What is shallow copy?", "A shallow copy creates a new outer object but retains references to nested objects.", ["copy", "shallow copy"], "Intermediate", "import copy\na = [[1]]\nb = copy.copy(a)")
add("Advanced", "What is deep copy?", "A deep copy recursively copies nested objects so they are independent of the original.", ["copy", "deep copy"], "Intermediate", "import copy\na = [[1]]\nb = copy.deepcopy(a)")
add("Advanced", "How does Python memory management work?", "Python uses reference counting plus a cyclic garbage collector for unreachable reference cycles. Objects are freed as references disappear.", ["memory", "garbage collection"], "Intermediate", "import gc\nprint(gc.collect())")
add("Advanced", "What are Python dunder methods?", "Dunder methods have double underscores and implement protocol behavior such as __len__, __iter__, and __str__.", ["dunder", "special methods"], "Intermediate", "class Item:\n    def __str__(self): return 'item'")
add("Advanced", "What is a context manager protocol?", "A context manager implements __enter__ and __exit__, and can also be created concisely with contextlib.contextmanager.", ["context manager", "enter", "exit"], "Advanced", "from contextlib import contextmanager")
add("Advanced", "What is type hinting in Python?", "Type hints document expected types and support static analysis without changing runtime behavior.", ["typing", "type hints"], "Intermediate", "def add(a: int, b: int) -> int:\n    return a + b")

# Libraries
add("Libraries", "What is NumPy used for?", "NumPy provides fast multidimensional arrays and vectorized numerical operations.", ["numpy", "array", "numerical"], "Intermediate", "import numpy as np\narr = np.array([1, 2, 3])")
add("Libraries", "How do I create a NumPy array?", "Use np.array() with a Python sequence or helpers such as np.arange(), np.zeros(), and np.ones().", ["numpy", "array"], "Beginner", "import numpy as np\nx = np.arange(5)")
add("Libraries", "What is a Pandas DataFrame?", "A DataFrame is a labeled two-dimensional tabular data structure with rows and named columns.", ["pandas", "dataframe"], "Intermediate", "import pandas as pd\ndf = pd.DataFrame({'name': ['A', 'B']})")
add("Libraries", "How do I read a CSV with Pandas?", "Use pd.read_csv() and inspect shape and data types with df.shape and df.dtypes.", ["pandas", "csv"], "Intermediate", "import pandas as pd\ndf = pd.read_csv('data.csv')")
add("Libraries", "How do I plot with Matplotlib?", "Create a figure and axes, plot data, add labels, and call plt.show().", ["matplotlib", "plot"], "Beginner", "import matplotlib.pyplot as plt\nplt.plot([1, 2, 3])\nplt.show()")
add("Libraries", "What is scikit-learn?", "scikit-learn provides tools for preprocessing, model training, evaluation, clustering, regression, and classification.", ["scikit-learn", "machine learning"], "Intermediate", "from sklearn.linear_model import LogisticRegression")
add("Libraries", "What is a scikit-learn estimator?", "An estimator follows fit/predict or fit/transform conventions and is initialized with configurable parameters.", ["scikit-learn", "estimator"], "Intermediate", "model.fit(X_train, y_train)\npredictions = model.predict(X_test)")
add("Libraries", "What is a train-test split?", "A train-test split divides data so a model is trained on one subset and evaluated on unseen data.", ["train test split", "evaluation"], "Intermediate", "from sklearn.model_selection import train_test_split\nXtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2)")
add("Libraries", "What is TF-IDF?", "TF-IDF weighs terms by frequency in a document and inverse frequency across the corpus, emphasizing informative terms.", ["tf-idf", "nlp", "vector"], "Intermediate", "from sklearn.feature_extraction.text import TfidfVectorizer")
add("Libraries", "What is cosine similarity?", "Cosine similarity measures the cosine of the angle between vectors and is commonly used for text retrieval.", ["cosine", "similarity"], "Intermediate", "from sklearn.metrics.pairwise import cosine_similarity")

# Coding concepts
add("Coding Concepts", "What is time complexity?", "Time complexity describes how an algorithm's running work grows with input size, usually in asymptotic terms such as O(n).", ["time complexity", "big o"], "Intermediate", "def find(items, target):\n    return target in items")
add("Coding Concepts", "What is space complexity?", "Space complexity describes how memory usage grows as input size grows.", ["space complexity", "memory"], "Intermediate", "result = [x*x for x in range(n)]")
add("Coding Concepts", "What is linear search?", "Linear search checks each item from start to finish and is O(n).", ["search", "linear", "O(n)"], "Beginner", "def linear_search(items, target):\n    for i, item in enumerate(items):\n        if item == target:\n            return i\n    return -1")
add("Coding Concepts", "What is binary search?", "Binary search repeatedly halves a sorted search interval and is O(log n).", ["binary search", "sorting", "log"], "Intermediate", "left, right = 0, len(items)-1")
add("Coding Concepts", "How does bubble sort work?", "Bubble sort repeatedly compares neighboring values and swaps inversions; it is O(n²).", ["bubble sort", "sorting"], "Intermediate", "for i in range(n):\n    for j in range(n-i-1):\n        if a[j] > a[j+1]:\n            a[j], a[j+1] = a[j+1], a[j]")
add("Coding Concepts", "How does selection sort work?", "Selection sort repeatedly selects the minimum remaining value and places it at the current position; it is O(n²).", ["selection sort", "sorting"], "Intermediate", "for i in range(n):\n    j = min(range(i, n), key=a.__getitem__)")
add("Coding Concepts", "How does insertion sort work?", "Insertion sort builds a sorted prefix by inserting each new item into its proper position; it is O(n²) in the worst case.", ["insertion sort", "sorting"], "Intermediate", "for i in range(1, n):\n    key = a[i]\n    j = i-1")
add("Coding Concepts", "What is a palindrome?", "A palindrome reads the same forward and backward after specified normalization.", ["palindrome", "string"], "Beginner", "text == text[::-1]")
add("Coding Concepts", "How do I reverse a list?", "Use reversed() for an iterator or slicing for a new reversed list. The reverse() method changes a list in place.", ["list", "reverse"], "Beginner", "items[::-1]")
add("Coding Concepts", "How do I find the maximum element in a list?", "Use max() for the largest value or write a loop to track it explicitly.", ["list", "maximum", "max"], "Beginner", "maximum = max(items)")
add("Coding Concepts", "How do I remove duplicates from a list?", "For hashable values, dict.fromkeys(items) preserves first-seen order; a set is unordered.", ["duplicate", "list", "deduplicate"], "Beginner", "unique = list(dict.fromkeys(items))")
add("Coding Concepts", "How do I count word frequencies?", "Use collections.Counter to count hashable items efficiently.", ["counter", "frequency", "dictionary"], "Intermediate", "from collections import Counter\ncounts = Counter(words)")

# Additional fundamental and advanced coverage
add("Fundamentals", "What is the difference between / and // in Python?", "The / operator performs true division and returns float; // performs floor division and often returns an integer.", ["division", "operators"], "Beginner", "print(7 / 2)\nprint(7 // 2)")
add("Fundamentals", "What is operator precedence?", "Operator precedence determines evaluation order. Parentheses make intended grouping explicit.", ["operators", "precedence"], "Beginner", "result = (2 + 3) * 4")
add("Fundamentals", "How do I use membership operators?", "in and not in test whether a value occurs in an iterable or sequence.", ["membership", "operators"], "Beginner", "if 'py' in 'python':\n    print(True)")
add("Fundamentals", "How do I use identity operators?", "is and is not compare object identity. Use == for value equality in ordinary cases.", ["identity", "operators"], "Intermediate", "a = None\nif a is None:\n    print('No value')")
add("Strings", "How do I format strings in Python?", "Use f-strings for readable interpolation and formatting, or str.format() in older code.", ["string", "format", "f-string"], "Beginner", "name = 'Asha'\nprint(f'Hello, {name}')")
add("Strings", "How do I split a string into words?", "Use split() for whitespace-separated fields or split(separator) for a specific delimiter.", ["string", "split"], "Beginner", "words = 'a b c'.split()")
add("Strings", "How do I join strings?", "Use a separator string's join() method with an iterable of strings.", ["string", "join"], "Beginner", "print('-'.join(['a', 'b', 'c']))")
add("Lists", "How do I sort a list?", "Use sort() to change a list in place or sorted() to create a sorted copy.", ["list", "sort"], "Intermediate", "items = [3, 1, 2]\nitems.sort()")
add("Lists", "How do I copy a list?", "Slicing, list(), and copy() create shallow copies. They do not recursively copy nested objects.", ["list", "copy"], "Intermediate", "original = [1, 2]\ncopied = original.copy()")
add("Lists", "What is a list comprehension?", "A list comprehension creates a list using an expression, optional condition, and iteration.", ["list comprehension"], "Intermediate", "squares = [x*x for x in range(10) if x % 2 == 0]")
add("Dictionaries", "How do I iterate through a dictionary?", "Use items() for key-value pairs, keys() for keys, or values() for values.", ["dictionary", "iteration"], "Beginner", "for key, value in data.items():\n    print(key, value)")
add("Dictionaries", "How do I merge dictionaries?", "Use update() to merge in place or the | operator to build a new mapping in Python 3.9+.", ["dictionary", "merge"], "Intermediate", "merged = {'a': 1} | {'b': 2}")
add("Functions", "What are positional-only and keyword-only parameters?", "A slash / marks positional-only parameters, while an asterisk * marks parameters that must be passed by keyword.", ["parameters", "positional", "keyword"], "Advanced", "def example(a, /, b, *, c):\n    return a + b + c")
add("Functions", "What is functools.reduce?", "reduce repeatedly combines iterable items with a function, returning one accumulated result.", ["reduce", "functools"], "Intermediate", "from functools import reduce\nprint(reduce(lambda a, b: a+b, [1, 2, 3]))")
add("Functions", "What is closure?", "A closure is a function that retains references to variables in an enclosing scope even after that scope has returned.", ["closure", "scope"], "Advanced", "def outer(x):\n    def inner(y): return x+y\n    return inner")
add("Object-Oriented Programming", "What is composition?", "Composition builds a class from other objects, favoring has-a relationships rather than inheritance.", ["composition", "oop"], "Intermediate", "class Engine:\n    pass\nclass Car:\n    def __init__(self): self.engine = Engine()")
add("Object-Oriented Programming", "What is the difference between composition and inheritance?", "Inheritance expresses is-a and shares implementation through type hierarchy. Composition expresses has-a and delegates to contained objects.", ["composition", "inheritance"], "Intermediate", "class Team:\n    def __init__(self): self.members = []")
add("Object-Oriented Programming", "What is a property?", "A property exposes computed or validated attribute access through getter, setter, and deleter methods.", ["property", "encapsulation"], "Intermediate", "class C:\n    @property\n    def value(self): return 1")
add("Exceptions", "What is exception chaining?", "Exception chaining records a prior exception with from; use from None to suppress displayed context where appropriate.", ["exception", "chaining"], "Advanced", "try:\n    int('bad')\nexcept ValueError as exc:\n    raise RuntimeError('Invalid') from exc")
add("File Handling", "How do I check whether a file exists?", "Use pathlib.Path.exists() or os.path.exists() to test for a path.", ["file", "path", "exists"], "Beginner", "from pathlib import Path\nprint(Path('data.txt').exists())")
add("File Handling", "How do I use pathlib?", "pathlib provides object-oriented methods for building, inspecting, reading, and writing paths.", ["pathlib", "file"], "Beginner", "from pathlib import Path\ntext = Path('data.txt').read_text(encoding='utf-8')")
add("Advanced", "What is an iterable?", "An iterable provides values through iter() or an __iter__ method and can be traversed by for loops.", ["iterable", "iterator"], "Intermediate", "items = [1, 2, 3]\nfor item in items:\n    print(item)")
add("Advanced", "What is a package import path?", "Python resolves imports using sys.path, including the project directory and installed site-packages.", ["package", "import", "path"], "Intermediate", "import sys\nprint(sys.path)")
add("Libraries", "What is a Pandas Series?", "A Pandas Series is a one-dimensional labeled array backed by data and an index.", ["pandas", "series"], "Intermediate", "import pandas as pd\nseries = pd.Series([10, 20], index=['a', 'b'])")
add("Libraries", "How do I group rows in Pandas?", "Use groupby() with one or more keys and an aggregation such as sum(), mean(), or count().", ["pandas", "groupby"], "Intermediate", "summary = df.groupby('category')['value'].sum()")
add("Coding Concepts", "How do I find all divisors of a number?", "Loop through values or only to sqrt(n) and collect both matched factors.", ["divisor", "math", "loop"], "Intermediate", "divisors = [d for d in range(1, n+1) if n % d == 0]")

DATA.mkdir(parents=True, exist_ok=True)
(DATA / "knowledge_base.json").write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(records)} knowledge-base entries")
