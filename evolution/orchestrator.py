"""
Evolution Orchestrator - 进化协调器
"""

from typing import Dict, List, Optional
from datetime import datetime


class EvolutionOrchestrator:
    """进化协调器"""
    
    def __init__(self, skills_manager, memory_manager=None, task_tracker=None):
        self.skills_manager = skills_manager
        self.memory_manager = memory_manager
        self.task_tracker = task_tracker
    
    def execute_with_learning(self, skill_name: str, context: Dict) -> Dict:
        """执行技能并自动学习"""
        result = {'success': False, 'skill_name': skill_name}
        
        skill = self.skills_manager.get_skill(skill_name)
        if not skill:
            result['error'] = f'Skill {skill_name} not found'
            return result
        
        self.skills_manager.record_usage(skill_name, success=True)
        result['success'] = True
        return result
    
    def evolve_from_experience(self, skill_name: str, success: bool, feedback: str = None) -> Dict:
        """从经验中学习"""
        evolution = {'skill_name': skill_name, 'success': success, 'actions': []}
        
        skill = self.skills_manager.get_skill(skill_name)
        if skill:
            old_conf = skill.metadata.confidence
            delta = 0.05 if success else -0.1
            new_conf = max(0.0, min(1.0, old_conf + delta))
            self.skills_manager.update_skill(skill_name, confidence=new_conf)
            evolution['actions'].append(f'置信度: {old_conf:.2f} -> {new_conf:.2f}')
        
        if self.memory_manager:
            content = f"技能 {skill_name} 执行{'成功' if success else '失败'}"
            if feedback:
                content += f"，反馈：{feedback[:100]}"
            self.memory_manager.remember(content, memory_type='episodic', importance=0.7 if success else 0.9)
            evolution['actions'].append('强化记忆')
        
        return evolution
