"""
================================================================================
ANTHROPIC CODESIGNAL PRACTICE - EASY PROBLEMS
================================================================================

These problems help you get comfortable with:
- Class structure and __init__
- Basic dictionary and list operations
- Simple CRUD (Create, Read, Update, Delete)

Target time: 30-45 minutes each (all 4 levels)
================================================================================
"""

# ==============================================================================
# PROBLEM 1: INVENTORY MANAGER
# ==============================================================================
"""
You're building an inventory management system for a small store.

Level 1: Add items, get quantity
Level 2: Remove items, check if item exists
Level 3: Get items with low stock (below threshold)
Level 4: Track price and calculate total inventory value
"""

class InventoryManager:
    def __init__(self):
        # Level 1-2: item_name -> quantity
        self.inventory = {}
        
        # Level 4: item_name -> price
        self.prices = {}
    
    # ==================== LEVEL 1 ====================
    
    def add_item(self, item_name: str, quantity: int) -> int:
        """
        Add quantity of item to inventory.
        If item exists, ADD to existing quantity.
        Return new total quantity for this item.
        
        Example:
            add_item("apple", 10) -> 10
            add_item("apple", 5)  -> 15
        """
        if item_name not in self.inventory:
            self.inventory[item_name] = 0
        
        self.inventory[item_name] += quantity
        return self.inventory[item_name]
    
    def get_quantity(self, item_name: str) -> int:
        """
        Get quantity of item.
        Return 0 if item doesn't exist.
        """
        return self.inventory.get(item_name, 0)
    
    # ==================== LEVEL 2 ====================
    
    def remove_item(self, item_name: str, quantity: int) -> bool:
        """
        Remove quantity of item from inventory.
        Return False if item doesn't exist or insufficient quantity.
        Return True if successful.
        
        If quantity becomes 0, keep the item in inventory (don't delete).
        """
        if item_name not in self.inventory:
            return False
        
        if self.inventory[item_name] < quantity:
            return False
        
        self.inventory[item_name] -= quantity
        return True
    
    def has_item(self, item_name: str) -> bool:
        """
        Check if item exists in inventory (even if quantity is 0).
        """
        return item_name in self.inventory
    
    def delete_item(self, item_name: str) -> bool:
        """
        Completely remove item from inventory.
        Return True if deleted, False if item didn't exist.
        """
        if item_name in self.inventory:
            del self.inventory[item_name]
            if item_name in self.prices:
                del self.prices[item_name]
            return True
        return False
    
    # ==================== LEVEL 3 ====================
    
    def get_low_stock_items(self, threshold: int) -> list[str]:
        """
        Return list of items with quantity < threshold.
        Return items in alphabetical order.
        """
        low_stock = [
            item for item, qty in self.inventory.items()
            if qty < threshold
        ]
        low_stock.sort()  # Alphabetical order
        return low_stock
    
    def get_all_items(self) -> list[tuple[str, int]]:
        """
        Return all items as list of (item_name, quantity).
        Sort by quantity descending, then by name ascending.
        """
        items = list(self.inventory.items())
        # Sort by: quantity DESC (-qty), then name ASC (name)
        items.sort(key=lambda x: (-x[1], x[0]))
        return items
    
    # ==================== LEVEL 4 ====================
    
    def set_price(self, item_name: str, price: float) -> bool:
        """
        Set price for an item.
        Return False if item doesn't exist in inventory.
        """
        if item_name not in self.inventory:
            return False
        
        self.prices[item_name] = price
        return True
    
    def get_item_value(self, item_name: str) -> float | None:
        """
        Get total value of item (quantity * price).
        Return None if item doesn't exist or has no price set.
        """
        if item_name not in self.inventory:
            return None
        if item_name not in self.prices:
            return None
        
        return self.inventory[item_name] * self.prices[item_name]
    
    def get_total_inventory_value(self) -> float:
        """
        Get total value of all inventory.
        Only count items that have prices set.
        """
        total = 0.0
        for item_name, quantity in self.inventory.items():
            if item_name in self.prices:
                total += quantity * self.prices[item_name]
        return total


# ==================== TESTS ====================

def test_inventory():
    inv = InventoryManager()
    
    # Level 1
    assert inv.add_item("apple", 10) == 10
    assert inv.add_item("apple", 5) == 15
    assert inv.add_item("banana", 20) == 20
    assert inv.get_quantity("apple") == 15
    assert inv.get_quantity("orange") == 0
    print("✓ Level 1 passed!")
    
    # Level 2
    assert inv.remove_item("apple", 5) == True
    assert inv.get_quantity("apple") == 10
    assert inv.remove_item("apple", 100) == False  # Insufficient
    assert inv.remove_item("orange", 1) == False   # Doesn't exist
    assert inv.has_item("apple") == True
    assert inv.has_item("orange") == False
    assert inv.delete_item("banana") == True
    assert inv.has_item("banana") == False
    print("✓ Level 2 passed!")
    
    # Level 3
    inv.add_item("banana", 3)
    inv.add_item("cherry", 2)
    inv.add_item("date", 50)
    low = inv.get_low_stock_items(5)
    assert low == ["banana", "cherry"]  # Alphabetical
    
    all_items = inv.get_all_items()
    assert all_items[0][0] == "date"  # Highest quantity first
    print("✓ Level 3 passed!")
    
    # Level 4
    inv.set_price("apple", 1.50)
    inv.set_price("date", 2.00)
    assert inv.get_item_value("apple") == 15.0  # 10 * 1.50
    assert inv.get_item_value("banana") is None  # No price
    assert inv.get_item_value("xyz") is None     # Doesn't exist
    
    total = inv.get_total_inventory_value()
    assert total == 15.0 + 100.0  # apple + date
    print("✓ Level 4 passed!")
    
    print("\n🎉 Inventory Manager: All tests passed!\n")


# ==============================================================================
# PROBLEM 2: TODO LIST MANAGER
# ==============================================================================
"""
Build a todo list application.

Level 1: Add tasks, get task by ID
Level 2: Mark complete, delete tasks
Level 3: Filter by status, search by keyword
Level 4: Priority queue, get next task to work on
"""

import bisect

class TodoList:
    def __init__(self):
        self.tasks = {}          # task_id -> task_info dict
        self.next_id = 1         # Auto-incrementing ID
    
    # ==================== LEVEL 1 ====================
    
    def add_task(self, title: str, description: str = "") -> int:
        """
        Add a new task.
        Return the auto-generated task ID.
        
        Task starts with status "pending" and priority 0.
        """
        task_id = self.next_id
        self.next_id += 1
        
        self.tasks[task_id] = {
            'id': task_id,
            'title': title,
            'description': description,
            'status': 'pending',
            'priority': 0
        }
        
        return task_id
    
    def get_task(self, task_id: int) -> dict | None:
        """
        Get task by ID.
        Return None if task doesn't exist.
        """
        return self.tasks.get(task_id)
    
    def get_all_tasks(self) -> list[dict]:
        """
        Get all tasks as a list.
        Return in order of task ID (ascending).
        """
        return [self.tasks[tid] for tid in sorted(self.tasks.keys())]
    
    # ==================== LEVEL 2 ====================
    
    def complete_task(self, task_id: int) -> bool:
        """
        Mark task as completed.
        Return False if task doesn't exist.
        """
        if task_id not in self.tasks:
            return False
        
        self.tasks[task_id]['status'] = 'completed'
        return True
    
    def delete_task(self, task_id: int) -> bool:
        """
        Delete a task.
        Return False if task doesn't exist.
        """
        if task_id not in self.tasks:
            return False
        
        del self.tasks[task_id]
        return True
    
    def update_task(self, task_id: int, title: str = None, 
                    description: str = None) -> bool:
        """
        Update task title and/or description.
        Only update fields that are not None.
        Return False if task doesn't exist.
        """
        if task_id not in self.tasks:
            return False
        
        if title is not None:
            self.tasks[task_id]['title'] = title
        if description is not None:
            self.tasks[task_id]['description'] = description
        
        return True
    
    # ==================== LEVEL 3 ====================
    
    def get_tasks_by_status(self, status: str) -> list[dict]:
        """
        Get all tasks with given status.
        Return in order of task ID.
        """
        result = [
            task for task in self.tasks.values()
            if task['status'] == status
        ]
        result.sort(key=lambda x: x['id'])
        return result
    
    def search_tasks(self, keyword: str) -> list[dict]:
        """
        Search tasks by keyword in title OR description.
        Case-insensitive search.
        Return in order of task ID.
        """
        keyword_lower = keyword.lower()
        result = []
        
        for task in self.tasks.values():
            if (keyword_lower in task['title'].lower() or 
                keyword_lower in task['description'].lower()):
                result.append(task)
        
        result.sort(key=lambda x: x['id'])
        return result
    
    def get_pending_count(self) -> int:
        """Return count of pending tasks."""
        return sum(1 for t in self.tasks.values() if t['status'] == 'pending')
    
    # ==================== LEVEL 4 ====================
    
    def set_priority(self, task_id: int, priority: int) -> bool:
        """
        Set priority for a task (higher number = higher priority).
        Return False if task doesn't exist.
        """
        if task_id not in self.tasks:
            return False
        
        self.tasks[task_id]['priority'] = priority
        return True
    
    def get_next_task(self) -> dict | None:
        """
        Get the highest priority PENDING task.
        If multiple tasks have same priority, return the one with lowest ID.
        Return None if no pending tasks.
        """
        pending = [t for t in self.tasks.values() if t['status'] == 'pending']
        
        if not pending:
            return None
        
        # Sort by priority DESC, then by ID ASC
        pending.sort(key=lambda x: (-x['priority'], x['id']))
        return pending[0]
    
    def get_tasks_by_priority(self) -> list[dict]:
        """
        Get all pending tasks sorted by priority (high to low).
        For same priority, sort by ID ascending.
        """
        pending = [t for t in self.tasks.values() if t['status'] == 'pending']
        pending.sort(key=lambda x: (-x['priority'], x['id']))
        return pending


# ==================== TESTS ====================

def test_todo():
    todo = TodoList()
    
    # Level 1
    id1 = todo.add_task("Buy groceries", "Milk, eggs, bread")
    id2 = todo.add_task("Call mom")
    id3 = todo.add_task("Finish report", "Q4 sales report")
    
    assert id1 == 1
    assert id2 == 2
    assert todo.get_task(1)['title'] == "Buy groceries"
    assert todo.get_task(999) is None
    assert len(todo.get_all_tasks()) == 3
    print("✓ Level 1 passed!")
    
    # Level 2
    assert todo.complete_task(1) == True
    assert todo.get_task(1)['status'] == 'completed'
    assert todo.complete_task(999) == False
    
    assert todo.update_task(2, title="Call mom urgently") == True
    assert todo.get_task(2)['title'] == "Call mom urgently"
    
    assert todo.delete_task(999) == False
    print("✓ Level 2 passed!")
    
    # Level 3
    pending = todo.get_tasks_by_status('pending')
    assert len(pending) == 2  # id2 and id3
    
    completed = todo.get_tasks_by_status('completed')
    assert len(completed) == 1
    
    results = todo.search_tasks("report")
    assert len(results) == 1
    assert results[0]['id'] == 3
    
    assert todo.get_pending_count() == 2
    print("✓ Level 3 passed!")
    
    # Level 4
    todo.set_priority(2, 5)   # Call mom - high priority
    todo.set_priority(3, 10)  # Report - highest priority
    
    next_task = todo.get_next_task()
    assert next_task['id'] == 3  # Highest priority
    
    by_priority = todo.get_tasks_by_priority()
    assert by_priority[0]['id'] == 3
    assert by_priority[1]['id'] == 2
    print("✓ Level 4 passed!")
    
    print("\n🎉 Todo List: All tests passed!\n")


# ==============================================================================
# PROBLEM 3: SIMPLE CACHE
# ==============================================================================
"""
Build a simple key-value cache.

Level 1: Get, set, delete
Level 2: Check existence, get all keys
Level 3: Set with expiration, cleanup expired
Level 4: Get or set (lazy loading pattern)
"""

class SimpleCache:
    def __init__(self):
        self.cache = {}       # key -> value
        self.expiry = {}      # key -> expiration_time (None = never)
    
    # ==================== LEVEL 1 ====================
    
    def set(self, key: str, value) -> None:
        """Store key-value pair. Overwrite if exists."""
        self.cache[key] = value
        # Clear expiry when overwriting
        if key in self.expiry:
            del self.expiry[key]
    
    def get(self, key: str):
        """Get value for key. Return None if doesn't exist."""
        return self.cache.get(key)
    
    def delete(self, key: str) -> bool:
        """Delete key. Return True if deleted, False if didn't exist."""
        if key in self.cache:
            del self.cache[key]
            if key in self.expiry:
                del self.expiry[key]
            return True
        return False
    
    # ==================== LEVEL 2 ====================
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        return key in self.cache
    
    def keys(self) -> list[str]:
        """Return all keys in alphabetical order."""
        return sorted(self.cache.keys())
    
    def size(self) -> int:
        """Return number of items in cache."""
        return len(self.cache)
    
    def clear(self) -> int:
        """Clear all items. Return count of items cleared."""
        count = len(self.cache)
        self.cache.clear()
        self.expiry.clear()
        return count
    
    # ==================== LEVEL 3 ====================
    
    def set_with_ttl(self, key: str, value, ttl: int, current_time: int) -> None:
        """
        Set key-value with time-to-live.
        Key expires at current_time + ttl.
        """
        self.cache[key] = value
        self.expiry[key] = current_time + ttl
    
    def get_at(self, key: str, current_time: int):
        """
        Get value, respecting expiration.
        Return None if doesn't exist OR expired.
        """
        if key not in self.cache:
            return None
        
        # Check expiration
        if key in self.expiry and current_time >= self.expiry[key]:
            # Expired - clean up
            del self.cache[key]
            del self.expiry[key]
            return None
        
        return self.cache[key]
    
    def cleanup_expired(self, current_time: int) -> int:
        """
        Remove all expired keys.
        Return count of removed keys.
        """
        expired = [
            key for key, exp_time in self.expiry.items()
            if current_time >= exp_time
        ]
        
        for key in expired:
            del self.cache[key]
            del self.expiry[key]
        
        return len(expired)
    
    # ==================== LEVEL 4 ====================
    
    def get_or_set(self, key: str, default_value) -> tuple:
        """
        Get value if exists, otherwise set to default_value.
        Return (value, was_cached) where was_cached is True if value existed.
        
        This is the "lazy loading" pattern.
        """
        if key in self.cache:
            return (self.cache[key], True)
        
        self.cache[key] = default_value
        return (default_value, False)
    
    def get_or_compute(self, key: str, compute_fn) -> tuple:
        """
        Get value if exists, otherwise compute using function.
        Return (value, was_cached).
        
        compute_fn takes no arguments and returns a value.
        """
        if key in self.cache:
            return (self.cache[key], True)
        
        value = compute_fn()
        self.cache[key] = value
        return (value, False)
    
    def multi_get(self, keys: list[str]) -> dict:
        """
        Get multiple keys at once.
        Return dict of key -> value (only for keys that exist).
        """
        return {k: self.cache[k] for k in keys if k in self.cache}
    
    def multi_set(self, items: dict) -> int:
        """
        Set multiple key-value pairs at once.
        Return count of items set.
        """
        for key, value in items.items():
            self.cache[key] = value
        return len(items)


# ==================== TESTS ====================

def test_cache():
    cache = SimpleCache()
    
    # Level 1
    cache.set("name", "Pritam")
    assert cache.get("name") == "Pritam"
    cache.set("name", "Kumar")
    assert cache.get("name") == "Kumar"
    assert cache.get("unknown") is None
    assert cache.delete("name") == True
    assert cache.delete("name") == False
    print("✓ Level 1 passed!")
    
    # Level 2
    cache.set("a", 1)
    cache.set("b", 2)
    assert cache.exists("a") == True
    assert cache.exists("c") == False
    assert cache.keys() == ["a", "b"]
    assert cache.size() == 2
    assert cache.clear() == 2
    assert cache.size() == 0
    print("✓ Level 2 passed!")
    
    # Level 3
    cache.set_with_ttl("session", "abc123", ttl=10, current_time=0)
    assert cache.get_at("session", current_time=5) == "abc123"
    assert cache.get_at("session", current_time=10) is None  # Expired
    
    cache.set_with_ttl("temp1", "v1", ttl=5, current_time=0)
    cache.set_with_ttl("temp2", "v2", ttl=15, current_time=0)
    cache.set("permanent", "v3")
    
    removed = cache.cleanup_expired(current_time=10)
    assert removed == 1  # Only temp1
    assert cache.exists("permanent") == True
    print("✓ Level 3 passed!")
    
    # Level 4
    cache.clear()
    value, cached = cache.get_or_set("new_key", "default")
    assert value == "default"
    assert cached == False
    
    value, cached = cache.get_or_set("new_key", "other")
    assert value == "default"  # Original value
    assert cached == True
    
    call_count = 0
    def expensive_compute():
        nonlocal call_count
        call_count += 1
        return "computed_value"
    
    v1, _ = cache.get_or_compute("computed", expensive_compute)
    v2, _ = cache.get_or_compute("computed", expensive_compute)
    assert v1 == v2 == "computed_value"
    assert call_count == 1  # Only computed once!
    
    cache.multi_set({"x": 10, "y": 20, "z": 30})
    result = cache.multi_get(["x", "z", "missing"])
    assert result == {"x": 10, "z": 30}
    print("✓ Level 4 passed!")
    
    print("\n🎉 Simple Cache: All tests passed!\n")


# ==============================================================================
# RUN ALL EASY TESTS
# ==============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("EASY PROBLEMS - TEST SUITE")
    print("=" * 60 + "\n")
    
    test_inventory()
    test_todo()
    test_cache()
    
    print("=" * 60)
    print("ALL EASY PROBLEMS COMPLETED!")
    print("=" * 60)
