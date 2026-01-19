"""
================================================================================
ANTHROPIC CODESIGNAL PRACTICE - ADDITIONAL REPORTED PROBLEMS
================================================================================

These are specific problems reported by candidates that appeared in their
Anthropic assessments. They include both LeetCode-style and system design.

================================================================================
"""

from collections import defaultdict
import re

# ==============================================================================
# PROBLEM 13: EXCLUSIVE TIME OF FUNCTIONS (Stack-based)
# ==============================================================================
"""
This is a REAL Anthropic interview question!

Given logs of function calls, calculate exclusive execution time for each function.
Logs format: "{function_id}:{start|end}:{timestamp}"

Key insight: Use a STACK to track active function calls.
When a new function starts, pause the current one.
When a function ends, resume the previous one.
"""

def exclusive_time(n: int, logs: list[str]) -> list[int]:
    """
    Calculate exclusive time for each function.
    
    Args:
        n: Number of functions (IDs 0 to n-1)
        logs: List of log strings like "0:start:3" or "1:end:5"
    
    Returns:
        List where result[i] = exclusive time for function i
    
    Example:
        n = 2
        logs = ["0:start:0", "1:start:2", "1:end:5", "0:end:6"]
        
        Timeline:
        - Function 0 runs from 0-2 (2 units)
        - Function 1 runs from 2-5 (4 units, including end timestamp)
        - Function 0 resumes from 5-6 (1 unit)
        
        Result: [3, 4]  (function 0 = 2+1, function 1 = 4)
    """
    result = [0] * n
    stack = []  # Stack of (function_id, start_time)
    prev_time = 0
    
    for log in logs:
        parts = log.split(":")
        func_id = int(parts[0])
        action = parts[1]
        timestamp = int(parts[2])
        
        if action == "start":
            # If there's a function running, add time to it
            if stack:
                result[stack[-1]] += timestamp - prev_time
            
            # Push new function onto stack
            stack.append(func_id)
            prev_time = timestamp
        
        else:  # "end"
            # Add time to current function (including this timestamp)
            result[stack[-1]] += timestamp - prev_time + 1
            
            # Pop the function off stack
            stack.pop()
            prev_time = timestamp + 1
    
    return result


def test_exclusive_time():
    # Test 1: Basic case
    result = exclusive_time(2, ["0:start:0", "1:start:2", "1:end:5", "0:end:6"])
    assert result == [3, 4], f"Expected [3, 4], got {result}"
    
    # Test 2: Single function
    result = exclusive_time(1, ["0:start:0", "0:end:3"])
    assert result == [4], f"Expected [4], got {result}"
    
    # Test 3: Recursive calls
    result = exclusive_time(1, ["0:start:0", "0:start:2", "0:end:5", "0:end:6"])
    assert result == [7], f"Expected [7], got {result}"
    
    # Test 4: Multiple functions
    result = exclusive_time(3, [
        "0:start:0", 
        "1:start:2", 
        "2:start:3", 
        "2:end:4", 
        "1:end:5", 
        "0:end:6"
    ])
    assert result == [3, 2, 2], f"Expected [3, 2, 2], got {result}"
    
    print("✓ Exclusive Time of Functions: All tests passed!")


# ==============================================================================
# PROBLEM 14: WEB CRAWLER
# ==============================================================================
"""
This is a REAL Anthropic interview question!

Crawl all URLs under the same domain starting from a given URL.

Key concepts:
- BFS/DFS traversal
- Domain extraction
- Visited set to avoid cycles
- Sorting output lexicographically
"""

class HtmlParser:
    """Mock HTML parser for testing."""
    def __init__(self, graph: dict):
        self.graph = graph
    
    def getUrls(self, url: str) -> list[str]:
        return self.graph.get(url, [])


class WebCrawler:
    def __init__(self, start_url: str):
        self.start_url = start_url
        self.start_domain = self._get_domain(start_url)
    
    def _get_domain(self, url: str) -> str:
        """Extract domain from URL."""
        # Remove protocol
        if "://" in url:
            url = url.split("://")[1]
        # Get domain (before first /)
        domain = url.split("/")[0]
        return domain
    
    def crawl(self, html_parser) -> list[str]:
        """
        Crawl all URLs in the same domain.
        Returns URLs in lexicographical order.
        """
        visited = set()
        result = []
        
        # BFS approach
        queue = [self.start_url]
        visited.add(self.start_url)
        
        while queue:
            url = queue.pop(0)
            result.append(url)
            
            # Get linked URLs
            for next_url in html_parser.getUrls(url):
                if next_url in visited:
                    continue
                
                # Check same domain
                if self._get_domain(next_url) != self.start_domain:
                    continue
                
                visited.add(next_url)
                queue.append(next_url)
        
        # Sort lexicographically
        result.sort()
        return result


def test_web_crawler():
    # Test 1: Basic crawl
    graph = {
        "http://example.com": ["http://example.com/a", "http://example.com/b"],
        "http://example.com/a": ["http://example.com/c"],
        "http://example.com/b": ["http://example.com/a"],  # Cycle!
        "http://example.com/c": []
    }
    parser = HtmlParser(graph)
    crawler = WebCrawler("http://example.com")
    result = crawler.crawl(parser)
    expected = [
        "http://example.com",
        "http://example.com/a",
        "http://example.com/b",
        "http://example.com/c"
    ]
    assert result == expected, f"Expected {expected}, got {result}"
    
    # Test 2: Filter different domain
    graph = {
        "http://example.com": ["http://example.com/a", "http://other.com/x"],
        "http://example.com/a": []
    }
    parser = HtmlParser(graph)
    crawler = WebCrawler("http://example.com")
    result = crawler.crawl(parser)
    assert "http://other.com/x" not in result
    
    print("✓ Web Crawler: All tests passed!")


# ==============================================================================
# PROBLEM 15: FIND DUPLICATE FILES
# ==============================================================================
"""
This is a REAL Anthropic interview question!

Parse directory info strings and find files with duplicate content.

Input format: "root/d1/d2 f1.txt(content1) f2.txt(content2)"
Output: Groups of file paths with same content
"""

def find_duplicate_files(paths: list[str]) -> list[list[str]]:
    """
    Find all duplicate files based on content.
    
    Args:
        paths: List of directory info strings
    
    Returns:
        List of groups, where each group contains paths to files with same content
    
    Example:
        paths = [
            "root/a 1.txt(abcd) 2.txt(efgh)",
            "root/c 3.txt(abcd)",
            "root/c/d 4.txt(efgh)"
        ]
        
        Output: [
            ["root/a/1.txt", "root/c/3.txt"],  # Same content "abcd"
            ["root/a/2.txt", "root/c/d/4.txt"]  # Same content "efgh"
        ]
    """
    # content -> list of file paths
    content_to_files = defaultdict(list)
    
    for path_info in paths:
        parts = path_info.split(" ")
        directory = parts[0]
        
        # Parse each file in the directory
        for file_info in parts[1:]:
            # Parse "filename.txt(content)"
            # Find the opening parenthesis
            paren_idx = file_info.index("(")
            filename = file_info[:paren_idx]
            content = file_info[paren_idx + 1:-1]  # Remove ( and )
            
            full_path = f"{directory}/{filename}"
            content_to_files[content].append(full_path)
    
    # Return only groups with 2+ files (duplicates)
    result = [files for files in content_to_files.values() if len(files) >= 2]
    
    return result


def test_find_duplicates():
    # Test 1: Basic duplicates
    paths = [
        "root/a 1.txt(abcd) 2.txt(efgh)",
        "root/c 3.txt(abcd)",
        "root/c/d 4.txt(efgh)"
    ]
    result = find_duplicate_files(paths)
    
    # Convert to sets for comparison (order doesn't matter)
    result_sets = [set(group) for group in result]
    expected_sets = [
        {"root/a/1.txt", "root/c/3.txt"},
        {"root/a/2.txt", "root/c/d/4.txt"}
    ]
    
    for exp in expected_sets:
        assert exp in result_sets, f"Missing group {exp}"
    
    # Test 2: No duplicates
    paths = [
        "root 1.txt(a) 2.txt(b) 3.txt(c)"
    ]
    result = find_duplicate_files(paths)
    assert result == [], f"Expected no duplicates, got {result}"
    
    # Test 3: All same content
    paths = [
        "root/a 1.txt(same)",
        "root/b 2.txt(same)",
        "root/c 3.txt(same)"
    ]
    result = find_duplicate_files(paths)
    assert len(result) == 1
    assert len(result[0]) == 3
    
    print("✓ Find Duplicate Files: All tests passed!")


# ==============================================================================
# PROBLEM 16: FACTORY WORKER TIMESHEET SYSTEM
# ==============================================================================
"""
Reported Anthropic problem: Design a factory worker timesheet management system.

Level 1: Clock in/out
Level 2: Calculate hours worked
Level 3: Overtime calculation
Level 4: Reporting and analytics
"""

class TimesheetSystem:
    def __init__(self):
        # worker_id -> list of shifts [{clock_in, clock_out}]
        self.shifts = defaultdict(list)
        
        # worker_id -> worker info
        self.workers = {}
        
        # Configuration
        self.regular_hours_per_day = 8
        self.overtime_multiplier = 1.5
    
    # ==================== LEVEL 1 ====================
    
    def add_worker(self, worker_id: str, name: str, hourly_rate: float) -> bool:
        """Add a new worker."""
        if worker_id in self.workers:
            return False
        
        self.workers[worker_id] = {
            'id': worker_id,
            'name': name,
            'hourly_rate': hourly_rate,
            'currently_clocked_in': False,
            'current_shift_start': None
        }
        return True
    
    def clock_in(self, worker_id: str, timestamp: int) -> bool:
        """
        Clock in a worker.
        Return False if worker doesn't exist or already clocked in.
        """
        if worker_id not in self.workers:
            return False
        
        worker = self.workers[worker_id]
        if worker['currently_clocked_in']:
            return False
        
        worker['currently_clocked_in'] = True
        worker['current_shift_start'] = timestamp
        return True
    
    def clock_out(self, worker_id: str, timestamp: int) -> int | None:
        """
        Clock out a worker.
        Return hours worked in this shift, or None if invalid.
        """
        if worker_id not in self.workers:
            return None
        
        worker = self.workers[worker_id]
        if not worker['currently_clocked_in']:
            return None
        
        shift_start = worker['current_shift_start']
        hours_worked = (timestamp - shift_start) / 3600  # Convert seconds to hours
        
        # Record the shift
        self.shifts[worker_id].append({
            'clock_in': shift_start,
            'clock_out': timestamp,
            'hours': hours_worked
        })
        
        # Reset state
        worker['currently_clocked_in'] = False
        worker['current_shift_start'] = None
        
        return hours_worked
    
    def is_clocked_in(self, worker_id: str) -> bool:
        """Check if worker is currently clocked in."""
        if worker_id not in self.workers:
            return False
        return self.workers[worker_id]['currently_clocked_in']
    
    # ==================== LEVEL 2 ====================
    
    def get_hours_worked(self, worker_id: str, 
                         start_time: int = None, 
                         end_time: int = None) -> float:
        """
        Get total hours worked by a worker.
        Optionally filter by time range.
        """
        if worker_id not in self.workers:
            return 0.0
        
        total = 0.0
        for shift in self.shifts[worker_id]:
            # Check if shift falls within range
            if start_time is not None and shift['clock_out'] < start_time:
                continue
            if end_time is not None and shift['clock_in'] > end_time:
                continue
            
            total += shift['hours']
        
        return total
    
    def get_shifts(self, worker_id: str, 
                   start_time: int = None, 
                   end_time: int = None) -> list[dict]:
        """Get all shifts for a worker."""
        if worker_id not in self.workers:
            return []
        
        result = []
        for shift in self.shifts[worker_id]:
            if start_time is not None and shift['clock_out'] < start_time:
                continue
            if end_time is not None and shift['clock_in'] > end_time:
                continue
            result.append(shift)
        
        return result
    
    def get_worker_status(self, worker_id: str) -> dict | None:
        """Get current status of a worker."""
        if worker_id not in self.workers:
            return None
        
        worker = self.workers[worker_id]
        return {
            'worker_id': worker_id,
            'name': worker['name'],
            'clocked_in': worker['currently_clocked_in'],
            'total_hours': self.get_hours_worked(worker_id),
            'shift_count': len(self.shifts[worker_id])
        }
    
    # ==================== LEVEL 3 ====================
    
    def calculate_pay(self, worker_id: str, 
                      start_time: int, end_time: int) -> dict | None:
        """
        Calculate pay for a period including overtime.
        Overtime = hours beyond regular_hours_per_day per shift.
        """
        if worker_id not in self.workers:
            return None
        
        worker = self.workers[worker_id]
        hourly_rate = worker['hourly_rate']
        
        regular_hours = 0.0
        overtime_hours = 0.0
        
        for shift in self.shifts[worker_id]:
            if shift['clock_out'] < start_time or shift['clock_in'] > end_time:
                continue
            
            hours = shift['hours']
            
            if hours <= self.regular_hours_per_day:
                regular_hours += hours
            else:
                regular_hours += self.regular_hours_per_day
                overtime_hours += hours - self.regular_hours_per_day
        
        regular_pay = regular_hours * hourly_rate
        overtime_pay = overtime_hours * hourly_rate * self.overtime_multiplier
        
        return {
            'worker_id': worker_id,
            'regular_hours': regular_hours,
            'overtime_hours': overtime_hours,
            'regular_pay': regular_pay,
            'overtime_pay': overtime_pay,
            'total_pay': regular_pay + overtime_pay
        }
    
    def get_daily_summary(self, date_start: int, date_end: int) -> dict:
        """
        Get summary of all workers for a date range.
        """
        summary = {
            'total_workers': 0,
            'total_hours': 0.0,
            'total_shifts': 0,
            'workers': []
        }
        
        for worker_id in self.workers:
            hours = self.get_hours_worked(worker_id, date_start, date_end)
            shifts = len(self.get_shifts(worker_id, date_start, date_end))
            
            if hours > 0:
                summary['total_workers'] += 1
                summary['total_hours'] += hours
                summary['total_shifts'] += shifts
                summary['workers'].append({
                    'worker_id': worker_id,
                    'hours': hours,
                    'shifts': shifts
                })
        
        return summary
    
    # ==================== LEVEL 4 ====================
    
    def get_top_workers(self, start_time: int, end_time: int, 
                        limit: int = 5) -> list[tuple[str, float]]:
        """
        Get top workers by hours worked in period.
        Return list of (worker_id, hours).
        """
        worker_hours = []
        
        for worker_id in self.workers:
            hours = self.get_hours_worked(worker_id, start_time, end_time)
            worker_hours.append((worker_id, hours))
        
        # Sort by hours descending
        worker_hours.sort(key=lambda x: -x[1])
        
        return worker_hours[:limit]
    
    def get_late_clock_outs(self, expected_end: int, 
                            tolerance: int = 0) -> list[dict]:
        """
        Find shifts where worker clocked out later than expected.
        """
        late_shifts = []
        
        for worker_id, shifts in self.shifts.items():
            for shift in shifts:
                if shift['clock_out'] > expected_end + tolerance:
                    late_shifts.append({
                        'worker_id': worker_id,
                        'shift': shift,
                        'overtime_seconds': shift['clock_out'] - expected_end
                    })
        
        return late_shifts
    
    def generate_payroll_report(self, start_time: int, 
                                 end_time: int) -> list[dict]:
        """Generate payroll report for all workers."""
        report = []
        
        for worker_id in self.workers:
            pay_info = self.calculate_pay(worker_id, start_time, end_time)
            if pay_info and pay_info['total_pay'] > 0:
                report.append(pay_info)
        
        # Sort by total pay descending
        report.sort(key=lambda x: -x['total_pay'])
        
        return report


def test_timesheet():
    ts = TimesheetSystem()
    
    # Level 1: Clock in/out
    ts.add_worker("W001", "Alice", 25.0)
    ts.add_worker("W002", "Bob", 30.0)
    
    assert ts.clock_in("W001", 0) == True
    assert ts.clock_in("W001", 100) == False  # Already clocked in
    assert ts.is_clocked_in("W001") == True
    
    hours = ts.clock_out("W001", 28800)  # 8 hours in seconds
    assert hours == 8.0
    assert ts.is_clocked_in("W001") == False
    print("✓ Level 1 passed!")
    
    # Level 2: Hours calculation
    ts.clock_in("W001", 100000)
    ts.clock_out("W001", 136000)  # 10 hours
    
    total = ts.get_hours_worked("W001")
    assert total == 18.0  # 8 + 10 hours
    
    shifts = ts.get_shifts("W001")
    assert len(shifts) == 2
    print("✓ Level 2 passed!")
    
    # Level 3: Overtime calculation
    pay = ts.calculate_pay("W001", 0, 200000)
    assert pay['regular_hours'] == 16.0  # 8 + 8
    assert pay['overtime_hours'] == 2.0   # 0 + 2
    print("✓ Level 3 passed!")
    
    # Level 4: Reporting
    ts.clock_in("W002", 0)
    ts.clock_out("W002", 36000)  # 10 hours
    
    top = ts.get_top_workers(0, 200000, limit=2)
    assert top[0][0] == "W001"  # Most hours
    
    report = ts.generate_payroll_report(0, 200000)
    assert len(report) == 2
    print("✓ Level 4 passed!")
    
    print("\n🎉 Timesheet System: All tests passed!\n")


# ==============================================================================
# PROBLEM 17: COURSE MANAGEMENT SYSTEM
# ==============================================================================
"""
Reported Anthropic problem: Build an OOP system for managing courses, grades, and students.

Level 1: Add students, courses
Level 2: Enroll students, record grades
Level 3: Calculate GPA, course statistics
Level 4: Prerequisites, graduation requirements
"""

class CourseManagementSystem:
    def __init__(self):
        self.students = {}      # student_id -> student info
        self.courses = {}       # course_id -> course info
        self.enrollments = defaultdict(dict)  # student_id -> {course_id: grade}
        self.prerequisites = defaultdict(set)  # course_id -> set of prereq course_ids
        
        # Grade point mapping
        self.grade_points = {
            'A+': 4.0, 'A': 4.0, 'A-': 3.7,
            'B+': 3.3, 'B': 3.0, 'B-': 2.7,
            'C+': 2.3, 'C': 2.0, 'C-': 1.7,
            'D+': 1.3, 'D': 1.0, 'D-': 0.7,
            'F': 0.0
        }
    
    # ==================== LEVEL 1 ====================
    
    def add_student(self, student_id: str, name: str) -> bool:
        """Add a new student."""
        if student_id in self.students:
            return False
        
        self.students[student_id] = {
            'id': student_id,
            'name': name,
            'credits_completed': 0
        }
        return True
    
    def add_course(self, course_id: str, name: str, credits: int) -> bool:
        """Add a new course."""
        if course_id in self.courses:
            return False
        
        self.courses[course_id] = {
            'id': course_id,
            'name': name,
            'credits': credits
        }
        return True
    
    def get_student(self, student_id: str) -> dict | None:
        """Get student info."""
        return self.students.get(student_id)
    
    def get_course(self, course_id: str) -> dict | None:
        """Get course info."""
        return self.courses.get(course_id)
    
    # ==================== LEVEL 2 ====================
    
    def enroll(self, student_id: str, course_id: str) -> bool:
        """
        Enroll student in course.
        Return False if student/course doesn't exist or already enrolled.
        """
        if student_id not in self.students:
            return False
        if course_id not in self.courses:
            return False
        if course_id in self.enrollments[student_id]:
            return False
        
        # Check prerequisites
        for prereq in self.prerequisites[course_id]:
            if prereq not in self.enrollments[student_id]:
                return False
            # Must have passed prerequisite (grade != F)
            if self.enrollments[student_id][prereq] == 'F':
                return False
        
        self.enrollments[student_id][course_id] = None  # No grade yet
        return True
    
    def record_grade(self, student_id: str, course_id: str, 
                     grade: str) -> bool:
        """
        Record grade for student in course.
        Return False if not enrolled or invalid grade.
        """
        if student_id not in self.students:
            return False
        if course_id not in self.enrollments[student_id]:
            return False
        if grade not in self.grade_points:
            return False
        
        self.enrollments[student_id][course_id] = grade
        
        # Update credits if passing grade
        if grade != 'F':
            self.students[student_id]['credits_completed'] += self.courses[course_id]['credits']
        
        return True
    
    def get_enrolled_courses(self, student_id: str) -> list[str]:
        """Get list of courses student is enrolled in."""
        return list(self.enrollments.get(student_id, {}).keys())
    
    def get_grade(self, student_id: str, course_id: str) -> str | None:
        """Get student's grade in a course."""
        if student_id not in self.enrollments:
            return None
        return self.enrollments[student_id].get(course_id)
    
    # ==================== LEVEL 3 ====================
    
    def calculate_gpa(self, student_id: str) -> float | None:
        """
        Calculate GPA for student.
        GPA = sum(grade_points * credits) / sum(credits)
        Only include courses with grades.
        """
        if student_id not in self.students:
            return None
        
        total_points = 0.0
        total_credits = 0
        
        for course_id, grade in self.enrollments[student_id].items():
            if grade is None:
                continue  # No grade yet
            
            credits = self.courses[course_id]['credits']
            points = self.grade_points[grade]
            
            total_points += points * credits
            total_credits += credits
        
        if total_credits == 0:
            return 0.0
        
        return round(total_points / total_credits, 2)
    
    def get_course_statistics(self, course_id: str) -> dict | None:
        """
        Get statistics for a course.
        """
        if course_id not in self.courses:
            return None
        
        grades = []
        for student_id, enrollments in self.enrollments.items():
            if course_id in enrollments and enrollments[course_id] is not None:
                grades.append(enrollments[course_id])
        
        if not grades:
            return {
                'course_id': course_id,
                'enrolled': 0,
                'graded': 0,
                'average_gpa': None
            }
        
        # Calculate average
        total_points = sum(self.grade_points[g] for g in grades)
        avg_gpa = total_points / len(grades)
        
        # Count enrolled (including ungraded)
        enrolled = sum(
            1 for s in self.enrollments.values() if course_id in s
        )
        
        return {
            'course_id': course_id,
            'enrolled': enrolled,
            'graded': len(grades),
            'average_gpa': round(avg_gpa, 2),
            'grade_distribution': dict(defaultdict(int, {g: grades.count(g) for g in set(grades)}))
        }
    
    def get_honor_roll(self, min_gpa: float = 3.5) -> list[tuple[str, float]]:
        """
        Get students with GPA >= min_gpa.
        Return list of (student_id, gpa) sorted by GPA descending.
        """
        honor = []
        
        for student_id in self.students:
            gpa = self.calculate_gpa(student_id)
            if gpa is not None and gpa >= min_gpa:
                honor.append((student_id, gpa))
        
        honor.sort(key=lambda x: (-x[1], x[0]))
        return honor
    
    # ==================== LEVEL 4 ====================
    
    def add_prerequisite(self, course_id: str, prereq_id: str) -> bool:
        """Add prerequisite for a course."""
        if course_id not in self.courses or prereq_id not in self.courses:
            return False
        
        self.prerequisites[course_id].add(prereq_id)
        return True
    
    def can_enroll(self, student_id: str, course_id: str) -> dict:
        """
        Check if student can enroll in course.
        Return detailed status.
        """
        if student_id not in self.students:
            return {'can_enroll': False, 'reason': 'Student not found'}
        
        if course_id not in self.courses:
            return {'can_enroll': False, 'reason': 'Course not found'}
        
        if course_id in self.enrollments[student_id]:
            return {'can_enroll': False, 'reason': 'Already enrolled'}
        
        # Check prerequisites
        missing_prereqs = []
        for prereq in self.prerequisites[course_id]:
            if prereq not in self.enrollments[student_id]:
                missing_prereqs.append(prereq)
            elif self.enrollments[student_id][prereq] == 'F':
                missing_prereqs.append(f"{prereq} (failed)")
        
        if missing_prereqs:
            return {
                'can_enroll': False, 
                'reason': 'Missing prerequisites',
                'missing': missing_prereqs
            }
        
        return {'can_enroll': True, 'reason': 'Eligible'}
    
    def check_graduation(self, student_id: str, 
                         required_credits: int,
                         required_gpa: float = 2.0) -> dict:
        """
        Check if student meets graduation requirements.
        """
        if student_id not in self.students:
            return {'eligible': False, 'reason': 'Student not found'}
        
        student = self.students[student_id]
        gpa = self.calculate_gpa(student_id)
        credits = student['credits_completed']
        
        issues = []
        
        if credits < required_credits:
            issues.append(f"Need {required_credits - credits} more credits")
        
        if gpa is None or gpa < required_gpa:
            issues.append(f"GPA {gpa} below required {required_gpa}")
        
        return {
            'eligible': len(issues) == 0,
            'credits_completed': credits,
            'credits_required': required_credits,
            'gpa': gpa,
            'gpa_required': required_gpa,
            'issues': issues
        }
    
    def get_transcript(self, student_id: str) -> dict | None:
        """Generate full transcript for student."""
        if student_id not in self.students:
            return None
        
        student = self.students[student_id]
        courses_taken = []
        
        for course_id, grade in self.enrollments[student_id].items():
            course = self.courses[course_id]
            courses_taken.append({
                'course_id': course_id,
                'course_name': course['name'],
                'credits': course['credits'],
                'grade': grade,
                'grade_points': self.grade_points.get(grade) if grade else None
            })
        
        return {
            'student_id': student_id,
            'name': student['name'],
            'courses': courses_taken,
            'total_credits': student['credits_completed'],
            'gpa': self.calculate_gpa(student_id)
        }


def test_course_management():
    cms = CourseManagementSystem()
    
    # Level 1: Add students and courses
    cms.add_student("S001", "Alice")
    cms.add_student("S002", "Bob")
    cms.add_course("CS101", "Intro to Programming", 3)
    cms.add_course("CS201", "Data Structures", 4)
    cms.add_course("CS301", "Algorithms", 4)
    
    assert cms.get_student("S001")['name'] == "Alice"
    assert cms.get_course("CS101")['credits'] == 3
    print("✓ Level 1 passed!")
    
    # Level 2: Enrollment and grades
    assert cms.enroll("S001", "CS101") == True
    assert cms.enroll("S001", "CS101") == False  # Already enrolled
    assert cms.record_grade("S001", "CS101", "A") == True
    
    assert cms.get_grade("S001", "CS101") == "A"
    print("✓ Level 2 passed!")
    
    # Level 3: GPA and statistics
    cms.enroll("S001", "CS201")
    cms.record_grade("S001", "CS201", "B+")
    
    gpa = cms.calculate_gpa("S001")
    # GPA = (4.0*3 + 3.3*4) / (3+4) = (12 + 13.2) / 7 = 3.6
    assert round(gpa, 1) == 3.6
    
    cms.enroll("S002", "CS101")
    cms.record_grade("S002", "CS101", "A-")
    
    stats = cms.get_course_statistics("CS101")
    assert stats['graded'] == 2
    print("✓ Level 3 passed!")
    
    # Level 4: Prerequisites and graduation
    cms.add_prerequisite("CS201", "CS101")
    cms.add_prerequisite("CS301", "CS201")
    
    # S002 can't enroll in CS201 without passing CS101
    # (They have A- so they should be able to)
    can = cms.can_enroll("S002", "CS201")
    assert can['can_enroll'] == True
    
    # S002 can't enroll in CS301 (missing CS201)
    can = cms.can_enroll("S002", "CS301")
    assert can['can_enroll'] == False
    
    grad = cms.check_graduation("S001", required_credits=120)
    assert grad['eligible'] == False  # Not enough credits
    print("✓ Level 4 passed!")
    
    print("\n🎉 Course Management System: All tests passed!\n")


# ==============================================================================
# RUN ALL TESTS
# ==============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("ADDITIONAL REPORTED PROBLEMS - TEST SUITE")
    print("=" * 60 + "\n")
    
    test_exclusive_time()
    print()
    test_web_crawler()
    print()
    test_find_duplicates()
    print()
    test_timesheet()
    test_course_management()
    
    print("=" * 60)
    print("ALL ADDITIONAL PROBLEMS COMPLETED!")
    print("=" * 60)
