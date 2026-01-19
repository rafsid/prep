"""
================================================================================
ANTHROPIC CODESIGNAL PRACTICE - MEDIUM PROBLEMS
================================================================================

These problems introduce:
- Multiple data structures working together
- Time-based operations (timestamps, TTL)
- More complex sorting and filtering
- Nested data structures

Target time: 45-60 minutes each (all 4 levels)
================================================================================
"""

from collections import defaultdict
import bisect

# ==============================================================================
# PROBLEM 4: FILE SYSTEM
# ==============================================================================
"""
Implement a simple in-memory file system.

Level 1: Create directories, list contents
Level 2: Create files with content, read files
Level 3: Delete files/directories, move/copy
Level 4: Search files, get directory size
"""

class FileSystem:
    def __init__(self):
        # path -> {'type': 'file'/'dir', 'content': str (for files)}
        self.nodes = {'/': {'type': 'dir'}}
    
    def _get_parent_path(self, path: str) -> str:
        """Get parent directory path."""
        if path == '/':
            return '/'
        parts = path.rstrip('/').rsplit('/', 1)
        return parts[0] if parts[0] else '/'
    
    def _get_name(self, path: str) -> str:
        """Get file/directory name from path."""
        return path.rstrip('/').rsplit('/', 1)[-1]
    
    def _path_exists(self, path: str) -> bool:
        """Check if path exists."""
        return path in self.nodes
    
    # ==================== LEVEL 1 ====================
    
    def mkdir(self, path: str) -> bool:
        """
        Create directory at path.
        Return False if:
        - Path already exists
        - Parent directory doesn't exist
        """
        if path in self.nodes:
            return False
        
        parent = self._get_parent_path(path)
        if parent not in self.nodes or self.nodes[parent]['type'] != 'dir':
            return False
        
        self.nodes[path] = {'type': 'dir'}
        return True
    
    def ls(self, path: str) -> list[str] | None:
        """
        List contents of directory.
        Return None if path doesn't exist or is not a directory.
        Return names (not full paths) in alphabetical order.
        """
        if path not in self.nodes:
            return None
        
        if self.nodes[path]['type'] != 'dir':
            return None
        
        # Find all direct children
        path_prefix = path if path == '/' else path + '/'
        contents = []
        
        for node_path in self.nodes:
            if node_path == path:
                continue
            if node_path.startswith(path_prefix):
                # Check if it's a direct child (no more slashes after prefix)
                remaining = node_path[len(path_prefix):]
                if '/' not in remaining:
                    contents.append(remaining)
        
        contents.sort()
        return contents
    
    def is_dir(self, path: str) -> bool:
        """Check if path is a directory."""
        return path in self.nodes and self.nodes[path]['type'] == 'dir'
    
    def is_file(self, path: str) -> bool:
        """Check if path is a file."""
        return path in self.nodes and self.nodes[path]['type'] == 'file'
    
    # ==================== LEVEL 2 ====================
    
    def create_file(self, path: str, content: str = "") -> bool:
        """
        Create file with content.
        Return False if path exists or parent doesn't exist.
        """
        if path in self.nodes:
            return False
        
        parent = self._get_parent_path(path)
        if parent not in self.nodes or self.nodes[parent]['type'] != 'dir':
            return False
        
        self.nodes[path] = {'type': 'file', 'content': content, 'size': len(content)}
        return True
    
    def read_file(self, path: str) -> str | None:
        """
        Read file content.
        Return None if path doesn't exist or is not a file.
        """
        if path not in self.nodes:
            return None
        
        if self.nodes[path]['type'] != 'file':
            return None
        
        return self.nodes[path]['content']
    
    def write_file(self, path: str, content: str) -> bool:
        """
        Overwrite file content.
        Return False if file doesn't exist.
        """
        if path not in self.nodes or self.nodes[path]['type'] != 'file':
            return False
        
        self.nodes[path]['content'] = content
        self.nodes[path]['size'] = len(content)
        return True
    
    def append_file(self, path: str, content: str) -> bool:
        """
        Append to file content.
        Return False if file doesn't exist.
        """
        if path not in self.nodes or self.nodes[path]['type'] != 'file':
            return False
        
        self.nodes[path]['content'] += content
        self.nodes[path]['size'] = len(self.nodes[path]['content'])
        return True
    
    # ==================== LEVEL 3 ====================
    
    def delete(self, path: str) -> bool:
        """
        Delete file or directory.
        Directory must be empty to delete.
        Cannot delete root '/'.
        Return True if deleted, False otherwise.
        """
        if path == '/' or path not in self.nodes:
            return False
        
        # Check if directory is empty
        if self.nodes[path]['type'] == 'dir':
            contents = self.ls(path)
            if contents:  # Not empty
                return False
        
        del self.nodes[path]
        return True
    
    def delete_recursive(self, path: str) -> int:
        """
        Delete file or directory recursively.
        Return count of deleted items.
        Cannot delete root '/'.
        """
        if path == '/' or path not in self.nodes:
            return 0
        
        path_prefix = path if path == '/' else path + '/'
        to_delete = [path]
        
        # Find all descendants
        for node_path in list(self.nodes.keys()):
            if node_path.startswith(path_prefix):
                to_delete.append(node_path)
        
        for p in to_delete:
            del self.nodes[p]
        
        return len(to_delete)
    
    def move(self, src: str, dst: str) -> bool:
        """
        Move file or directory from src to dst.
        Return False if src doesn't exist or dst already exists.
        """
        if src not in self.nodes or dst in self.nodes:
            return False
        
        if src == '/':
            return False
        
        dst_parent = self._get_parent_path(dst)
        if dst_parent not in self.nodes or self.nodes[dst_parent]['type'] != 'dir':
            return False
        
        # Move node
        self.nodes[dst] = self.nodes[src]
        del self.nodes[src]
        
        # Move all descendants if it's a directory
        src_prefix = src + '/'
        to_move = []
        for node_path in list(self.nodes.keys()):
            if node_path.startswith(src_prefix):
                new_path = dst + node_path[len(src):]
                to_move.append((node_path, new_path))
        
        for old_path, new_path in to_move:
            self.nodes[new_path] = self.nodes[old_path]
            del self.nodes[old_path]
        
        return True
    
    # ==================== LEVEL 4 ====================
    
    def search(self, path: str, pattern: str) -> list[str]:
        """
        Search for files/dirs containing pattern in name.
        Search recursively starting from path.
        Return full paths in alphabetical order.
        """
        if path not in self.nodes:
            return []
        
        path_prefix = path if path == '/' else path + '/'
        results = []
        
        # Check path itself
        if pattern in self._get_name(path):
            results.append(path)
        
        # Search descendants
        for node_path in self.nodes:
            if node_path.startswith(path_prefix) or (path == '/' and node_path != '/'):
                name = self._get_name(node_path)
                if pattern in name:
                    results.append(node_path)
        
        results.sort()
        return results
    
    def get_dir_size(self, path: str) -> int:
        """
        Get total size of all files in directory (recursive).
        Return 0 if path doesn't exist or is a file.
        """
        if path not in self.nodes or self.nodes[path]['type'] != 'dir':
            return 0
        
        path_prefix = path if path == '/' else path + '/'
        total = 0
        
        for node_path, node_info in self.nodes.items():
            if node_path == path:
                continue
            if node_path.startswith(path_prefix) or (path == '/' and node_path != '/'):
                if node_info['type'] == 'file':
                    total += node_info.get('size', 0)
        
        return total
    
    def find_files_by_extension(self, path: str, extension: str) -> list[str]:
        """
        Find all files with given extension.
        Extension should not include dot (e.g., "txt" not ".txt").
        Return full paths in alphabetical order.
        """
        if path not in self.nodes:
            return []
        
        path_prefix = path if path == '/' else path + '/'
        results = []
        
        for node_path, node_info in self.nodes.items():
            if node_path == path or node_path.startswith(path_prefix) or (path == '/' and node_path != '/'):
                if node_info['type'] == 'file':
                    if node_path.endswith('.' + extension):
                        results.append(node_path)
        
        results.sort()
        return results


# ==================== TESTS ====================

def test_filesystem():
    fs = FileSystem()
    
    # Level 1
    assert fs.mkdir("/home") == True
    assert fs.mkdir("/home/user") == True
    assert fs.mkdir("/home") == False  # Already exists
    assert fs.mkdir("/var/log") == False  # Parent doesn't exist
    assert fs.ls("/") == ["home"]
    assert fs.ls("/home") == ["user"]
    assert fs.is_dir("/home") == True
    print("✓ Level 1 passed!")
    
    # Level 2
    assert fs.create_file("/home/user/file.txt", "Hello World") == True
    assert fs.create_file("/home/user/file.txt", "x") == False  # Exists
    assert fs.read_file("/home/user/file.txt") == "Hello World"
    assert fs.read_file("/home") is None  # Is a directory
    assert fs.write_file("/home/user/file.txt", "New content") == True
    assert fs.read_file("/home/user/file.txt") == "New content"
    assert fs.append_file("/home/user/file.txt", "!") == True
    assert fs.read_file("/home/user/file.txt") == "New content!"
    print("✓ Level 2 passed!")
    
    # Level 3
    assert fs.delete("/home/user") == False  # Not empty
    assert fs.delete("/home/user/file.txt") == True
    assert fs.delete("/home/user") == True  # Now empty
    
    fs.mkdir("/home/user")
    fs.mkdir("/home/user/docs")
    fs.create_file("/home/user/docs/readme.txt", "Read me")
    
    assert fs.delete_recursive("/home/user") == 3  # user, docs, readme.txt
    print("✓ Level 3 passed!")
    
    # Level 4
    fs.mkdir("/projects")
    fs.create_file("/projects/main.py", "x" * 100)
    fs.create_file("/projects/utils.py", "x" * 50)
    fs.mkdir("/projects/tests")
    fs.create_file("/projects/tests/test_main.py", "x" * 75)
    
    results = fs.search("/", "main")
    assert "/projects/main.py" in results
    assert "/projects/tests/test_main.py" in results
    
    size = fs.get_dir_size("/projects")
    assert size == 225  # 100 + 50 + 75
    
    py_files = fs.find_files_by_extension("/", "py")
    assert len(py_files) == 3
    print("✓ Level 4 passed!")
    
    print("\n🎉 File System: All tests passed!\n")


# ==============================================================================
# PROBLEM 5: EVENT SCHEDULER
# ==============================================================================
"""
Build an event scheduling system.

Level 1: Add events, get events by ID
Level 2: Get events in time range
Level 3: Recurring events
Level 4: Conflict detection, busy times
"""

class EventScheduler:
    def __init__(self):
        self.events = {}      # event_id -> event_info
        self.next_id = 1
    
    # ==================== LEVEL 1 ====================
    
    def add_event(self, title: str, start_time: int, end_time: int) -> int | None:
        """
        Add an event.
        Return event ID, or None if end_time <= start_time.
        """
        if end_time <= start_time:
            return None
        
        event_id = self.next_id
        self.next_id += 1
        
        self.events[event_id] = {
            'id': event_id,
            'title': title,
            'start_time': start_time,
            'end_time': end_time,
            'recurring': None  # For Level 3
        }
        
        return event_id
    
    def get_event(self, event_id: int) -> dict | None:
        """Get event by ID."""
        return self.events.get(event_id)
    
    def delete_event(self, event_id: int) -> bool:
        """Delete event. Return True if deleted."""
        if event_id in self.events:
            del self.events[event_id]
            return True
        return False
    
    def update_event(self, event_id: int, title: str = None,
                     start_time: int = None, end_time: int = None) -> bool:
        """Update event fields. Return False if event doesn't exist."""
        if event_id not in self.events:
            return False
        
        event = self.events[event_id]
        
        if title is not None:
            event['title'] = title
        if start_time is not None:
            event['start_time'] = start_time
        if end_time is not None:
            event['end_time'] = end_time
        
        # Validate times
        if event['end_time'] <= event['start_time']:
            return False
        
        return True
    
    # ==================== LEVEL 2 ====================
    
    def get_events_in_range(self, range_start: int, range_end: int) -> list[dict]:
        """
        Get all events that overlap with [range_start, range_end].
        An event overlaps if: event_start < range_end AND event_end > range_start
        Return sorted by start_time, then by event_id.
        """
        results = []
        
        for event in self.events.values():
            event_start = event['start_time']
            event_end = event['end_time']
            
            # Check overlap
            if event_start < range_end and event_end > range_start:
                results.append(event)
        
        results.sort(key=lambda x: (x['start_time'], x['id']))
        return results
    
    def get_events_on_day(self, day_start: int, day_end: int) -> list[dict]:
        """
        Get events that START within the given day.
        """
        results = []
        
        for event in self.events.values():
            if day_start <= event['start_time'] < day_end:
                results.append(event)
        
        results.sort(key=lambda x: (x['start_time'], x['id']))
        return results
    
    # ==================== LEVEL 3 ====================
    
    def add_recurring_event(self, title: str, start_time: int, end_time: int,
                            interval: int, occurrences: int) -> list[int]:
        """
        Add a recurring event.
        interval: time between starts of consecutive events
        occurrences: total number of events to create
        
        Return list of created event IDs.
        """
        if end_time <= start_time or occurrences <= 0:
            return []
        
        event_ids = []
        current_start = start_time
        duration = end_time - start_time
        
        for i in range(occurrences):
            event_id = self.add_event(title, current_start, current_start + duration)
            if event_id:
                self.events[event_id]['recurring'] = {
                    'interval': interval,
                    'occurrence': i + 1,
                    'total': occurrences
                }
                event_ids.append(event_id)
            current_start += interval
        
        return event_ids
    
    def get_recurring_events(self, event_id: int) -> list[dict]:
        """
        Get all events in the same recurring series.
        Return empty list if event doesn't exist or isn't recurring.
        """
        if event_id not in self.events:
            return []
        
        event = self.events[event_id]
        if event['recurring'] is None:
            return []
        
        # Find all events with same title and interval
        title = event['title']
        interval = event['recurring']['interval']
        
        results = []
        for e in self.events.values():
            if (e['title'] == title and 
                e['recurring'] is not None and
                e['recurring']['interval'] == interval):
                results.append(e)
        
        results.sort(key=lambda x: x['start_time'])
        return results
    
    # ==================== LEVEL 4 ====================
    
    def has_conflict(self, start_time: int, end_time: int, 
                     exclude_event_id: int = None) -> bool:
        """
        Check if new event would conflict with existing events.
        Optionally exclude an event (useful for updates).
        """
        for event in self.events.values():
            if exclude_event_id and event['id'] == exclude_event_id:
                continue
            
            # Check overlap
            if event['start_time'] < end_time and event['end_time'] > start_time:
                return True
        
        return False
    
    def get_conflicts(self, event_id: int) -> list[dict]:
        """
        Get all events that conflict with given event.
        """
        if event_id not in self.events:
            return []
        
        event = self.events[event_id]
        start = event['start_time']
        end = event['end_time']
        
        conflicts = []
        for e in self.events.values():
            if e['id'] == event_id:
                continue
            if e['start_time'] < end and e['end_time'] > start:
                conflicts.append(e)
        
        conflicts.sort(key=lambda x: (x['start_time'], x['id']))
        return conflicts
    
    def get_free_slots(self, range_start: int, range_end: int,
                       min_duration: int) -> list[tuple[int, int]]:
        """
        Find free time slots within range.
        Return slots that are at least min_duration long.
        Return as list of (start, end) tuples.
        """
        # Get all events in range
        events_in_range = self.get_events_in_range(range_start, range_end)
        
        if not events_in_range:
            if range_end - range_start >= min_duration:
                return [(range_start, range_end)]
            return []
        
        # Sort by start time
        events_in_range.sort(key=lambda x: x['start_time'])
        
        free_slots = []
        current_time = range_start
        
        for event in events_in_range:
            event_start = max(event['start_time'], range_start)
            event_end = min(event['end_time'], range_end)
            
            # Gap before this event
            if event_start > current_time:
                gap_duration = event_start - current_time
                if gap_duration >= min_duration:
                    free_slots.append((current_time, event_start))
            
            current_time = max(current_time, event_end)
        
        # Gap after last event
        if range_end > current_time:
            gap_duration = range_end - current_time
            if gap_duration >= min_duration:
                free_slots.append((current_time, range_end))
        
        return free_slots


# ==================== TESTS ====================

def test_event_scheduler():
    scheduler = EventScheduler()
    
    # Level 1
    id1 = scheduler.add_event("Meeting", 100, 200)
    id2 = scheduler.add_event("Lunch", 200, 300)
    assert id1 == 1
    assert id2 == 2
    assert scheduler.add_event("Invalid", 100, 50) is None
    assert scheduler.get_event(1)['title'] == "Meeting"
    assert scheduler.update_event(1, title="Team Meeting") == True
    print("✓ Level 1 passed!")
    
    # Level 2
    scheduler.add_event("Coffee", 150, 180)
    events = scheduler.get_events_in_range(120, 250)
    assert len(events) == 3  # All overlap with this range
    
    events = scheduler.get_events_in_range(100, 150)
    assert len(events) == 1  # Only Meeting starts before 150
    print("✓ Level 2 passed!")
    
    # Level 3
    scheduler2 = EventScheduler()
    ids = scheduler2.add_recurring_event("Daily Standup", 900, 930, 
                                          interval=2400, occurrences=5)
    assert len(ids) == 5
    
    series = scheduler2.get_recurring_events(ids[0])
    assert len(series) == 5
    print("✓ Level 3 passed!")
    
    # Level 4
    scheduler3 = EventScheduler()
    scheduler3.add_event("Block1", 100, 200)
    scheduler3.add_event("Block2", 300, 400)
    
    assert scheduler3.has_conflict(150, 250) == True   # Overlaps Block1
    assert scheduler3.has_conflict(200, 300) == False  # In the gap
    assert scheduler3.has_conflict(250, 350) == True   # Overlaps Block2
    
    free = scheduler3.get_free_slots(0, 500, min_duration=50)
    assert (0, 100) in free      # Before Block1
    assert (200, 300) in free    # Between blocks
    assert (400, 500) in free    # After Block2
    print("✓ Level 4 passed!")
    
    print("\n🎉 Event Scheduler: All tests passed!\n")


# ==============================================================================
# PROBLEM 6: RATE LIMITER
# ==============================================================================
"""
Implement a rate limiting system.

Level 1: Basic fixed window rate limiter
Level 2: Sliding window rate limiter
Level 3: Per-user rate limits
Level 4: Token bucket algorithm
"""

class RateLimiter:
    def __init__(self):
        # Level 1-2: user_id -> list of request timestamps
        self.requests = defaultdict(list)
        
        # Level 3: user_id -> custom limit
        self.custom_limits = {}
        self.default_limit = 10  # Default requests per window
        self.default_window = 60  # Default window in seconds
        
        # Level 4: Token bucket - user_id -> (tokens, last_update_time)
        self.buckets = {}
        self.bucket_capacity = 10
        self.refill_rate = 1  # tokens per second
    
    # ==================== LEVEL 1 ====================
    
    def is_allowed_fixed_window(self, user_id: str, current_time: int,
                                 max_requests: int, window_size: int) -> bool:
        """
        Fixed window rate limiter.
        Check if request is allowed based on requests in current window.
        Window starts at time 0 and resets every window_size seconds.
        
        Example: window_size=60, current_time=65 -> window is [60, 120)
        """
        # Calculate current window start
        window_start = (current_time // window_size) * window_size
        
        # Count requests in current window
        count = sum(
            1 for t in self.requests[user_id]
            if window_start <= t < window_start + window_size
        )
        
        if count >= max_requests:
            return False
        
        # Allow and record request
        self.requests[user_id].append(current_time)
        return True
    
    def get_request_count(self, user_id: str, window_start: int, 
                          window_end: int) -> int:
        """Get count of requests in time range."""
        return sum(
            1 for t in self.requests[user_id]
            if window_start <= t < window_end
        )
    
    # ==================== LEVEL 2 ====================
    
    def is_allowed_sliding_window(self, user_id: str, current_time: int,
                                   max_requests: int, window_size: int) -> bool:
        """
        Sliding window rate limiter.
        Check requests in the last window_size seconds.
        
        More accurate than fixed window but slightly more expensive.
        """
        window_start = current_time - window_size
        
        # Clean old requests (optimization)
        self.requests[user_id] = [
            t for t in self.requests[user_id]
            if t > window_start
        ]
        
        if len(self.requests[user_id]) >= max_requests:
            return False
        
        self.requests[user_id].append(current_time)
        return True
    
    def time_until_allowed(self, user_id: str, current_time: int,
                           max_requests: int, window_size: int) -> int:
        """
        If rate limited, return seconds until next request is allowed.
        Return 0 if request is currently allowed.
        """
        window_start = current_time - window_size
        
        recent_requests = [
            t for t in self.requests[user_id]
            if t > window_start
        ]
        
        if len(recent_requests) < max_requests:
            return 0
        
        # Find oldest request that's still in window
        oldest_in_window = min(recent_requests)
        
        # Time until that request falls out of window
        return (oldest_in_window + window_size) - current_time + 1
    
    # ==================== LEVEL 3 ====================
    
    def set_user_limit(self, user_id: str, max_requests: int, 
                       window_size: int) -> None:
        """Set custom rate limit for a user."""
        self.custom_limits[user_id] = {
            'max_requests': max_requests,
            'window_size': window_size
        }
    
    def is_allowed_user(self, user_id: str, current_time: int) -> bool:
        """
        Check if request is allowed using user's custom limit or default.
        Uses sliding window algorithm.
        """
        if user_id in self.custom_limits:
            limit = self.custom_limits[user_id]
            max_req = limit['max_requests']
            window = limit['window_size']
        else:
            max_req = self.default_limit
            window = self.default_window
        
        return self.is_allowed_sliding_window(user_id, current_time, 
                                               max_req, window)
    
    def get_user_stats(self, user_id: str, current_time: int) -> dict:
        """
        Get rate limit stats for user.
        """
        if user_id in self.custom_limits:
            limit = self.custom_limits[user_id]
            max_req = limit['max_requests']
            window = limit['window_size']
        else:
            max_req = self.default_limit
            window = self.default_window
        
        window_start = current_time - window
        recent_count = sum(
            1 for t in self.requests[user_id]
            if t > window_start
        )
        
        return {
            'user_id': user_id,
            'max_requests': max_req,
            'window_size': window,
            'current_count': recent_count,
            'remaining': max(0, max_req - recent_count)
        }
    
    # ==================== LEVEL 4 ====================
    
    def token_bucket_request(self, user_id: str, current_time: int,
                              tokens_required: int = 1) -> bool:
        """
        Token bucket rate limiter.
        - Bucket starts full (capacity tokens)
        - Tokens refill at refill_rate per second
        - Request requires tokens_required tokens
        
        Return True if request is allowed.
        """
        # Initialize bucket if needed
        if user_id not in self.buckets:
            self.buckets[user_id] = {
                'tokens': self.bucket_capacity,
                'last_update': current_time
            }
        
        bucket = self.buckets[user_id]
        
        # Refill tokens based on time passed
        time_passed = current_time - bucket['last_update']
        new_tokens = bucket['tokens'] + (time_passed * self.refill_rate)
        bucket['tokens'] = min(new_tokens, self.bucket_capacity)
        bucket['last_update'] = current_time
        
        # Check if we have enough tokens
        if bucket['tokens'] >= tokens_required:
            bucket['tokens'] -= tokens_required
            return True
        
        return False
    
    def get_bucket_status(self, user_id: str, current_time: int) -> dict:
        """Get current token bucket status."""
        if user_id not in self.buckets:
            return {
                'user_id': user_id,
                'tokens': self.bucket_capacity,
                'capacity': self.bucket_capacity
            }
        
        bucket = self.buckets[user_id]
        
        # Calculate current tokens
        time_passed = current_time - bucket['last_update']
        current_tokens = min(
            bucket['tokens'] + (time_passed * self.refill_rate),
            self.bucket_capacity
        )
        
        return {
            'user_id': user_id,
            'tokens': current_tokens,
            'capacity': self.bucket_capacity
        }
    
    def set_bucket_config(self, capacity: int, refill_rate: float) -> None:
        """Configure token bucket parameters."""
        self.bucket_capacity = capacity
        self.refill_rate = refill_rate


# ==================== TESTS ====================

def test_rate_limiter():
    limiter = RateLimiter()
    
    # Level 1: Fixed window
    for i in range(5):
        assert limiter.is_allowed_fixed_window("user1", i, max_requests=5, 
                                                window_size=10) == True
    assert limiter.is_allowed_fixed_window("user1", 5, max_requests=5, 
                                            window_size=10) == False
    # New window at time 10
    assert limiter.is_allowed_fixed_window("user1", 10, max_requests=5, 
                                            window_size=10) == True
    print("✓ Level 1 passed!")
    
    # Level 2: Sliding window
    limiter2 = RateLimiter()
    for i in range(3):
        assert limiter2.is_allowed_sliding_window("user2", i, max_requests=3,
                                                   window_size=10) == True
    assert limiter2.is_allowed_sliding_window("user2", 3, max_requests=3,
                                               window_size=10) == False
    
    wait_time = limiter2.time_until_allowed("user2", 5, max_requests=3, 
                                             window_size=10)
    assert wait_time > 0
    print("✓ Level 2 passed!")
    
    # Level 3: Per-user limits
    limiter3 = RateLimiter()
    limiter3.set_user_limit("premium", max_requests=100, window_size=60)
    limiter3.set_user_limit("basic", max_requests=5, window_size=60)
    
    for i in range(10):
        assert limiter3.is_allowed_user("premium", i) == True
    
    for i in range(5):
        assert limiter3.is_allowed_user("basic", i) == True
    assert limiter3.is_allowed_user("basic", 5) == False
    
    stats = limiter3.get_user_stats("premium", 10)
    assert stats['remaining'] == 90
    print("✓ Level 3 passed!")
    
    # Level 4: Token bucket
    limiter4 = RateLimiter()
    limiter4.set_bucket_config(capacity=5, refill_rate=1)
    
    # Use all tokens
    for i in range(5):
        assert limiter4.token_bucket_request("user4", 0) == True
    assert limiter4.token_bucket_request("user4", 0) == False
    
    # Wait for refill (3 seconds = 3 tokens)
    assert limiter4.token_bucket_request("user4", 3, tokens_required=2) == True
    
    status = limiter4.get_bucket_status("user4", 3)
    assert status['tokens'] == 1  # 3 refilled, used 2
    print("✓ Level 4 passed!")
    
    print("\n🎉 Rate Limiter: All tests passed!\n")


# ==============================================================================
# RUN ALL MEDIUM TESTS
# ==============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("MEDIUM PROBLEMS - TEST SUITE")
    print("=" * 60 + "\n")
    
    test_filesystem()
    test_event_scheduler()
    test_rate_limiter()
    
    print("=" * 60)
    print("ALL MEDIUM PROBLEMS COMPLETED!")
    print("=" * 60)
