# Agent Learning System - 自进化AI Agent学习系统

## 概述

这是一个完整的**自主学习闭环框架**，让AI Agent能够像人类一样从经验中学习、进化和自我优化。

```
学习闭环流程:
任务接收 → 执行技能 → 反馈收集 → 优化技能
    ↑                                    ↓
    ←←←←←←← 知识固化 ←←←←←←←←←←←←←←←←←←←
```

## 核心特性

### 🎯 技能生命周期管理
- 技能的创建、更新、版本控制
- 自动置信度校准
- 使用统计和健康度评估

### 🧠 记忆系统
- 多层级记忆（工作记忆、情景记忆、语义记忆）
- 主动遗忘机制
- 基于重要性的记忆强化

### 📊 任务跟踪
- 全链路执行记录
- 步骤级回溯
- 性能指标分析

### 🔄 多维反馈闭环
- 显式反馈（用户直接评价）
- 隐式反馈（行为推断）
- 上下文反馈（后续行为分析）

### 🧬 进化引擎
- 技能自进化：基于反馈自动调整
- 遗传优化：用进化算法优化技能参数
- 主动学习：好奇心驱动的探索

### 🕸️ 技能图谱
- 技能关系建模
- 依赖发现与推荐
- 自动组合新技能

### 🤝 联邦学习
- 跨任务经验聚合
- 隐私保护的协作
- 多样化的聚合策略

### 🔧 自我诊断
- 组件健康检查
- 根因分析
- 自动修复

## 快速开始

```python
from agent_learning_system import create_learning_system

# 创建学习系统
system = create_learning_system()

# 创建技能
system.create_skill(
    name="web-search",
    category="information",
    steps=[
        {"action": "search", "tool": "web_search", "description": "执行搜索"}
    ]
)

# 查看系统状态
print(system.get_system_status())
```

## 许可证

MIT License
