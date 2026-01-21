import random
from typing import List, Dict
from agent import Agent
from tasks import TaskEnvironment

class EvolutionPhase:
    """Define evolution phases"""
    PHASES = {
        "primordial": (0, 5, "🌊 Primordial Soup", "Random agents fighting for survival"),
        "emergence": (5, 15, "🌱 Emergence", "First specialists appearing"),
        "diversification": (15, 30, "🌳 Diversification", "Multiple niches forming"),
        "optimization": (30, 50, "⚡ Optimization", "Refining strategies"),
        "equilibrium": (50, 100, "⚖️ Equilibrium", "Stable ecosystem"),
        "transcendence": (100, float('inf'), "🌟 Transcendence", "Peak evolution")
    }
    
    @staticmethod
    def get_phase(generation: int) -> Dict[str, str]:
        """Get current evolution phase"""
        for phase_id, (min_gen, max_gen, name, desc) in EvolutionPhase.PHASES.items():
            if min_gen <= generation < max_gen:
                return {"id": phase_id, "name": name, "description": desc, "generation": generation}
        return {"id": "unknown", "name": "Unknown", "description": "", "generation": generation}

class EvolutionEngine:
    """Manages the evolutionary process"""
    
    def __init__(self, task_env: TaskEnvironment, population_size: int = 20):
        self.task_env = task_env
        self.population_size = population_size
        self.generation = 0
        self.population: List[Agent] = []
        self.history = []
        self.graveyard: List[Agent] = []  # Remember the fallen
        self.hall_of_fame: List[Agent] = []  # Best agents ever
        
        self.initialize_population()
    
    def initialize_population(self):
        """Create initial random population"""
        self.population = []
        for _ in range(self.population_size):
            agent = Agent(generation=0)
            agent.dna.analytical_strength = random.random()
            agent.dna.creative_strength = random.random()
            agent.dna.speed_preference = random.random()
            agent.dna.collaboration_score = random.random()
            agent.dna.tool_affinity = random.random()
            agent.add_milestone('birth', "Emerged from the primordial soup")
            self.population.append(agent)
    
    def run_generation(self, tasks_per_agent: int = 3, verbose: bool = False):
        """Run one generation"""
        events = []  # Track interesting events
        
        # Each agent performs tasks
        for agent in self.population:
            if not agent.is_alive:
                continue
            
            for _ in range(tasks_per_agent):
                task = self.task_env.generate_task()
                result = self.task_env.execute_task(agent, task)
                
                if result["success"]:
                    score = self.task_env.evaluate_response(agent, task, result["response"])
                    agent.record_task_result(True, score, task["type"])
                else:
                    agent.record_task_result(False, 0, task["type"])
            
            agent.consume_energy(5)
            agent.determine_specialization()
            agent.survival_streak += 1
            
            # Update hall of fame
            if agent.fitness > 0.8 and agent not in self.hall_of_fame:
                self.hall_of_fame.append(agent)
                events.append(f"🏆 {agent.name} entered the Hall of Fame!")
        
        # Remove dead agents
        dead = [a for a in self.population if not a.is_alive]
        for agent in dead:
            agent.add_milestone('death', f"Died at generation {self.generation}")
            self.graveyard.append(agent)
            events.append(f"💀 {agent.name} died (fitness: {agent.fitness:.2f})")
        
        self.population = [a for a in self.population if a.is_alive]
        
        # Sort by fitness
        self.population.sort(key=lambda a: a.fitness, reverse=True)
        
        # Record stats
        self.record_generation_stats(events)
        
        # Evolution
        self.evolve_population(events)
        
        self.generation += 1
        
        return events
    
    def evolve_population(self, events: List[str]):
        """Selection and reproduction"""
        if len(self.population) < 2:
            self.initialize_population()
            events.append("⚠️ Population crashed! Reseeding ecosystem...")
            return
        
        # Keep top 40%
        survivors_count = max(2, int(len(self.population) * 0.4))
        survivors = self.population[:survivors_count]
        
        # Announce survivors
        if survivors_count < len(self.population):
            eliminated = len(self.population) - survivors_count
            events.append(f"🔪 Natural selection eliminated {eliminated} weak agents")
        
        # Reproduction
        offspring = []
        births = 0
        
        while len(survivors) + len(offspring) < self.population_size:
            if random.random() < 0.7 and len(survivors) >= 2:
                parent1, parent2 = random.sample(survivors, 2)
                child = Agent.breed(parent1, parent2)
                births += 1
            else:
                parent = random.choice(survivors)
                child = parent.clone()
            
            child.generation = self.generation + 1
            offspring.append(child)
        
        if births > 0:
            events.append(f"🐣 {births} new agents born through reproduction")
        
        self.population = survivors + offspring
    
    def record_generation_stats(self, events: List[str]):
        """Record generation statistics"""
        if not self.population:
            return
        
        phase = EvolutionPhase.get_phase(self.generation)
        
        stats = {
            "generation": self.generation,
            "phase": phase,
            "population_size": len(self.population),
            "avg_fitness": sum(a.fitness for a in self.population) / len(self.population),
            "max_fitness": max(a.fitness for a in self.population),
            "avg_energy": sum(a.energy for a in self.population) / len(self.population),
            "specializations": {},
            "events": events,
            "top_agent": self.population[0] if self.population else None,
            "graveyard_size": len(self.graveyard),
            "hall_of_fame_size": len(self.hall_of_fame)
        }
        
        # Count specializations
        for agent in self.population:
            spec = agent.specialization
            stats["specializations"][spec] = stats["specializations"].get(spec, 0) + 1
        
        self.history.append(stats)
    
    def get_story_summary(self) -> str:
        """Get narrative summary of evolution"""
        if not self.history:
            return "Evolution has not begun yet."
        
        latest = self.history[-1]
        phase = latest["phase"]
        
        lines = [
            f"## {phase['name']} - Generation {self.generation}",
            f"*{phase['description']}*",
            "",
            f"📊 **Population:** {latest['population_size']} agents alive",
            f"⚡ **Avg Fitness:** {latest['avg_fitness']:.3f} | **Max:** {latest['max_fitness']:.3f}",
            f"💀 **Graveyard:** {latest['graveyard_size']} fallen agents",
            f"🏆 **Hall of Fame:** {latest['hall_of_fame_size']} legendary agents",
            "",
            "**Ecosystem Composition:**"
        ]
        
        for spec, count in sorted(latest['specializations'].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  - {spec.title()}: {count} agents")
        
        if latest['events']:
            lines.append("")
            lines.append("**Recent Events:**")
            for event in latest['events'][-5:]:
                lines.append(f"  {event}")
        
        return "\n".join(lines)