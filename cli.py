#!/usr/bin/env python3
"""
CLI for Agent Learning System
"""

import sys
import argparse
from agent_learning_system import (
    create_learning_system, SkillManager, MemoryManager, TaskTracker
)
from agent_learning_system.evolution import (
    SelfDiagnosisEngine, GeneticSkillOptimizer, SkillGraph, ActiveLearningEngine
)


def main():
    parser = argparse.ArgumentParser(
        description='Agent Learning System CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show system status')
    
    # Diagnose command
    diag_parser = subparsers.add_parser('diagnose', help='Run system diagnosis')
    
    # Skills command
    skills_parser = subparsers.add_parser('skills', help='List all skills')
    skills_parser.add_argument('--category', '-c', help='Filter by category')
    
    # Create skill command
    create_parser = subparsers.add_parser('create-skill', help='Create a new skill')
    create_parser.add_argument('name', help='Skill name')
    create_parser.add_argument('category', help='Skill category')
    create_parser.add_argument('--desc', '-d', default='', help='Description')
    
    # Optimize command
    opt_parser = subparsers.add_parser('optimize', help='Optimize a skill')
    opt_parser.add_argument('skill_name', help='Skill name to optimize')
    opt_parser.add_argument('--generations', '-g', type=int, default=10, help='Number of generations')
    
    # Graph command
    graph_parser = subparsers.add_parser('graph', help='Show skill graph')
    
    # Active learning command
    learn_parser = subparsers.add_parser('learn', help='Get active learning plan')
    
    args = parser.parse_args()
    
    if args.command == 'status':
        system = create_learning_system()
        status = system.get_system_status()
        print(f"Agent Learning System v{status['version']}")
        print(f"Total skills: {status.get('skills', 0)}")
        
    elif args.command == 'diagnose':
        sm = SkillManager()
        diag = SelfDiagnosisEngine(sm)
        print(diag.get_diagnosis_report())
        
    elif args.command == 'skills':
        sm = SkillManager()
        skills = sm.list_skills(category=args.category)
        if not skills:
            print("No skills found")
        else:
            print(f"{'Name':<20} {'Category':<15} {'Confidence':<12} {'Usage'}")
            print("-" * 60)
            for s in skills:
                print(f"{s.metadata.name:<20} {s.metadata.category:<15} {s.metadata.confidence:<12.2f} {s.metadata.usage_count}")
                
    elif args.command == 'create-skill':
        sm = SkillManager()
        result = sm.create_skill(args.name, args.category, [
            {'action': 'default', 'tool': args.name, 'description': args.desc or f'{args.name} skill'}
        ], description=args.desc)
        print(f"Skill created: {result['success']}")
        
    elif args.command == 'optimize':
        sm = SkillManager()
        opt = GeneticSkillOptimizer(sm)
        result = opt.optimize(args.skill_name, generations=args.generations)
        if result['success']:
            best = result['best_chromosome']
            print(f"Optimization complete for {args.skill_name}")
            print(f"Best fitness: {best.get('fitness', 0):.3f}")
            print(f"Parameters: {best.get('parameters', {})}")
        else:
            print(f"Failed: {result.get('error', 'Unknown error')}")
            
    elif args.command == 'graph':
        sm = SkillManager()
        graph = SkillGraph(sm)
        stats = graph.get_graph_stats()
        print("Skill Graph Statistics:")
        for k, v in stats.items():
            print(f"  {k}: {v}")
            
    elif args.command == 'learn':
        sm = SkillManager()
        active = ActiveLearningEngine(sm)
        plan = active.get_curiosity_learning_plan()
        print("Active Learning Plan:")
        for task in plan['recommended_tasks']:
            print(f"  • {task['skill_name']}: {task['reason']}")
            
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
