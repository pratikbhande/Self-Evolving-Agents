import json
import os
from typing import List, Dict, Any
from datetime import datetime
from agent import Agent, Milestone

class EvolutionStorage:
    """Store and load evolution progress"""
    
    def __init__(self, save_dir: str = "evolution_data"):
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)
    
    def save_checkpoint(self, engine, checkpoint_name: str = None):
        """Save current state"""
        if checkpoint_name is None:
            checkpoint_name = f"gen_{engine.generation}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        filepath = os.path.join(self.save_dir, f"{checkpoint_name}.json")
        
        data = {
            "generation": engine.generation,
            "timestamp": datetime.now().isoformat(),
            "population": [self._agent_to_dict(a) for a in engine.population],
            "history": engine.history,
            "graveyard": [self._agent_to_dict(a) for a in engine.graveyard[-50:]],  # Last 50
            "hall_of_fame": [self._agent_to_dict(a) for a in engine.hall_of_fame]
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        return filepath
    
    def _agent_to_dict(self, agent: Agent) -> Dict[str, Any]:
        """Convert agent to dictionary"""
        return {
            "id": agent.id,
            "name": agent.name,
            "generation": agent.generation,
            "birth_generation": agent.birth_generation,
            "energy": agent.energy,
            "fitness": agent.fitness,
            "specialization": agent.specialization,
            "tasks_completed": agent.tasks_completed,
            "tasks_failed": agent.tasks_failed,
            "survival_streak": agent.survival_streak,
            "peak_fitness": agent.peak_fitness,
            "dna": {
                "analytical_strength": agent.dna.analytical_strength,
                "creative_strength": agent.dna.creative_strength,
                "speed_preference": agent.dna.speed_preference,
                "collaboration_score": agent.dna.collaboration_score,
                "tool_affinity": agent.dna.tool_affinity
            },
            "biography": agent.biography[-10:],  # Last 10 entries
            "milestones": [
                {
                    "generation": m.generation,
                    "event_type": m.event_type,
                    "description": m.description
                }
                for m in agent.milestones[-10:]  # Last 10
            ]
        }
    
    def list_checkpoints(self) -> List[str]:
        """List all saved checkpoints"""
        files = [f for f in os.listdir(self.save_dir) if f.endswith('.json')]
        return sorted(files, reverse=True)
    
    def export_report(self, engine, filename: str = None) -> str:
        """Export markdown report"""
        if filename is None:
            filename = f"evolution_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        filepath = os.path.join(self.save_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(f"# Evolution Report - Generation {engine.generation}\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Summary
            f.write("## Summary\n\n")
            f.write(engine.get_story_summary())
            f.write("\n\n")
            
            # Hall of Fame
            if engine.hall_of_fame:
                f.write("## 🏆 Hall of Fame\n\n")
                for agent in engine.hall_of_fame[:10]:
                    f.write(f"### {agent.name}\n")
                    f.write(agent.get_biography_summary())
                    f.write("\n\n")
            
            # Top Current Agents
            f.write("## 👑 Top Current Agents\n\n")
            for i, agent in enumerate(engine.population[:5], 1):
                f.write(f"### #{i} {agent.name}\n")
                f.write(agent.get_biography_summary())
                f.write("\n\n")
            
            # Evolution Timeline
            f.write("## 📈 Evolution Timeline\n\n")
            for stat in engine.history[-10:]:
                phase = stat["phase"]
                f.write(f"**Gen {stat['generation']}** - {phase['name']}\n")
                f.write(f"- Fitness: {stat['avg_fitness']:.3f} (max: {stat['max_fitness']:.3f})\n")
                f.write(f"- Population: {stat['population_size']}\n")
                if stat['events']:
                    f.write(f"- Events: {', '.join(stat['events'][:3])}\n")
                f.write("\n")
        
        return filepath