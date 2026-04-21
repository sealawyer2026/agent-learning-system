"""
Federated Learning Coordinator - 联邦学习协调器
"""

from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict
from collections import defaultdict
import hashlib


@dataclass
class SkillUpdate:
    skill_name: str
    delta_confidence: float
    delta_usage_count: int
    new_tags: List[str] = field(default_factory=list)
    timestamp: str = ""


@dataclass
class AgentProfile:
    agent_id: str
    skill_updates: List[SkillUpdate] = field(default_factory=list)
    reputation: float = 0.5
    last_sync: str = ""


class FederatedLearningCoordinator:
    """联邦学习协调器"""
    
    def __init__(self):
        self.local_profile = AgentProfile(
            agent_id=hashlib.md5(datetime.now().isoformat().encode()).hexdigest()[:12],
            last_sync=datetime.now().isoformat()
        )
        self.remote_agents: Dict[str, AgentProfile] = {}
        self.aggregation_history: List[Dict] = []
        self.config = {'aggregation_strategy': 'weighted_average', 'min_contributions': 1}
    
    def register_update(self, skill_name: str, delta_confidence: float,
                        delta_usage_count: int = 1, new_tags: List[str] = None) -> str:
        update = SkillUpdate(
            skill_name=skill_name, delta_confidence=delta_confidence,
            delta_usage_count=delta_usage_count, new_tags=new_tags or [],
            timestamp=datetime.now().isoformat()
        )
        self.local_profile.skill_updates.append(update)
        return skill_name
    
    def trigger_aggregation(self, skill_names: List[str] = None) -> Dict:
        result = {
            'timestamp': datetime.now().isoformat(),
            'aggregated_skills': [],
            'strategy': self.config['aggregation_strategy']
        }
        
        if skill_names is None:
            skill_names = list(set(u.skill_name for u in self.local_profile.skill_updates))
        
        for skill_name in skill_names:
            updates = [u for u in self.local_profile.skill_updates if u.skill_name == skill_name]
            if len(updates) >= self.config['min_contributions']:
                avg_conf = sum(u.delta_confidence for u in updates) / len(updates)
                result['aggregated_skills'].append({
                    'skill_name': skill_name, 'avg_delta_confidence': avg_conf
                })
        
        self.aggregation_history.append(result)
        self.local_profile.last_sync = datetime.now().isoformat()
        return result
    
    def get_aggregation_stats(self) -> Dict:
        return {
            'local_contributions': len(self.local_profile.skill_updates),
            'aggregations_count': len(self.aggregation_history),
            'remote_agents': len(self.remote_agents),
            'last_sync': self.local_profile.last_sync
        }
