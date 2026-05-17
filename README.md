# DSA Explorer & Visualiser

ST2 Assignment 2. An interactive Data Structures & Algorithms explorer built
with Pygame. A main menu launches three phases, each with live visualisations,
interactivity, automated tests and benchmarking.

## Running it

Needs Python 3.10+ (developed on 3.12) and pygame.

```
pip install -r requirements.txt
python data_structures_tester.py
```

Run it from this folder, not from inside `modules/`, or the imports won't
resolve.

## Running the tests

```
python -m unittest discover tests -v
```

39 tests across the three phases, with a benchmark printed in each.

## Layout

```
data_structures_tester.py   run this
modules/                    all the code (logic + pygame screens)
tests/                      unittest suites
screenshots/                reference screenshots
```

## Phases

- Phase 1: linear search, stack, queue
- Phase 2: linked list, binary search tree, sorting (selection / merge / bubble)
- Phase 3: graph BFS/DFS, heap event simulator, dynamic programming puzzle

## Notes

The pure data-structure / algorithm code is kept separate from the Pygame
drawing so the tests can run without a window. `LinkedList.append` is O(n)
because the list has no tail pointer; `reverse()` is O(n) and a separate
`reverse_snapshots()` produces the animation frames.
