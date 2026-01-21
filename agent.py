import random
import uuid
from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime

@dataclass
class AgentDNA:
    """Genetic representation of an agent"""
    analytical_strength: float = 0.5
    creative_strength: float = 0.5
    speed_preference: float = 0.5
    collaboration_score: float = 0.5
    tool_affinity: float = 0.5
    temperature: float = 0.7
    max_tokens: int = 500
    reasoning_depth: int = 2
    
    def mutate(self, mutation_rate: float = 0.15):
        """Randomly mutate genes"""
        mutations = []
        
        if random.random() < mutation_rate:
            old = self.analytical_strength
            self.analytical_strength = max(0, min(1, self.analytical_strength + random.gauss(0, 0.15)))
            if abs(self.analytical_strength - old) > 0.1:
                mutations.append(f"analytical {old:.2f}→{self.analytical_strength:.2f}")
        
        if random.random() < mutation_rate:
            old = self.creative_strength
            self.creative_strength = max(0, min(1, self.creative_strength + random.gauss(0, 0.15)))
            if abs(self.creative_strength - old) > 0.1:
                mutations.append(f"creative {old:.2f}→{self.creative_strength:.2f}")
        
        if random.random() < mutation_rate:
            old = self.speed_preference
            self.speed_preference = max(0, min(1, self.speed_preference + random.gauss(0, 0.15)))
            if abs(self.speed_preference - old) > 0.1:
                mutations.append(f"speed {old:.2f}→{self.speed_preference:.2f}")
        
        if random.random() < mutation_rate:
            old = self.collaboration_score
            self.collaboration_score = max(0, min(1, self.collaboration_score + random.gauss(0, 0.15)))
            if abs(self.collaboration_score - old) > 0.1:
                mutations.append(f"collaboration {old:.2f}→{self.collaboration_score:.2f}")
        
        if random.random() < mutation_rate:
            old = self.tool_affinity
            self.tool_affinity = max(0, min(1, self.tool_affinity + random.gauss(0, 0.15)))
            if abs(self.tool_affinity - old) > 0.1:
                mutations.append(f"tool_affinity {old:.2f}→{self.tool_affinity:.2f}")
        
        return mutations
    
    @staticmethod
    def crossover(parent1: 'AgentDNA', parent2: 'AgentDNA') -> 'AgentDNA':
        """Create child DNA from two parents"""
        return AgentDNA(
            analytical_strength=(parent1.analytical_strength + parent2.analytical_strength) / 2,
            creative_strength=(parent1.creative_strength + parent2.creative_strength) / 2,
            speed_preference=(parent1.speed_preference + parent2.speed_preference) / 2,
            collaboration_score=(parent1.collaboration_score + parent2.collaboration_score) / 2,
            tool_affinity=(parent1.tool_affinity + parent2.tool_affinity) / 2,
            temperature=(parent1.temperature + parent2.temperature) / 2,
            max_tokens=(parent1.max_tokens + parent2.max_tokens) // 2,
            reasoning_depth=(parent1.reasoning_depth + parent2.reasoning_depth) // 2
        )

@dataclass
class Milestone:
    """Represents a significant event in agent's life"""
    generation: int
    event_type: str  # 'birth', 'specialization', 'achievement', 'mutation', 'near_death'
    description: str
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class Agent:
    """Individual agent with biography tracking"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    dna: AgentDNA = field(default_factory=AgentDNA)
    generation: int = 0
    energy: float = 100.0
    parent_ids: List[str] = field(default_factory=list)
    birth_generation: int = 0
    
    # Performance tracking
    tasks_completed: int = 0
    tasks_failed: int = 0
    total_score: float = 0.0
    specialization: str = "generalist"
    previous_specialization: str = "generalist"
    
    # Biography
    milestones: List[Milestone] = field(default_factory=list)
    biography: List[str] = field(default_factory=list)
    survival_streak: int = 0  # Generations survived
    peak_fitness: float = 0.0
    
    def __post_init__(self):
        if not self.name:
            self.name = self._generate_name()
        self.birth_generation = self.generation
    
    def _generate_name(self) -> str:
        """Generate a unique agent name"""
        prefixes = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta", "Iota", "Kappa"]
        suffixes = ["Prime", "Nova", "Apex", "Core", "Sage", "Mind", "Proto", "Neo", "Flux", "Vector"]
        return f"{random.choice(prefixes)}-{random.choice(suffixes)}-{self.id[:4]}"
    
    @property
    def fitness(self) -> float:
        """Calculate overall fitness score"""
        if self.tasks_completed + self.tasks_failed == 0:
            return 0.0
        success_rate = self.tasks_completed / (self.tasks_completed + self.tasks_failed)
        avg_score = self.total_score / max(1, self.tasks_completed)
        return success_rate * avg_score * (self.energy / 100)
    
    @property
    def is_alive(self) -> bool:
        return self.energy > 0
    
    @property
    def age(self) -> int:
        """How many generations the agent has survived"""
        return self.survival_streak
    
    def consume_energy(self, amount: float = 5.0):
        self.energy = max(0, self.energy - amount)
        if self.energy < 20 and self.energy > 0:
            self.add_milestone('near_death', f"Survived with only {self.energy:.1f} energy!")
    
    def gain_energy(self, amount: float):
        self.energy = min(200, self.energy + amount)
    
    def record_task_result(self, success: bool, score: float, task_type: str = ""):
        """Record task completion"""
        if success:
            self.tasks_completed += 1
            self.total_score += score
            self.gain_energy(score * 10)
            
            # Record achievements
            if self.tasks_completed in [10, 25, 50, 100]:
                self.add_milestone('achievement', f"Completed {self.tasks_completed} tasks!")
            
            if score > 0.9:
                self.add_milestone('achievement', f"Perfect score (0.9+) on {task_type} task!")
        else:
            self.tasks_failed += 1
            self.consume_energy(10)
        
        # Track peak fitness
        if self.fitness > self.peak_fitness:
            old_peak = self.peak_fitness
            self.peak_fitness = self.fitness
            if self.peak_fitness - old_peak > 0.2:
                self.add_milestone('achievement', f"Major fitness improvement: {old_peak:.2f} → {self.peak_fitness:.2f}")
    
    def add_milestone(self, event_type: str, description: str):
        """Add a significant event to agent's history"""
        milestone = Milestone(
            generation=self.generation,
            event_type=event_type,
            description=description
        )
        self.milestones.append(milestone)
        self.biography.append(f"Gen {self.generation}: {description}")
    
    def determine_specialization(self):
        """Determine agent specialization and track changes"""
        old_spec = self.specialization
        
        if self.dna.analytical_strength > 0.7 and self.dna.creative_strength < 0.4:
            self.specialization = "analyst"
        elif self.dna.creative_strength > 0.7 and self.dna.analytical_strength < 0.4:
            self.specialization = "creator"
        elif self.dna.analytical_strength > 0.6 and self.dna.creative_strength > 0.6:
            self.specialization = "hybrid"
        elif self.dna.tool_affinity > 0.7:
            self.specialization = "tool_specialist"
        elif self.dna.collaboration_score > 0.7:
            self.specialization = "coordinator"
        else:
            self.specialization = "generalist"
        
        # Track specialization change
        if old_spec != self.specialization and old_spec != "generalist":
            self.add_milestone('specialization', f"Evolved from {old_spec} to {self.specialization}")
        elif self.specialization != "generalist" and old_spec == "generalist":
            self.add_milestone('specialization', f"Specialized as {self.specialization}")
    
    def clone(self) -> 'Agent':
        """Create a mutated copy"""
        new_dna = AgentDNA(
            analytical_strength=self.dna.analytical_strength,
            creative_strength=self.dna.creative_strength,
            speed_preference=self.dna.speed_preference,
            collaboration_score=self.dna.collaboration_score,
            tool_affinity=self.dna.tool_affinity,
            temperature=self.dna.temperature,
            max_tokens=self.dna.max_tokens,
            reasoning_depth=self.dna.reasoning_depth
        )
        mutations = new_dna.mutate(mutation_rate=0.2)
        
        child = Agent(
            dna=new_dna,
            generation=self.generation + 1,
            parent_ids=[self.id],
            energy=100.0
        )
        
        # Birth announcement
        mutation_desc = ", ".join(mutations) if mutations else "minor changes"
        child.add_milestone('birth', f"Born from {self.name} via cloning. Mutations: {mutation_desc}")
        
        return child
    
    @staticmethod
    def breed(parent1: 'Agent', parent2: 'Agent') -> 'Agent':
        """Create offspring from two parents"""
        child_dna = AgentDNA.crossover(parent1.dna, parent2.dna)
        mutations = child_dna.mutate(mutation_rate=0.15)
        
        child = Agent(
            dna=child_dna,
            generation=max(parent1.generation, parent2.generation) + 1,
            parent_ids=[parent1.id, parent2.id],
            energy=100.0
        )
        
        # Birth announcement
        mutation_desc = ", ".join(mutations) if mutations else "minor changes"
        child.add_milestone('birth', f"Born from {parent1.name} + {parent2.name}. Mutations: {mutation_desc}")
        
        return child
    
    def get_biography_summary(self) -> str:
        """Get a narrative summary of the agent's life"""
        lines = [
            f"🤖 **{self.name}**",
            f"📅 Born: Generation {self.birth_generation} | Age: {self.age} generations",
            f"🎯 Role: {self.specialization.title()}",
            f"⚡ Fitness: {self.fitness:.3f} (Peak: {self.peak_fitness:.3f})",
            f"✅ Tasks: {self.tasks_completed} completed, {self.tasks_failed} failed",
            f"🧬 DNA: Analytical={self.dna.analytical_strength:.2f}, Creative={self.dna.creative_strength:.2f}",
            "",
            "📜 **Life Story:**"
        ]
        
        # Add recent milestones
        recent_milestones = self.milestones[-5:] if len(self.milestones) > 5 else self.milestones
        for milestone in recent_milestones:
            icon = {"birth": "🐣", "specialization": "🎯", "achievement": "🏆", "mutation": "🧬", "near_death": "⚠️"}.get(milestone.event_type, "📌")
            lines.append(f"{icon} {milestone.description}")
        
        if not recent_milestones:
            lines.append("No significant events yet.")
        
        return "\n".join(lines)
    
    def __repr__(self):
        return f"{self.name} (Gen:{self.generation}, {self.specialization}, Fit:{self.fitness:.2f})"