"""
Task Scheduler - Advanced scheduling system for automation tasks
"""
import json
import threading
import time
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict
import sqlite3


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class TaskType(Enum):
    """Types of automation tasks"""
    ONE_TIME = "one_time"
    RECURRING = "recurring"
    INTERVAL = "interval"
    CRON = "cron"


@dataclass
class Task:
    """Automation task definition"""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    task_type: TaskType = TaskType.ONE_TIME
    profile_ids: Optional[List[int]] = None
    action_type: str = ""
    action_params: Optional[Dict[str, Any]] = None
    schedule_time: Optional[datetime] = None
    interval_minutes: int = 0
    cron_expression: str = ""
    status: TaskStatus = TaskStatus.PENDING
    created_at: Optional[datetime] = None
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    run_count: int = 0
    max_runs: int = 0  # 0 = unlimited
    enabled: bool = True
    callback: Optional[Callable[..., Any]] = None
    
    def __post_init__(self):
        if self.profile_ids is None:
            self.profile_ids = []
        if self.action_params is None:
            self.action_params = {}
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        data = asdict(self)
        # Convert enums to strings
        data['task_type'] = self.task_type.value
        data['status'] = self.status.value
        # Convert datetime to ISO format
        for key in ['schedule_time', 'created_at', 'last_run', 'next_run']:
            if data.get(key):
                data[key] = data[key].isoformat()
        # Remove callback (not serializable)
        data.pop('callback', None)
        # Convert lists and dicts to JSON strings
        data['profile_ids'] = json.dumps(self.profile_ids)
        data['action_params'] = json.dumps(self.action_params)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create task from dictionary"""
        # Convert strings back to enums
        if isinstance(data.get('task_type'), str):
            data['task_type'] = TaskType(data['task_type'])
        if isinstance(data.get('status'), str):
            data['status'] = TaskStatus(data['status'])
        # Convert ISO format to datetime
        for key in ['schedule_time', 'created_at', 'last_run', 'next_run']:
            if data.get(key) and isinstance(data[key], str):
                data[key] = datetime.fromisoformat(data[key])
        # Parse JSON strings
        if isinstance(data.get('profile_ids'), str):
            data['profile_ids'] = json.loads(data['profile_ids'])
        if isinstance(data.get('action_params'), str):
            data['action_params'] = json.loads(data['action_params'])
        return cls(**data)


class TaskScheduler:
    """Professional task scheduler with persistence"""
    
    def __init__(self, db_path: str = "tasks.db"):
        self.db_path = db_path
        self.tasks: Dict[int, Task] = {}
        self.running = False
        self.scheduler_thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self._init_database()
        self._load_tasks()
    
    def _init_database(self):
        """Initialize task database"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        c.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                task_type TEXT NOT NULL,
                profile_ids TEXT,
                action_type TEXT NOT NULL,
                action_params TEXT,
                schedule_time TEXT,
                interval_minutes INTEGER DEFAULT 0,
                cron_expression TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT,
                last_run TEXT,
                next_run TEXT,
                run_count INTEGER DEFAULT 0,
                max_runs INTEGER DEFAULT 0,
                enabled INTEGER DEFAULT 1
            )
        """)
        
        c.execute("""
            CREATE TABLE IF NOT EXISTS task_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                executed_at TEXT NOT NULL,
                status TEXT NOT NULL,
                message TEXT,
                duration_seconds REAL,
                FOREIGN KEY (task_id) REFERENCES tasks (id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _load_tasks(self):
        """Load tasks from database"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        c.execute("SELECT * FROM tasks WHERE enabled = 1")
        rows = c.fetchall()
        
        for row in rows:
            task_data = dict(row)
            task = Task.from_dict(task_data)
            if task.id is not None:
                self.tasks[task.id] = task
        
        conn.close()
        print(f"📋 Loaded {len(self.tasks)} tasks from database")
    
    def add_task(self, task: Task) -> int:
        """Add a new task"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            task_data = task.to_dict()
            task_data.pop('id', None)  # Remove id for insertion
            
            columns = ', '.join(task_data.keys())
            placeholders = ', '.join(['?' for _ in task_data])
            
            c.execute(
                f"INSERT INTO tasks ({columns}) VALUES ({placeholders})",
                list(task_data.values())
            )
            
            task_id = c.lastrowid
            task.id = task_id
            
            # Calculate next run
            self._calculate_next_run(task)
            
            # Update next_run in database
            if task.next_run:
                c.execute(
                    "UPDATE tasks SET next_run = ? WHERE id = ?",
                    (task.next_run.isoformat(), task_id)
                )
            
            conn.commit()
            conn.close()
            
            if task_id is not None:
                self.tasks[task_id] = task
                print(f"✅ Added task: {task.name} (ID: {task_id})")
            
            return task_id if task_id is not None else 0
    
    def update_task(self, task: Task):
        """Update existing task"""
        with self._lock:
            if task.id not in self.tasks:
                raise ValueError(f"Task {task.id} not found")
            
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            task_data = task.to_dict()
            task_id = task_data.pop('id')
            
            set_clause = ', '.join([f"{k} = ?" for k in task_data.keys()])
            values = list(task_data.values()) + [task_id]
            
            c.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", values)
            conn.commit()
            conn.close()
            
            self.tasks[task_id] = task
            print(f"✅ Updated task: {task.name} (ID: {task_id})")
    
    def delete_task(self, task_id: int):
        """Delete a task"""
        with self._lock:
            if task_id not in self.tasks:
                return
            
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            c.execute("DELETE FROM task_logs WHERE task_id = ?", (task_id,))
            conn.commit()
            conn.close()
            
            del self.tasks[task_id]
            print(f"🗑️ Deleted task: {task_id}")
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """Get task by ID"""
        return self.tasks.get(task_id)
    
    def get_all_tasks(self) -> List[Task]:
        """Get all tasks"""
        return list(self.tasks.values())
    
    def _calculate_next_run(self, task: Task):
        """Calculate next run time for a task"""
        now = datetime.now()
        
        if task.task_type == TaskType.ONE_TIME:
            if task.schedule_time and task.schedule_time > now:
                task.next_run = task.schedule_time
            else:
                task.next_run = None
        
        elif task.task_type == TaskType.INTERVAL:
            if task.last_run:
                task.next_run = task.last_run + timedelta(minutes=task.interval_minutes)
            else:
                task.next_run = now + timedelta(minutes=task.interval_minutes)
        
        elif task.task_type == TaskType.RECURRING:
            # Daily recurring at specified time
            if task.schedule_time:
                next_time = task.schedule_time.replace(
                    year=now.year,
                    month=now.month,
                    day=now.day
                )
                if next_time <= now:
                    next_time += timedelta(days=1)
                task.next_run = next_time
        
        elif task.task_type == TaskType.CRON:
            # Simple cron parsing (can be enhanced with croniter library)
            # For now, just set to next minute
            task.next_run = now + timedelta(minutes=1)
    
    def _execute_task(self, task: Task):
        """Execute a task"""
        print(f"▶️ Executing task: {task.name}")
        start_time = time.time()
        
        try:
            task.status = TaskStatus.RUNNING
            task.last_run = datetime.now()
            task.run_count += 1
            
            # Execute callback if provided
            if task.callback:
                result = task.callback(task)
                status = TaskStatus.COMPLETED if result else TaskStatus.FAILED
                message = "Task completed successfully" if result else "Task failed"
            else:
                status = TaskStatus.COMPLETED
                message = "No callback provided"
            
            task.status = status
            duration = time.time() - start_time
            
            # Log execution
            if task.id is not None:
                self._log_execution(task.id, status.value, message, duration)
            
            # Calculate next run
            if task.max_runs == 0 or task.run_count < task.max_runs:
                self._calculate_next_run(task)
            else:
                task.next_run = None
                task.enabled = False
            
            # Update database
            self.update_task(task)
            
            print(f"✅ Task completed: {task.name} in {duration:.2f}s")
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            duration = time.time() - start_time
            message = f"Task failed: {str(e)}"
            if task.id is not None:
                self._log_execution(task.id, TaskStatus.FAILED.value, message, duration)
            print(f"❌ Task failed: {task.name} - {e}")
            import traceback
            traceback.print_exc()
    
    def _log_execution(self, task_id: int, status: str, message: str, duration: float):
        """Log task execution"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("""
            INSERT INTO task_logs (task_id, executed_at, status, message, duration_seconds)
            VALUES (?, ?, ?, ?, ?)
        """, (task_id, datetime.now().isoformat(), status, message, duration))
        
        conn.commit()
        conn.close()
    
    def get_task_logs(self, task_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """Get execution logs for a task"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        c.execute("""
            SELECT * FROM task_logs
            WHERE task_id = ?
            ORDER BY executed_at DESC
            LIMIT ?
        """, (task_id, limit))
        
        rows = c.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def _scheduler_loop(self):
        """Main scheduler loop"""
        print("🔄 Task scheduler started")
        
        while self.running:
            try:
                now = datetime.now()
                
                with self._lock:
                    for task in list(self.tasks.values()):
                        if not task.enabled:
                            continue
                        
                        if task.status == TaskStatus.RUNNING:
                            continue
                        
                        if task.next_run and task.next_run <= now:
                            # Execute in separate thread
                            threading.Thread(
                                target=self._execute_task,
                                args=(task,),
                                daemon=True
                            ).start()
                
                time.sleep(1)  # Check every second
                
            except Exception as e:
                print(f"❌ Scheduler error: {e}")
                import traceback
                traceback.print_exc()
        
        print("⏹️ Task scheduler stopped")
    
    def start(self):
        """Start the scheduler"""
        if self.running:
            return
        
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        print("🚀 Task scheduler is running")
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        print("🛑 Task scheduler stopped")
    
    def pause_task(self, task_id: int):
        """Pause a task"""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.PAUSED
            task.enabled = False
            self.update_task(task)
    
    def resume_task(self, task_id: int):
        """Resume a paused task"""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.PENDING
            task.enabled = True
            self._calculate_next_run(task)
            self.update_task(task)
    
    def execute_now(self, task_id: int):
        """Execute a task immediately"""
        task = self.get_task(task_id)
        if task:
            threading.Thread(
                target=self._execute_task,
                args=(task,),
                daemon=True
            ).start()
