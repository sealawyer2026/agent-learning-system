"""
Multi-Dimensional Feedback System - 多维反馈系统
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum
from collections import defaultdict


class FeedbackType(Enum):
    EXPLICIT = "explicit"
    IMPLICIT = "implicit"
    CONTEXTUAL = "contextual"


class FeedbackSource(Enum):
    USER = "user"
    SYSTEM = "system"
    SELF = "self"


class Sentiment(Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


@dataclass
class Feedback:
    feedback_id: str
    skill_name: str
    feedback_type: FeedbackType
    source: FeedbackSource
    content: str
    sentiment: Sentiment = Sentiment.NEUTRAL
    created_at: str = ""
    metadata: Dict = field(default_factory=dict)
    processed: bool = False
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class MultiDimensionalFeedback:
    """多维反馈系统"""
    
    def __init__(self, skills_manager, memory_manager=None, task_tracker=None):
        self.skills_manager = skills_manager
        self.memory_manager = memory_manager
        self.task_tracker = task_tracker
        self.feedbacks: List[Feedback] = []
        self.feedback_history: Dict[str, List[Feedback]] = defaultdict(list)
        
        self.positive_keywords = ['好', '棒', '优秀', '完美', '赞', '不错', 'great', 'good', '成功', '满意']
        self.negative_keywords = ['差', '烂', '糟糕', '错误', '失败', '问题', 'bug', '慢', '失望']
    
    def _generate_id(self) -> str:
        import hashlib
        return hashlib.md5(datetime.now().isoformat().encode()).hexdigest()[:12]
    
    def _analyze_sentiment(self, content: str) -> Sentiment:
        content_lower = content.lower()
        pos = sum(1 for kw in self.positive_keywords if kw in content_lower)
        neg = sum(1 for kw in self.negative_keywords if kw in content_lower)
        if pos > neg:
            return Sentiment.POSITIVE
        elif neg > pos:
            return Sentiment.NEGATIVE
        return Sentiment.NEUTRAL
    
    def collect_explicit_feedback(self, skill_name: str, content: str,
                                  source: str = "user", metadata: Dict = None) -> Feedback:
        feedback = Feedback(
            feedback_id=self._generate_id(), skill_name=skill_name,
            feedback_type=FeedbackType.EXPLICIT, source=FeedbackSource(source),
            content=content, sentiment=self._analyze_sentiment(content),
            metadata=metadata or {}
        )
        self.feedbacks.append(feedback)
        self.feedback_history[skill_name].append(feedback)
        
        if self.memory_manager:
            self.memory_manager.remember(f"用户对 {skill_name} 的反馈：{content}",
                                         memory_type='episodic', importance=0.8)
        return feedback
    
    def collect_implicit_feedback(self, skill_name: str, task: Dict) -> Feedback:
        status = task.get('status', 'unknown')
        sentiment = Sentiment.POSITIVE if status == 'completed' else Sentiment.NEGATIVE
        
        feedback = Feedback(
            feedback_id=self._generate_id(), skill_name=skill_name,
            feedback_type=FeedbackType.IMPLICIT, source=FeedbackSource.SYSTEM,
            content=f"任务执行{'成功' if sentiment == Sentiment.POSITIVE else '失败'}",
            sentiment=sentiment, metadata={'task_id': task.get('task_id')}
        )
        self.feedbacks.append(feedback)
        self.feedback_history[skill_name].append(feedback)
        return feedback
    
    def get_feedback_for_skill(self, skill_name: str, days: int = 30) -> List[Feedback]:
        cutoff = datetime.now() - timedelta(days=days)
        return [f for f in self.feedback_history.get(skill_name, [])
                if datetime.fromisoformat(f.created_at) >= cutoff]
    
    def get_sentiment_trend(self, skill_name: str, days: int = 30) -> Dict:
        feedbacks = self.get_feedback_for_skill(skill_name, days)
        if not feedbacks:
            return {'trend': 'no_data', 'total': 0}
        
        pos = sum(1 for f in feedbacks if f.sentiment == Sentiment.POSITIVE)
        neg = sum(1 for f in feedbacks if f.sentiment == Sentiment.NEGATIVE)
        total = len(feedbacks)
        
        return {
            'trend': 'improving' if pos > neg else 'declining',
            'positive_ratio': pos / total,
            'negative_ratio': neg / total,
            'total': total
        }
