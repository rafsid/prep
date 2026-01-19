"""
================================================================================
ANTHROPIC CODESIGNAL CHEAT SHEET
================================================================================
Quick reference for Python patterns commonly needed in the assessment.
Print this or keep it open during practice!
================================================================================
"""

# ==============================================================================
# 1. ESSENTIAL DATA STRUCTURES
# ==============================================================================

# ----- DICTIONARY (Hash Map) -----
d = {}
d["key"] = "value"          # Set
val = d.get("key")          # Get (returns None if missing)
val = d.get("key", "default")  # Get with default
del d["key"]                # Delete
"key" in d                  # Check existence
d.keys()                    # All keys
d.values()                  # All values
d.items()                   # All (key, value) pairs

# ----- DEFAULTDICT (Auto-initializing dict) -----
from collections import defaultdict
graph = defaultdict(list)   # Missing keys -> empty list
count = defaultdict(int)    # Missing keys -> 0
sets = defaultdict(set)     # Missing keys -> empty set

# ----- LIST -----
lst = []
lst.append(x)               # Add to end: O(1)
lst.pop()                   # Remove from end: O(1)
lst.pop(0)                  # Remove from front: O(n) - SLOW!
lst.insert(i, x)            # Insert at index: O(n)
lst[i]                      # Access by index: O(1)
lst[-1]                     # Last element
lst[1:3]                    # Slice [start:end)
x in lst                    # Check membership: O(n)

# ----- SET -----
s = set()
s.add(x)                    # Add element: O(1)
s.remove(x)                 # Remove (raises error if missing)
s.discard(x)                # Remove (no error if missing)
x in s                      # Check membership: O(1) - FAST!
s1 | s2                     # Union
s1 & s2                     # Intersection
s1 - s2                     # Difference
s1.issubset(s2)             # Check if s1 ⊆ s2


# ==============================================================================
# 2. SORTING
# ==============================================================================

# Basic sorting
lst.sort()                  # In-place, returns None
sorted_lst = sorted(lst)    # Returns new list

# Reverse order
lst.sort(reverse=True)

# Custom key function
lst.sort(key=len)           # Sort by length
lst.sort(key=lambda x: x[1])  # Sort by second element

# Multiple criteria (use tuple)
# Sort by score DESC, then name ASC
students.sort(key=lambda x: (-x['score'], x['name']))

# Sort dictionary by value
sorted_items = sorted(d.items(), key=lambda x: x[1])


# ==============================================================================
# 3. BISECT MODULE (Binary Search)
# ==============================================================================

import bisect

arr = [1, 3, 5, 7, 9]  # MUST be sorted!

# Find insertion point
bisect.bisect_left(arr, 5)   # 2 (leftmost position for 5)
bisect.bisect_right(arr, 5)  # 3 (rightmost position for 5)

# Insert while maintaining sort order
bisect.insort(arr, 4)        # arr = [1, 3, 4, 5, 7, 9]

# PATTERNS:

# Check if element exists
def exists(arr, x):
    i = bisect.bisect_left(arr, x)
    return i < len(arr) and arr[i] == x

# Find floor (largest element <= x)
def floor(arr, x):
    i = bisect.bisect_right(arr, x) - 1
    return arr[i] if i >= 0 else None

# Find ceiling (smallest element >= x)
def ceiling(arr, x):
    i = bisect.bisect_left(arr, x)
    return arr[i] if i < len(arr) else None


# ==============================================================================
# 4. HEAPQ (Priority Queue)
# ==============================================================================

import heapq

# Python heapq is a MIN-HEAP (smallest first)
heap = []
heapq.heappush(heap, 5)      # Add element
smallest = heapq.heappop(heap)  # Remove smallest
smallest = heap[0]           # Peek (don't remove)

# For MAX-HEAP, negate values!
heapq.heappush(heap, -value)
largest = -heapq.heappop(heap)

# Heapify existing list
lst = [3, 1, 4, 1, 5]
heapq.heapify(lst)           # Convert to heap in-place

# Get n largest/smallest
heapq.nlargest(3, lst)
heapq.nsmallest(3, lst)

# Priority queue with (priority, item)
# Lower number = higher priority
pq = []
heapq.heappush(pq, (1, "high priority"))
heapq.heappush(pq, (10, "low priority"))


# ==============================================================================
# 5. COLLECTIONS MODULE
# ==============================================================================

from collections import Counter, deque, OrderedDict

# ----- COUNTER -----
counter = Counter("abracadabra")
# Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
counter.most_common(2)       # [('a', 5), ('b', 2)]
counter['a']                 # 5
counter['z']                 # 0 (no KeyError!)

# ----- DEQUE (Double-ended queue) -----
dq = deque()
dq.append(x)                 # Add to right: O(1)
dq.appendleft(x)             # Add to left: O(1)
dq.pop()                     # Remove from right: O(1)
dq.popleft()                 # Remove from left: O(1)

# ----- ORDEREDDICT -----
od = OrderedDict()
od['a'] = 1
od['b'] = 2
od.move_to_end('a')          # Move 'a' to end
od.move_to_end('b', last=False)  # Move 'b' to front
od.popitem()                 # Remove last
od.popitem(last=False)       # Remove first


# ==============================================================================
# 6. STRING OPERATIONS
# ==============================================================================

s = "hello world"
s.startswith("hello")        # True
s.endswith("world")          # True
s.split()                    # ["hello", "world"]
s.split("o")                 # ["hell", " w", "rld"]
"x" in s                     # False
s.lower()                    # "hello world"
s.upper()                    # "HELLO WORLD"
s.replace("l", "L")          # "heLLo worLd"
s.strip()                    # Remove whitespace from ends
"-".join(["a", "b", "c"])    # "a-b-c"


# ==============================================================================
# 7. COMMON PATTERNS FOR ANTHROPIC PROBLEMS
# ==============================================================================

# ----- PATTERN 1: Class with auto-incrementing ID -----
class MyClass:
    def __init__(self):
        self.items = {}
        self.next_id = 1
    
    def add(self, value):
        item_id = self.next_id
        self.next_id += 1
        self.items[item_id] = value
        return item_id


# ----- PATTERN 2: TTL (Time-To-Live) -----
class CacheWithTTL:
    def __init__(self):
        self.data = {}
        self.expiry = {}
    
    def set(self, key, value, ttl, current_time):
        self.data[key] = value
        self.expiry[key] = current_time + ttl
    
    def get(self, key, current_time):
        if key not in self.data:
            return None
        if key in self.expiry and current_time >= self.expiry[key]:
            del self.data[key]
            del self.expiry[key]
            return None
        return self.data[key]


# ----- PATTERN 3: Transaction with Rollback -----
class TransactionSupport:
    def __init__(self):
        self.data = {}
        self.snapshots = []
    
    def begin(self):
        self.snapshots.append(dict(self.data))
    
    def commit(self):
        if self.snapshots:
            self.snapshots.pop()
            return True
        return False
    
    def rollback(self):
        if self.snapshots:
            self.data = self.snapshots.pop()
            return True
        return False


# ----- PATTERN 4: Scan with Prefix -----
def scan_prefix(data_dict, prefix):
    result = [k for k in data_dict if k.startswith(prefix)]
    result.sort()  # Lexicographical order
    return result


# ----- PATTERN 5: Scheduled Operations -----
class Scheduler:
    def __init__(self):
        self.scheduled = []  # Sorted list of (time, operation)
    
    def schedule(self, execute_time, operation):
        bisect.insort(self.scheduled, (execute_time, operation))
    
    def process(self, current_time):
        while self.scheduled and self.scheduled[0][0] <= current_time:
            time, operation = self.scheduled.pop(0)
            # Execute operation...


# ----- PATTERN 6: Multi-criteria Sorting -----
def sort_complex(items):
    """
    Sort by:
    1. score (descending - use negative)
    2. name (ascending)
    3. timestamp (descending)
    """
    return sorted(items, key=lambda x: (-x['score'], x['name'], -x['timestamp']))


# ==============================================================================
# 8. QUICK COPY-PASTE TEMPLATES
# ==============================================================================

# ----- Template: Basic CRUD Class -----
"""
class Container:
    def __init__(self):
        self.data = {}
        self.next_id = 1
    
    def add(self, value):
        id = self.next_id
        self.next_id += 1
        self.data[id] = {'id': id, 'value': value}
        return id
    
    def get(self, id):
        return self.data.get(id)
    
    def delete(self, id):
        if id in self.data:
            del self.data[id]
            return True
        return False
    
    def update(self, id, value):
        if id not in self.data:
            return False
        self.data[id]['value'] = value
        return True
"""


# ----- Template: Sorted Storage with Binary Search -----
"""
import bisect

class SortedContainer:
    def __init__(self):
        self.items = []  # Kept sorted
    
    def add(self, value):
        bisect.insort(self.items, value)
    
    def remove(self, value):
        idx = bisect.bisect_left(self.items, value)
        if idx < len(self.items) and self.items[idx] == value:
            self.items.pop(idx)
            return True
        return False
    
    def get_median(self):
        if not self.items:
            return None
        return self.items[(len(self.items) - 1) // 2]
"""


# ==============================================================================
# 9. GOTCHAS TO AVOID
# ==============================================================================

# WRONG: Modifying dict while iterating
# for key in my_dict:
#     del my_dict[key]

# RIGHT:
keys_to_delete = [k for k in my_dict if condition]
for key in keys_to_delete:
    del my_dict[key]


# WRONG: Mutable default argument
# def add(item, items=[]):
#     items.append(item)

# RIGHT:
def add(item, items=None):
    if items is None:
        items = []
    items.append(item)


# WRONG: Shallow copy of nested structure
# copy = original  # Same reference!

# RIGHT:
import copy
shallow = dict(original)  # For flat dict
deep = copy.deepcopy(original)  # For nested


# ==============================================================================
# 10. TIME MANAGEMENT CHECKLIST
# ==============================================================================
"""
□ Read ALL 4 levels before coding (2 minutes)
□ Design data structures to scale to Level 4
□ Level 1: ~10 minutes
□ Level 2: ~15 minutes  
□ Level 3: ~25 minutes
□ Level 4: ~35 minutes
□ Test CONSTANTLY - don't wait until the end
□ If stuck > 5 minutes, move on and come back
"""

print("Cheat sheet loaded! Good luck on your assessment! 🚀")
