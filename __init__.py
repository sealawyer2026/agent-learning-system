"""
Agent Learning System - Self-Evolving AI Agent Learning Framework
"""

__version__ = "1.0.0"
__author__ = "Hermes Agent Learning System"

from pathlib import Path
from typing import Dict, List, Optional

# Version info
VERSION = __version__
PACKAGE_ROOT = Path(__file__).parent

__all__ = [
    "VERSION",
    "create_learning_system",
    "AgentLearningSystem",
    "SkillManager",
    "MemoryManager",
    "TaskTracker",
]

# Import core components
from .core.manager import SkillManager, MemoryManager, TaskTracker

class AgentLearningSystem:
    """Main learning system class"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.skill_manager = SkillManager()
        self.memory_manager = MemoryManager()
        self.task_tracker = TaskTracker()
        
    def create_skill(self, name: str, category: str, steps: List[Dict], **kwargs):
        return self.skill_manager.create_skill(name, category, steps, **kwargs)
    
    def get_system_status(self):
        return {
            'version': VERSION,
            'skills': len(self.skill_manager.list_skills())
        }

def create_learning_system(config: Dict = None) -> AgentLearningSystem:
    return AgentLearningSystem(config)
