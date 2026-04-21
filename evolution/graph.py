"""
Skill Graph - 技能图谱
"""

from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class SkillNode:
    skill_name: str
    category: str
    confidence: float
    usage_count: int
    tags: List[str] = field(default_factory=list)


@dataclass
class SkillRelation:
    source: str
    target: str
    relation_type: str
    weight: float = 1.0


class SkillGraph:
    """技能图谱"""
    
    def __init__(self, skills_manager=None):
        self.skills_manager = skills_manager
        self.nodes: Dict[str, SkillNode] = {}
        self.relations: List[SkillRelation] = []
        self.adjacency: Dict[str, Dict[str, float]] = defaultdict(dict)
        
        if self.skills_manager:
            self.build_from_skills()
    
    def add_node(self, node: SkillNode):
        self.nodes[node.skill_name] = node
    
    def add_relation(self, source: str, target: str, relation_type: str, weight: float = 1.0):
        self.relations.append(SkillRelation(source, target, relation_type, weight))
        self.adjacency[source][target] = weight
    
    def build_from_skills(self):
        if not self.skills_manager:
            return
        
        self.nodes.clear()
        self.relations.clear()
        self.adjacency.clear()
        
        skills = self.skills_manager.list_skills()
        
        for skill in skills:
            node = SkillNode(
                skill_name=skill.metadata.name, category=skill.metadata.category,
                confidence=skill.metadata.confidence, usage_count=skill.metadata.usage_count,
                tags=skill.metadata.tags
            )
            self.add_node(node)
        
        # 基于依赖关系
        for skill in skills:
            for dep in skill.metadata.dependencies:
                if dep in self.nodes:
                    self.add_relation(skill.metadata.name, dep, 'depends_on', 0.8)
        
        # 基于类别
        categories = defaultdict(list)
        for skill in skills:
            categories[skill.metadata.category].append(skill.metadata.name)
        
        for category, names in categories.items():
            for i, n1 in enumerate(names):
                for n2 in names[i+1:]:
                    self.add_relation(n1, n2, 'similar_category', 0.5)
    
    def find_related_skills(self, skill_name: str, max_results: int = 5) -> List[Tuple[str, float]]:
        if skill_name not in self.nodes:
            return []
        
        related = [(t, w) for t, w in self.adjacency[skill_name].items()]
        related.sort(key=lambda x: x[1], reverse=True)
        return related[:max_results]
    
    def suggest_new_skills(self) -> List[Dict]:
        suggestions = []
        categories = defaultdict(list)
        for node in self.nodes.values():
            categories[node.category].append(node.skill_name)
        
        for cat, names in categories.items():
            low_conf = [n for n in names if self.nodes[n].confidence < 0.7]
            if len(low_conf) > 1:
                suggestions.append({
                    'suggested_name': f"{cat}-master",
                    'reason': f"类别 {cat} 需要一个高置信度的主技能",
                    'priority': 0.7
                })
        return suggestions
    
    def get_graph_stats(self) -> Dict:
        return {
            'total_nodes': len(self.nodes),
            'total_relations': len(self.relations),
            'categories': len(set(n.category for n in self.nodes.values())),
            'avg_connections': sum(len(v) for v in self.adjacency.values()) / max(len(self.nodes), 1)
        }
