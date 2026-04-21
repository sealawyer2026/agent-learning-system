"""
Genetic Skill Optimizer - 遗传算法技能优化器
"""

import random
from datetime import datetime
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict
import copy


@dataclass
class Chromosome:
    skill_name: str
    parameters: Dict[str, float]
    fitness: float = 0.0
    generation: int = 0
    
    def to_dict(self) -> Dict:
        return {
            'skill_name': self.skill_name,
            'parameters': self.parameters,
            'fitness': self.fitness,
            'generation': self.generation
        }

class GeneticSkillOptimizer:
    """遗传算法技能优化器"""
    
    def __init__(self, skills_manager, task_tracker=None):
        self.skills_manager = skills_manager
        self.task_tracker = task_tracker
        self.ga_params = {
            'population_size': 20, 'generations': 50, 'mutation_rate': 0.1,
            'crossover_rate': 0.7, 'elitism': 2, 'tournament_size': 3
        }
        self.parameter_space = {
            'timeout': {'min': 10, 'max': 120, 'default': 60},
            'retry': {'min': 0, 'max': 3, 'default': 1},
            'batch_size': {'min': 1, 'max': 50, 'default': 10}
        }
        self.evolution_history: List[Dict] = []
    
    def optimize(self, skill_name: str, generations: int = None) -> Dict:
        skill = self.skills_manager.get_skill(skill_name)
        if not skill:
            return {'success': False, 'error': f'Skill {skill_name} not found'}
        
        if generations:
            self.ga_params['generations'] = generations
        
        start_time = datetime.now()
        
        # 初始化种群
        population = self._initialize_population(skill_name)
        
        # 评估
        for c in population:
            c.fitness = self._evaluate(c)
        
        evolution_curve = []
        best_ever = None
        
        for gen in range(self.ga_params['generations']):
            selected = self._selection(population)
            offspring = self._crossover(selected)
            offspring = self._mutation(offspring)
            
            for c in offspring:
                c.fitness = self._evaluate(c)
                c.generation = gen + 1
            
            population = self._elitism(population, offspring)
            
            best = max(population, key=lambda x: x.fitness)
            avg = sum(c.fitness for c in population) / len(population)
            
            if best_ever is None or best.fitness > best_ever.fitness:
                best_ever = copy.deepcopy(best)
            
            evolution_curve.append({
                'generation': gen + 1, 'best': best.fitness, 'avg': avg
            })
        
        elapsed = (datetime.now() - start_time).total_seconds()
        
        result = {
            'skill_name': skill_name,
            'best_chromosome': best_ever.to_dict() if best_ever else {},
            'evolution_curve': evolution_curve,
            'generations': self.ga_params['generations'],
            'elapsed_time': elapsed,
            'success': True
        }
        self.evolution_history.append(result)
        return result
    
    def _initialize_population(self, skill_name: str) -> List[Chromosome]:
        population = []
        for _ in range(self.ga_params['population_size']):
            params = {name: random.uniform(space['min'], space['max'])
                     for name, space in self.parameter_space.items()}
            population.append(Chromosome(skill_name=skill_name, parameters=params))
        return population
    
    def _evaluate(self, chromosome: Chromosome) -> float:
        skill = self.skills_manager.get_skill(chromosome.skill_name)
        if not skill:
            return 0.1
        
        fitness = 0.5
        if skill.metadata.usage_count > 0:
            success_rate = skill.metadata.success_count / skill.metadata.usage_count
            fitness += success_rate * 0.4
        fitness += skill.metadata.confidence * 0.3
        
        param_score = 1.0
        for name, value in chromosome.parameters.items():
            if name == 'timeout' and (value < 5 or value > 300):
                param_score -= 0.2
        fitness += param_score * 0.3
        
        return min(1.0, max(0.0, fitness))
    
    def _selection(self, population: List[Chromosome]) -> List[Chromosome]:
        selected = []
        for _ in range(len(population)):
            tournament = random.sample(population, self.ga_params['tournament_size'])
            winner = max(tournament, key=lambda x: x.fitness)
            selected.append(copy.deepcopy(winner))
        return selected
    
    def _crossover(self, population: List[Chromosome]) -> List[Chromosome]:
        offspring = []
        for i in range(0, len(population) - 1, 2):
            p1, p2 = population[i], population[i + 1]
            if random.random() < self.ga_params['crossover_rate']:
                keys = list(p1.parameters.keys())
                point = random.randint(1, len(keys) - 1)
                c1_params, c2_params = {}, {}
                for j, key in enumerate(keys):
                    if j < point:
                        c1_params[key], c2_params[key] = p1.parameters[key], p2.parameters[key]
                    else:
                        c1_params[key], c2_params[key] = p2.parameters[key], p1.parameters[key]
                offspring.extend([Chromosome(p1.skill_name, c1_params), Chromosome(p1.skill_name, c2_params)])
            else:
                offspring.extend([copy.deepcopy(p1), copy.deepcopy(p2)])
        return offspring
    
    def _mutation(self, population: List[Chromosome]) -> List[Chromosome]:
        for chromosome in population:
            for name, space in self.parameter_space.items():
                if random.random() < self.ga_params['mutation_rate']:
                    delta = random.gauss(0, (space['max'] - space['min']) * 0.1)
                    new_val = chromosome.parameters[name] + delta
                    chromosome.parameters[name] = max(space['min'], min(space['max'], new_val))
        return population
    
    def _elitism(self, old_pop: List[Chromosome], offspring: List[Chromosome]) -> List[Chromosome]:
        combined = old_pop + offspring
        combined.sort(key=lambda x: x.fitness, reverse=True)
        return combined[:self.ga_params['population_size']]
    
    def to_dict(self) -> Dict:
        return {'parameters': self.parameters, 'fitness': self.fitness}
