"""
Active Learning Engine - 主动学习引擎
"""

from datetime import datetime
from typing import Dict, List
from dataclasses import dataclass, asdict
from collections import defaultdict


@dataclass
class LearningTask:
    task_id: str
    skill_name: str
    task_type: str
    status: str = "pending"
    created_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class ActiveLearningEngine:
    """主动学习引擎"""
    
    def __init__(self, skills_manager, memory_manager=None, task_tracker=None):
        self.skills_manager = skills_manager
        self.memory_manager = memory_manager
        self.task_tracker = task_tracker
        self.curiosity_params = {
            'novelty_weight': 0.3, 'uncertainty_weight': 0.3, 'improvement_weight': 0.4
        }
        self.knowledge_gaps: Dict[str, float] = defaultdict(float)
    
    def before_task(self, skill_name: str, context: Dict) -> Dict:
        preparation = {'skill_name': skill_name, 'suggestions': [], 'retrieved_memories': []}
        
        skill = self.skills_manager.get_skill(skill_name)
        if not skill:
            preparation['suggestions'].append({
                'type': 'new_skill', 'priority': 'high',
                'message': f'技能 {skill_name} 不存在'
            })
            return preparation
        
        if skill.metadata.confidence < 0.5:
            preparation['suggestions'].append({
                'type': 'low_confidence', 'priority': 'high',
                'message': f'置信度较低 ({skill.metadata.confidence:.0%})'
            })
        
        if self.memory_manager:
            memories = self.memory_manager.recall(skill_name, limit=5)
            preparation['retrieved_memories'] = [
                {'content': m.content, 'importance': m.importance} for m in memories
            ]
        
        return preparation
    
    def after_task(self, task_id: str, success: bool, result: Dict) -> Dict:
        learning = {'task_id': task_id, 'success': success, 'actions': []}
        
        if self.task_tracker:
            task = self.task_tracker.get_task(task_id)
            if task:
                skill_name = task.skill_name
                skill = self.skills_manager.get_skill(skill_name)
                if skill:
                    old_conf = skill.metadata.confidence
                    new_conf = min(1.0, old_conf + 0.02) if success else max(0.0, old_conf - 0.05)
                    self.skills_manager.update_skill(skill_name, confidence=new_conf)
                    learning['actions'].append(f'更新置信度: {old_conf:.2f} -> {new_conf:.2f}')
        
        if success and self.memory_manager:
            self.memory_manager.remember("技能执行成功", memory_type='episodic', importance=0.6)
            learning['actions'].append('存储成功经验')
        
        return learning
    
    def get_curiosity_learning_plan(self) -> Dict:
        plan = {'generated_at': datetime.now().isoformat(), 'curiosity_scores': [], 'recommended_tasks': []}
        
        skills = self.skills_manager.list_skills()
        
        for skill in skills:
            novelty = 1.0 / (1.0 + skill.metadata.usage_count * 0.5)
            uncertainty = 1.0 - skill.metadata.confidence
            improvement = skill.metadata.confidence < 0.7
            
            combined = (novelty * 0.3 + uncertainty * 0.3 + (1.0 if improvement else 0.0) * 0.4)
            
            plan['curiosity_scores'].append({
                'skill_name': skill.metadata.name,
                'novelty_score': novelty,
                'uncertainty_score': uncertainty,
                'combined_score': combined
            })
        
        plan['curiosity_scores'].sort(key=lambda x: x['combined_score'], reverse=True)
        
        for item in plan['curiosity_scores'][:3]:
            plan['recommended_tasks'].append({
                'skill_name': item['skill_name'],
                'reason': f"好奇心分数: {item['combined_score']:.2f}"
            })
        
        return plan
