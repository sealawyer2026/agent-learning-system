"""
Self Diagnosis Engine - 自我诊断引擎
"""

from datetime import datetime
from typing import Dict, List, Callable
from dataclasses import dataclass, field, asdict
from enum import Enum


class HealthStatus(Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class DiagnosticResult:
    component: str
    status: HealthStatus
    message: str
    metrics: Dict = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    timestamp: str = ""


@dataclass
class DiagnosisReport:
    overall_status: HealthStatus
    diagnostics: List[DiagnosticResult] = field(default_factory=list)
    summary: str = ""
    action_plan: List[str] = field(default_factory=list)
    
    def to_text(self) -> str:
        lines = ["=" * 50, "系统诊断报告", "=" * 50]
        lines.append(f"总体状态: {self.overall_status.value.upper()}")
        lines.append("")
        
        for diag in self.diagnostics:
            icon = {"healthy": "✓", "warning": "⚠", "critical": "✗", "unknown": "?"}.get(diag.status.value, "?")
            lines.append(f"{icon} {diag.component}: {diag.message}")
            if diag.recommendations:
                for rec in diag.recommendations:
                    lines.append(f"  → {rec}")
        
        if self.action_plan:
            lines.append("\n行动计划:")
            for i, action in enumerate(self.action_plan[:5], 1):
                lines.append(f"{i}. {action}")
        
        lines.append("=" * 50)
        return "\n".join(lines)


class SelfDiagnosisEngine:
    """自我诊断引擎"""
    
    def __init__(self, skills_manager=None, memory_manager=None, task_tracker=None):
        self.skills_manager = skills_manager
        self.memory_manager = memory_manager
        self.task_tracker = task_tracker
        self.diagnosis_history: List[DiagnosisReport] = []
    
    def run_full_diagnosis(self) -> DiagnosisReport:
        diagnostics = []
        
        # 技能管理器检查
        if self.skills_manager:
            skills = self.skills_manager.list_skills()
            if len(skills) == 0:
                diagnostics.append(DiagnosticResult(
                    "SkillManager", HealthStatus.WARNING,
                    "没有已注册的技能", recommendations=["创建新技能"]
                ))
            else:
                low_conf = [s.metadata.name for s in skills if s.metadata.confidence < 0.3]
                diagnostics.append(DiagnosticResult(
                    "SkillManager", HealthStatus.HEALTHY,
                    f"正常，共 {len(skills)} 个技能",
                    metrics={"total": len(skills), "low_confidence": len(low_conf)}
                ))
        else:
            diagnostics.append(DiagnosticResult(
                "SkillManager", HealthStatus.CRITICAL, "技能管理器不可用"
            ))
        
        # 记忆系统检查
        if self.memory_manager:
            stats = self.memory_manager.get_statistics() if hasattr(self.memory_manager, 'get_statistics') else {}
            diagnostics.append(DiagnosticResult(
                "MemorySystem", HealthStatus.HEALTHY,
                f"正常，共 {stats.get('total_memories', 0)} 条记忆",
                metrics=stats
            ))
        
        # 确定总体状态
        status_priority = {'critical': 3, 'warning': 2, 'unknown': 1, 'healthy': 0}
        max_diag = max(diagnostics, key=lambda x: status_priority.get(x.status.value, 0))
        overall = max_diag.status
        
        critical_count = sum(1 for d in diagnostics if d.status == HealthStatus.CRITICAL)
        warning_count = sum(1 for d in diagnostics if d.status == HealthStatus.WARNING)
        if critical_count > 0:
            overall = HealthStatus.CRITICAL
        elif warning_count > 1:
            overall = HealthStatus.WARNING
        
        action_plan = []
        for diag in diagnostics:
            if diag.status != HealthStatus.HEALTHY:
                action_plan.extend(diag.recommendations[:2])
        
        report = DiagnosisReport(
            overall_status=overall, diagnostics=diagnostics,
            summary=f"诊断了 {len(diagnostics)} 个组件",
            action_plan=action_plan[:5]
        )
        
        self.diagnosis_history.append(report)
        return report
    
    def get_diagnosis_report(self) -> str:
        return self.run_full_diagnosis().to_text()
