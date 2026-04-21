"""
Core Manager - 技能、记忆、任务管理器
"""

import json
import os
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from enum import Enum


class MemoryType(Enum):
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    PROCEDURAL = "procedural"
    WORKING = "working"


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SkillMetadata:
    name: str
    category: str
    description: str = ""
    tags: List[str] = field(default_factory=list)
    version: int = 1
    confidence: float = 0.5
    usage_count: int = 0
    success_count: int = 0
    created_at: str = ""
    updated_at: str = ""
    dependencies: List[str] = field(default_factory=list)


@dataclass
class SkillStep:
    action: str
    tool: str
    description: str
    parameters: Dict = field(default_factory=dict)


@dataclass
class Skill:
    metadata: SkillMetadata
    steps: List[SkillStep]
    
    def to_dict(self) -> Dict:
        return {
            'metadata': asdict(self.metadata),
            'steps': [asdict(s) for s in self.steps]
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Skill':
        return cls(
            metadata=SkillMetadata(**data['metadata']),
            steps=[SkillStep(**s) for s in data['steps']]
        )


@dataclass
class Memory:
    memory_id: str
    content: str
    memory_type: MemoryType
    importance: float = 0.5
    created_at: str = ""
    last_accessed: str = ""
    access_count: int = 0
    keywords: List[str] = field(default_factory=list)
    context: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.last_accessed:
            self.last_accessed = self.created_at
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d['memory_type'] = self.memory_type.value
        return d
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Memory':
        data = data.copy()
        data['memory_type'] = MemoryType(data.get('memory_type', 'semantic'))
        return cls(**data)


@dataclass
class Task:
    task_id: str
    task_name: str
    skill_name: str
    status: TaskStatus
    started_at: str = ""
    completed_at: str = ""
    duration: float = 0
    context: Dict = field(default_factory=dict)
    result: Dict = field(default_factory=dict)
    steps: List[Dict] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.started_at:
            self.started_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d['status'] = self.status.value
        return d
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        data = data.copy()
        data['status'] = TaskStatus(data.get('status', 'pending'))
        return cls(**data)


class SkillManager:
    """技能管理器"""
    
    def __init__(self, storage_path: str = "~/.agent_learning/skills"):
        self.storage_path = Path(storage_path).expanduser()
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.skills: Dict[str, Skill] = {}
        self._load_all()
    
    def _skill_file(self, name: str) -> Path:
        return self.storage_path / f"{name}.json"
    
    def _load_all(self):
        for file in self.storage_path.glob("*.json"):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    skill = Skill.from_dict(data)
                    self.skills[skill.metadata.name] = skill
            except Exception:
                pass
    
    def _save(self, skill: Skill):
        with open(self._skill_file(skill.metadata.name), 'w', encoding='utf-8') as f:
            json.dump(skill.to_dict(), f, ensure_ascii=False, indent=2)
    
    def create_skill(self, name: str, category: str, steps: List[Dict],
                     description: str = "", tags: List[str] = None,
                     dependencies: List[str] = None) -> Dict:
        if name in self.skills:
            return {'success': False, 'error': f'Skill {name} already exists'}
        
        metadata = SkillMetadata(
            name=name, category=category, description=description or f"Auto-generated: {name}",
            tags=tags or [], dependencies=dependencies or []
        )
        skill_steps = [SkillStep(**s) for s in steps]
        skill = Skill(metadata=metadata, steps=skill_steps)
        self.skills[name] = skill
        self._save(skill)
        return {'success': True, 'skill_name': name}
    
    def get_skill(self, name: str) -> Optional[Skill]:
        return self.skills.get(name)
    
    def list_skills(self, category: str = None) -> List[Skill]:
        skills = list(self.skills.values())
        if category:
            skills = [s for s in skills if s.metadata.category == category]
        return skills
    
    def update_skill(self, name: str, **updates) -> Dict:
        skill = self.skills.get(name)
        if not skill:
            return {'success': False, 'error': f'Skill {name} not found'}
        
        for key, value in updates.items():
            if hasattr(skill.metadata, key):
                setattr(skill.metadata, key, value)
        
        skill.metadata.updated_at = datetime.now().isoformat()
        self._save(skill)
        return {'success': True}
    
    def record_usage(self, name: str, success: bool = True) -> Dict:
        skill = self.skills.get(name)
        if not skill:
            return {'success': False}
        
        skill.metadata.usage_count += 1
        if success:
            skill.metadata.success_count += 1
        
        total = skill.metadata.usage_count
        successes = skill.metadata.success_count
        skill.metadata.confidence = (skill.metadata.confidence * (total - 1) + (1 if success else 0)) / total
        
        self._save(skill)
        return {'success': True, 'confidence': skill.metadata.confidence}


class MemoryManager:
    """记忆管理器"""
    
    def __init__(self, storage_path: str = "~/.agent_learning/memories"):
        self.storage_path = Path(storage_path).expanduser()
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.memories: Dict[str, Memory] = {}
        self._load_all()
    
    def _load_all(self):
        for file in self.storage_path.glob("*.json"):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    memory = Memory.from_dict(data)
                    self.memories[memory.memory_id] = memory
            except Exception:
                pass
    
    def _save(self, memory: Memory):
        file = self.storage_path / f"{memory.memory_id}.json"
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(memory.to_dict(), f, ensure_ascii=False, indent=2)
    
    def remember(self, content: str, memory_type: str = "semantic",
                 importance: float = 0.5, keywords: List[str] = None,
                 context: Dict = None) -> Dict:
        memory_id = hashlib.md5(f"{content}{datetime.now()}".encode()).hexdigest()[:12]
        memory = Memory(
            memory_id=memory_id, content=content,
            memory_type=MemoryType(memory_type), importance=importance,
            keywords=keywords or [], context=context or {}
        )
        self.memories[memory_id] = memory
        self._save(memory)
        return {'success': True, 'memory_id': memory_id}
    
    def recall(self, query: str = None, memory_type: str = None, limit: int = 10) -> List[Memory]:
        results = []
        for memory in self.memories.values():
            if memory_type and memory.memory_type.value != memory_type:
                continue
            score = 0
            if query:
                if query.lower() in memory.content.lower():
                    score += 1
            if not query or score > 0:
                memory.access_count += 1
                memory.last_accessed = datetime.now().isoformat()
                self._save(memory)
                results.append((memory, score + memory.importance))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in results[:limit]]


class TaskTracker:
    """任务跟踪器"""
    
    def __init__(self, storage_path: str = "~/.agent_learning/tasks"):
        self.storage_path = Path(storage_path).expanduser()
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.current_task: Optional[Task] = None
    
    def start_task(self, task_name: str, skill_name: str, context: Dict = None) -> str:
        task_id = hashlib.md5(f"{task_name}{datetime.now()}".encode()).hexdigest()[:12]
        self.current_task = Task(
            task_id=task_id, task_name=task_name, skill_name=skill_name,
            status=TaskStatus.RUNNING, context=context or {}
        )
        return task_id
    
    def complete_task(self, task_id: str = None, success: bool = True, result: Dict = None):
        task = self.current_task
        if task:
            task.status = TaskStatus.COMPLETED if success else TaskStatus.FAILED
            task.completed_at = datetime.now().isoformat()
            task.result = result or {}
            
            from datetime import datetime as dt
            start = dt.fromisoformat(task.started_at)
            end = dt.fromisoformat(task.completed_at)
            task.duration = (end - start).total_seconds()
            
            file = self.storage_path / f"{task.task_id}.json"
            with open(file, 'w', encoding='utf-8') as f:
                json.dump(task.to_dict(), f, ensure_ascii=False, indent=2)
            
            self.current_task = None
    
    def get_task(self, task_id: str) -> Optional[Task]:
        file = self.storage_path / f"{task_id}.json"
        if file.exists():
            with open(file, 'r', encoding='utf-8') as f:
                return Task.from_dict(json.load(f))
        return None
