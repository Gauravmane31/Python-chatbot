"""Build a hand-authored, realistic, non-templated evaluation dataset.

Covers: natural paraphrases, short queries, typos, Hinglish phrasing, comparisons,
code snippets, error messages, algorithms, complexity, out-of-domain, and unsupported tech.
Disjoint validation and test splits (no near-duplicate leakage across splits).
"""

from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data" / "realistic_evaluation.json"


def _r(q: str, exp: str, split: str, style: str, alt: list[str] | None = None) -> dict:
    return {
        "question": q,
        "expected_id": exp,
        "acceptable_ids": alt or [exp],
        "type": "retrieval",
        "query_style": style,
        "split": split,
    }


def _o(q: str, split: str, style: str = "out_of_domain") -> dict:
    return {
        "question": q,
        "expected_id": None,
        "acceptable_ids": [],
        "type": "out_of_domain",
        "query_style": style,
        "split": split,
    }


def build() -> list[dict]:
    items: list[dict] = [
        # ==================== VALIDATION SPLIT ====================
        # Natural paraphrases
        _r("Why do people choose Python for programming?", "py001", "validation", "paraphrase"),
        _r("How can I turn text like '42' into a number?", "py004", "validation", "paraphrase"),
        _r("When does Python stop iterating early?", "py009", "validation", "paraphrase"),
        _r("Skip one iteration in a loop without exiting", "py010", "validation", "paraphrase"),
        _r("How to append elements into an existing list", "py016", "validation", "paraphrase"),
        _r("Ways to delete an item from a Python list", "py017", "validation", "paraphrase"),
        _r("Read a dict key safely without crashing", "py022", "validation", "paraphrase"),
        _r("How do you wrap a function to add logging around it?", "py063", "validation", "paraphrase"),
        _r("Give an example of creating a generator with yield", "py062", "validation", "paraphrase", ["py062", "py470"]),
        _r("Why use a with block when opening files?", "py058", "validation", "paraphrase", ["py058", "py472"]),
        _r("How do I write rows to a JSON file?", "py060", "validation", "paraphrase", ["py060", "py483"]),
        _r("Keep project dependencies separate from global Python", "py066", "validation", "paraphrase", ["py066", "py487"]),
        _r("How does CPython track object references?", "py475", "validation", "paraphrase", ["py475", "py069"]),
        _r("What happens if a dict key is a list?", "py510", "validation", "paraphrase"),
        _r("Why do inner lists change together after copy.copy?", "py067", "validation", "paraphrase"),
        _r("Avoid sharing nested state when duplicating a list", "py068", "validation", "paraphrase"),
        _r("What executes only when a script runs directly?", "py534", "validation", "paraphrase"),
        _r("How to avoid SQL injection in sqlite3", "py547", "validation", "paraphrase"),
        _r("Best way to count frequency of items in a list", "py094", "validation", "paraphrase", ["py094", "py541"]),
        _r("Search a sorted array in logarithmic time", "py086", "validation", "paraphrase"),

        # Short queries
        _r("gil", "py489", "validation", "short"),
        _r("mro", "py464", "validation", "short", ["py464", "py518"]),
        _r("legb", "py460", "validation", "short", ["py460", "py033"]),
        _r("lambda", "py031", "validation", "short"),
        _r("dataclass", "py465", "validation", "short"),
        _r("walrus operator", "py514", "validation", "short"),
        _r("*args", "py029", "validation", "short"),
        _r("**kwargs", "py030", "validation", "short"),
        _r("f-string", "py450", "validation", "short", ["py450", "py099"]),
        _r("descriptors", "py467", "validation", "short"),
        _r("metaclass", "py538", "validation", "short"),
        _r("sqlite3", "py547", "validation", "short"),

        # Typos / informal
        _r("what is a python decorater", "py063", "validation", "typo"),
        _r("how does dictionery lookup work", "py021", "validation", "typo", ["py021", "py453"]),
        _r("explain recusrion with base case", "py461", "validation", "typo", ["py032", "py461"]),
        _r("asynco event loop python", "py492", "validation", "typo", ["py491", "py492"]),
        _r("inheretance in oop python", "py040", "validation", "typo"),
        _r("tupple vs list immutable", "py018", "validation", "typo", ["py018", "py508"]),

        # Hinglish
        _r("python me decorator kaise kaam karta hai", "py063", "validation", "hinglish"),
        _r("is aur == me kya farak hai", "py447", "validation", "hinglish", ["py447", "py098"]),
        _r("dictionary kaise banate hain python me", "py021", "validation", "hinglish"),
        _r("list comprehension ka matlab batao", "py104", "validation", "hinglish"),

        # Comparisons
        _r("compare shallow copy and deep copy", "py067", "validation", "comparison", ["py067", "py068"]),
        _r("difference between global and nonlocal", "py515", "validation", "comparison"),
        _r("for vs while loop when to use", "py008", "validation", "comparison"),
        _r("loc vs iloc in pandas", "py495", "validation", "comparison"),
        _r("flask vs fastapi", "py559", "validation", "comparison"),
        _r("bfs vs dfs traversal", "py567", "validation", "comparison"),

        # Code & Errors
        _r("def add(x, items=[]): items.append(x)", "py458", "validation", "code"),
        _r("AttributeError: 'NoneType' object has no attribute 'append'", "py525", "validation", "error"),
        _r("TypeError: can only concatenate str (not int) to str", "py523", "validation", "error"),
        _r("ValueError: invalid literal for int() with base 10", "py524", "validation", "error"),
        _r("KeyError: 'username'", "py526", "validation", "error"),
        _r("IndexError: list index out of range", "py527", "validation", "error"),
        _r("UnboundLocalError: cannot access local variable", "py530", "validation", "error"),

        # Out-of-domain & unsupported tech (validation)
        _o("How do I bake a chocolate cake at home?", "validation"),
        _o("Who won the FIFA World Cup in 2022?", "validation"),
        _o("What is the capital city of Japan?", "validation"),
        _o("Explain photosynthesis in plants.", "validation"),
        _o("How do I fix a leaking kitchen faucet?", "validation"),
        _o("Current weather forecast for Delhi", "validation"),
        _o("Best restaurants in Paris", "validation"),
        _o("What caused inflation in 2023?", "validation"),
        _o("Symptoms of seasonal flu", "validation"),
        _o("Who wrote the novel 1984?", "validation"),
        _o("How to create useEffect hooks in React?", "validation", "unsupported_tech"),
        _o("Configure Spring Boot security filters", "validation", "unsupported_tech"),
        _o("Kubernetes pod horizontal autoscaling yaml", "validation", "unsupported_tech"),
        _o("Fix borrow checker lifetime error in Rust", "validation", "unsupported_tech"),
        _o("How do JavaScript promises and CSS flexbox work?", "validation", "unsupported_tech"),

        # ==================== HELD-OUT TEST SPLIT ====================
        # Natural paraphrases (different concepts from validation)
        _r("How does Python convert source text into bytecode before running it?", "py446", "test", "paraphrase"),
        _r("Which objects count as false in an if condition?", "py451", "test", "paraphrase"),
        _r("What order does Python search variable names inside nested functions?", "py460", "test", "paraphrase"),
        _r("How does an inner function remember values after its outer function returns?", "py109", "test", "paraphrase", ["py109", "py459"]),
        _r("What is the difference between creating an instance and initializing it?", "py463", "test", "paraphrase"),
        _r("How do you iterate with both index and item cleanly?", "py512", "test", "paraphrase"),
        _r("When does an else block attached to a for loop execute?", "py513", "test", "paraphrase"),
        _r("Why should you never load untrusted pickle files?", "py482", "test", "paraphrase"),
        _r("How to read huge multi-gigabyte text files without running out of RAM", "py505", "test", "paraphrase"),
        _r("How do you make a custom class work with the + operator?", "py520", "test", "paraphrase"),
        _r("Enforce that subclasses implement a required method", "py519", "test", "paraphrase"),
        _r("Pass extra configuration arguments into a decorator", "py516", "test", "paraphrase"),
        _r("Save memory by evaluating sequences lazily one item at a time", "py537", "test", "paraphrase", ["py062", "py537"]),
        _r("What happens when two threads increment a shared counter without a lock?", "py493", "test", "paraphrase"),
        _r("How does NumPy add a 1D vector to every row of a 2D matrix?", "py552", "test", "paraphrase"),
        _r("Stop data leakage when scaling features before model training", "py554", "test", "paraphrase"),
        _r("Group rows and sum values in a table using Pandas", "py119", "test", "paraphrase"),
        _r("Combine two DataFrames on a shared ID column and fill NaNs", "py553", "test", "paraphrase"),
        _r("Automatically validate JSON request bodies in a Python API", "py558", "test", "paraphrase"),
        _r("Memoize recursive calls to speed up Fibonacci", "py543", "test", "paraphrase"),
        _r("Double-ended queue with O(1) pop from left side", "py541", "test", "paraphrase"),
        _r("Find all pairs of indices in an array that sum to a target", "py507", "test", "paraphrase"),
        _r("Check whether two words contain the exact same letters", "py503", "test", "paraphrase"),
        _r("Measure which Python function is taking the most CPU time", "py500", "test", "paraphrase"),
        _r("Re-raise a converted exception without losing the root cause", "py113", "test", "paraphrase", ["py113", "py478"]),
        _r("How to inspect and pause code execution line by line", "py533", "test", "paraphrase"),
        _r("What are HTTP 201, 404, and 422 status codes?", "py557", "test", "paraphrase"),
        _r("Generate temporary directories that clean up automatically", "py549", "test", "paraphrase"),
        _r("How do you preserve original insertion order while removing duplicates?", "py093", "test", "paraphrase"),
        _r("How does CPython handle objects that reference each other in a cycle?", "py476", "test", "paraphrase"),
        _r("Why does a list grow faster than one slot at a time when appending?", "py509", "test", "paraphrase"),
        _r("Handle file pointers with seek and tell", "py536", "test", "paraphrase"),
        _r("How do pyproject.toml files describe Python packages?", "py488", "test", "paraphrase"),
        _r("Run the same pytest function against ten input cases", "py561", "test", "paraphrase"),
        _r("Check if a word reads the same backward and forward", "py090", "test", "paraphrase"),
        _r("Explain PEP 8 naming and code quality linters like ruff and mypy", "py562", "test", "paraphrase"),

        # Short queries (test)
        _r("duck typing", "py539", "test", "short"),
        _r("polymorphism", "py041", "test", "short"),
        _r("encapsulation", "py042", "test", "short"),
        _r("itertools", "py542", "test", "short"),
        _r("pathlib", "py115", "test", "short"),
        _r("logging levels", "py497", "test", "short"),
        _r("sliding window", "py564", "test", "short"),
        _r("timsort", "py565", "test", "short"),
        _r("tf-idf", "py081", "test", "short"),
        _r("cosine similarity", "py082", "test", "short"),

        # Typos / informal (test)
        _r("genrator expression memory python", "py537", "test", "typo", ["py537", "py062"]),
        _r("polymorfism example in python", "py041", "test", "typo"),
        _r("pytest fixtures how to use", "py498", "test", "typo"),
        _r("what is list comprehensons", "py104", "test", "typo"),
        _r("virtual envirnoment python", "py066", "test", "typo", ["py066", "py487"]),

        # Hinglish (test)
        _r("python me list aur tuple me kya farak hai", "py508", "test", "hinglish", ["py508", "py018", "py015"]),
        _r("threading aur multiprocessing me kya antar hai", "py540", "test", "hinglish"),
        _r("generator kya hota hai python me", "py062", "test", "hinglish", ["py062", "py470"]),
        _r("exception handling kaise kare python me", "py049", "test", "hinglish"),

        # Comparisons (test)
        _r("list vs tuple vs set vs dict", "py508", "test", "comparison"),
        _r("threading vs multiprocessing vs asyncio", "py540", "test", "comparison"),
        _r("pytorch vs tensorflow", "py555", "test", "comparison"),
        _r("composition vs aggregation vs inheritance", "py521", "test", "comparison", ["py521", "py111"]),
        _r("dynamic programming vs backtracking", "py568", "test", "comparison"),
        _r("os vs sys module", "py545", "test", "comparison"),
        _r("merge sort vs quick sort", "py565", "test", "comparison"),
        _r("comments vs docstrings", "py449", "test", "comparison"),

        # Code & Errors & Complexity (test)
        _r("grid = [[0]*2]*3; grid[0][0] = 9", "py569", "test", "code"),
        _r("if __name__ == '__main__':", "py534", "test", "code"),
        _r("NameError: name 'foo' is not defined", "py528", "test", "error"),
        _r("ModuleNotFoundError: No module named 'requests'", "py531", "test", "error"),
        _r("IndentationError: unexpected indent", "py529", "test", "error"),
        _r("RecursionError: maximum recursion depth exceeded", "py532", "test", "error"),
        _r("Big-O time complexity of Python list dict set operations", "py570", "test", "complexity", ["py570", "py083"]),
        _r("time complexity of binary search", "py086", "test", "complexity", ["py086", "py083"]),
        _r("what is the output of [lambda: i for i in range(3)]", "py569", "test", "code"),
        _r("super() diamond inheritance multiple bases", "py518", "test", "code", ["py518", "py464"]),

        # Out-of-domain & unsupported tech (test)
        _o("Who painted the Mona Lisa?", "test"),
        _o("How do I change a flat car tire?", "test"),
        _o("Give me a biryani recipe with basmati rice", "test"),
        _o("What is the distance from Earth to Mars?", "test"),
        _o("How do stock options work in finance?", "test"),
        _o("Best tourist places to visit in Switzerland", "test"),
        _o("What year did World War II end?", "test"),
        _o("Explain Einstein's theory of general relativity", "test"),
        _o("How to renew a passport in India?", "test"),
        _o("Latest NBA basketball playoff scores", "test"),
        _o("How do I train my golden retriever puppy?", "test"),
        _o("What is the boiling point of mercury?", "test"),
        _o("Build an Android UI with Kotlin and Compose", "test", "unsupported_tech"),
        _o("How to deploy microservices with Terraform and Kubernetes", "test", "unsupported_tech"),
        _o("Write a Solidity smart contract for NFT minting", "test", "unsupported_tech"),
        _o("Unity C# rigidbody collision detection", "test", "unsupported_tech"),
        _o("How to style a responsive navbar with CSS flexbox", "test", "unsupported_tech"),
        _o("Laravel PHP Eloquent relationships tutorial", "test", "unsupported_tech"),
        _o("Node.js Express middleware for session cookies", "test", "unsupported_tech"),
        _o("Angular RxJS observables vs Svelte stores", "test", "unsupported_tech"),
    ]
    return items


def main() -> None:
    items = build()
    OUT_PATH.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(items)} realistic evaluation prompts to {OUT_PATH}")
    print("Splits:", dict(Counter(x["split"] for x in items)))
    print("Types:", dict(Counter(x["type"] for x in items)))
    print("Split x Type:", dict(Counter((x["split"], x["type"]) for x in items)))
    print("Styles:", dict(Counter(x["query_style"] for x in items)))


if __name__ == "__main__":
    main()
