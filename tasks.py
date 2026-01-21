import random
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from agent import Agent

class TaskEnvironment:
    """Environment for agent tasks"""
    
    def __init__(self, openai_api_key: Optional[str] = None, simulation_mode: bool = True):
        self.simulation_mode = simulation_mode
        
        if not simulation_mode and openai_api_key:
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                openai_api_key=openai_api_key,
                temperature=0.3
            )
        
        self.task_types = ["analytical", "creative", "reasoning", "factual", "problem_solving"]
    
    def generate_task(self, task_type: str = None) -> Dict[str, Any]:
        """Generate a task"""
        if task_type is None:
            task_type = random.choice(self.task_types)
        
        tasks_pool = {
            "analytical": [
                "Analyze the pros and cons of remote work in 3 points.",
                "Compare renewable vs fossil fuel energy in 3 aspects.",
                "Evaluate the impact of AI on job markets briefly.",
            ],
            "creative": [
                "Write a creative 2-line tagline for an eco-friendly product.",
                "Invent a unique app idea for busy parents in 2 sentences.",
                "Create a short metaphor about learning.",
            ],
            "reasoning": [
                "If all roses are flowers and some flowers fade quickly, what can we conclude?",
                "A bat and ball cost $1.10 total. The bat costs $1 more than the ball. What does the ball cost?",
                "If 5 machines take 5 minutes to make 5 widgets, how long for 100 machines to make 100 widgets?",
            ],
            "factual": [
                "Name 3 countries in South America.",
                "What is the capital of Australia?",
                "In what year did World War II end?",
            ],
            "problem_solving": [
                "How would you organize a team of 10 people for a project?",
                "Suggest 3 ways to reduce plastic waste at home.",
                "How to prioritize when everything is urgent? Give 2 strategies.",
            ]
        }
        
        return {
            "type": task_type,
            "prompt": random.choice(tasks_pool[task_type]),
            "difficulty": random.uniform(0.5, 1.0)
        }
    
    def execute_task(self, agent: Agent, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task"""
        if self.simulation_mode:
            return self._simulate_task(agent, task)
        
        try:
            messages = [
                SystemMessage(content=self._get_system_prompt(agent)),
                HumanMessage(content=task["prompt"])
            ]
            
            response = self.llm.invoke(messages, temperature=agent.dna.temperature, max_tokens=agent.dna.max_tokens)
            
            return {
                "success": True,
                "response": response.content,
                "task": task
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "task": task
            }
    
    def _simulate_task(self, agent: Agent, task: Dict[str, Any]) -> Dict[str, Any]:
        """Fast simulation without API calls"""
        success_prob = self._calculate_match_score(agent, task)
        success = random.random() < success_prob
        
        return {
            "success": success,
            "response": f"[Simulated {task['type']} response]",
            "task": task
        }
    
    def _calculate_match_score(self, agent: Agent, task: Dict[str, Any]) -> float:
        """Calculate DNA-task match"""
        task_type = task["type"]
        
        if task_type == "analytical":
            return 0.3 + (agent.dna.analytical_strength * 0.6)
        elif task_type == "creative":
            return 0.3 + (agent.dna.creative_strength * 0.6)
        elif task_type == "reasoning":
            return 0.3 + (agent.dna.analytical_strength * 0.5)
        elif task_type == "factual":
            return 0.5 + (agent.dna.speed_preference * 0.4)
        elif task_type == "problem_solving":
            avg = (agent.dna.analytical_strength + agent.dna.creative_strength) / 2
            return 0.3 + (avg * 0.6)
        
        return 0.5
    
    def evaluate_response(self, agent: Agent, task: Dict[str, Any], response: str) -> float:
        """Evaluate response quality"""
        base_score = self._calculate_match_score(agent, task)
        noise = random.gauss(0, 0.1)
        return min(1.0, max(0.1, base_score + noise))
    
    def _get_system_prompt(self, agent: Agent) -> str:
        """Generate system prompt"""
        analytical_trait = "highly analytical" if agent.dna.analytical_strength > 0.7 else "moderately analytical"
        creative_trait = "highly creative" if agent.dna.creative_strength > 0.7 else "structured"
        
        return f"""You are {agent.name}, an AI agent with these traits:
- Analysis: {analytical_trait}
- Creativity: {creative_trait}
- Specialization: {agent.specialization}

Solve tasks using your strengths."""