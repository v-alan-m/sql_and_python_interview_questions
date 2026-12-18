import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['algorithms', 'sorting', 'python', 'de-algorithms', 'heaps', 'priority-queue'],
        "title": "Min/Max Priority Queue Job Scheduler (8/10)",
        "subtitle": "Queues / Priority Queues, Loops, Arrays / Lists",
        "description": "You are building a basic Task Scheduler. You are given a DataFrame column 'tasks' containing dictionaries of `{'score': int, 'name': str}`. Create a Priority Queue that outputs tasks in DESCENDING priority order (Max-Heap behavior). Process all tasks and return an ordered list of only the `task_name` strings.",
        "data": pd.DataFrame({"tasks": [{"score": 3, "name": "ETL Extract"}, {"score": 10, "name": "Database Crash Alert"}, {"score": 1, "name": "Daily Report"}, {"score": 7, "name": "Log Rotation"}]}),
        "allowed_modes": ["Python"],
        "hint_python": "Python's `heapq` only provides a Min-Heap. To simulate a Max-Heap for descending extraction, push the `priority_score` in as a negative number `-score`.",
        "solution_python": """import heapq

def process_task_queue(tasks):
    max_heap = []
    
    # Store items in heap negating the score for max-heap behavior
    for task in tasks:
        heapq.heappush(max_heap, (-task['score'], task['name']))
        
    result_names = []
    # Pop items out until empty
    while max_heap:
        negative_score, name = heapq.heappop(max_heap)
        result_names.append(name)
        
    return result_names

tasks_list = df['tasks'].tolist()
result = process_task_queue(tasks_list)
""",
        "deep_dive": "Priority Queues govern almost all Airflow scheduling, Kafka partitioning, and streaming rate limiting rules under the hood. Knowing how to forcefully invert standard data structure behaviors (like `-score` for a min-heap) is a common analytical test.",
        "big_o_explanation": "### Time Complexity: $O(N \\log N)$\nWhere **$N$** is the number of tasks in the queue.\n- Pushing each task into the heap takes $O(\\log N)$ time, and we do this $N$ times, taking $O(N \\log N)$ time.\n- Popping each task from the heap also takes $O(\\log N)$ time, done $N$ times, totaling $O(N \\log N)$ time.\n- Thus, the overall time complexity is $O(N \\log N)$.\n\n### Space Complexity: $O(N)$\n- The heap data structure stores all $N$ tasks, requiring $O(N)$ auxiliary space.\n\n### Optimization Context\nIf we were to sort the entire list of tasks first, it would take $O(N \\log N)$ time, which is comparable. However, the fundamental advantage of a Priority Queue/Heap is its ability to handle **streaming data**. If tasks arrive continuously, a heap allows us to insert a new task in $O(\\log N)$ time and extract the highest priority task in $O(\\log N)$ time, without needing to re-sort the entire list. Priority Queues are the backbone of dynamic scheduling systems because they optimize for continuous state changes rather than static batch processing.",
        "full_explanation": r"""#### 1. Imports

**`import heapq`**
- `import heapq` — imports Python's built-in min-heap library, which always pops the smallest item first in `O(log N)` time.

#### 2. Enqueuing Tasks as a Simulated Max-Heap

**`def process_task_queue(tasks):`**
- `def` — Python keyword declaring the priority-queue scheduler function.
- `process_task_queue` — schedules tasks from highest priority score to lowest and returns their ordered names.
- `(tasks)` — parameter accepting a list of task dictionaries with `'score'` and `'name'` keys; `:` starts the function body.

**`max_heap = []`**
- `max_heap` — empty Python list managed by `heapq`; semantically behaves as a max-heap because stored scores are negated.

**`for task in tasks:`**
- `for task in tasks` — iterates through each task dictionary in the input queue.

**`heapq.heappush(max_heap, (-task['score'], task['name']))`**
- `heapq.heappush(max_heap, ...)` — inserts the entry while maintaining the min-heap ordering in `O(log N)` time.
- `-task['score']` — unary minus negates the integer priority so the largest positive score becomes the most negative number and rises to the min-heap root (`-10 < -7 < -3 < -1`).
- `task['name']` — second tuple element carrying the payload string (and serving as a deterministic alphabetical tie-breaker if two tasks ever share the exact same score, since Python cannot compare raw `dict` objects).

#### 3. Draining the Queue in Descending Priority Order

**`result_names = []`**
- `result_names` — accumulator list that collects only the extracted task name strings in execution order.

**`while max_heap:`**
- `while max_heap` — continues popping until the priority queue becomes empty.

**`negative_score, name = heapq.heappop(max_heap)`**
- `heapq.heappop(max_heap)` — removes and returns the root tuple with the smallest negated score (i.e., highest original priority) in `O(log N)` time.
- `negative_score, name = ...` — unpacks the tuple into the discarded negated priority `negative_score` and the task's string label `name`.

**`result_names.append(name)`**
- `.append(name)` — records the task name into `result_names`, stripping away the score metadata to match the required output format.

**`return result_names`**
- `return result_names` — returns the descending-priority list of task names to the caller.

#### 4. Execution & Result Assembly

**`tasks_list = df['tasks'].tolist()`**
- `df['tasks'].tolist()` — converts the `'tasks'` DataFrame column into a Python list of task dictionaries.

**`result = process_task_queue(tasks_list)`**
- Runs `process_task_queue(tasks_list)` and binds the resulting list of task names to the evaluation variable `result`.

#### Putting It Together
`df['tasks'].tolist()` yields 4 task dictionaries: `{"score": 3, "name": "ETL Extract"}`, `{"score": 10, "name": "Database Crash Alert"}`, `{"score": 1, "name": "Daily Report"}`, and `{"score": 7, "name": "Log Rotation"}`. Pushing negated tuples inserts `(-3, "ETL Extract")`, `(-10, "Database Crash Alert")`, `(-1, "Daily Report")`, and `(-7, "Log Rotation")`, placing `(-10, "Database Crash Alert")` at the root of `max_heap`. Repeated `heappop` calls extract `-10`, then `-7`, then `-3`, then `-1`, appending their names to produce `['Database Crash Alert', 'Log Rotation', 'ETL Extract', 'Daily Report']` as `result`.
"""
    }
