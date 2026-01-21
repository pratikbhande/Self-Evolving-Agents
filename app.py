import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from dotenv import load_dotenv
import os
from evolution import EvolutionEngine, EvolutionPhase
from tasks import TaskEnvironment
from storage import EvolutionStorage

load_dotenv()

st.set_page_config(
    page_title="🧬 Self-Evolving Agents",
    page_icon="🧬",
    layout="wide"
)

# Initialize session state
if "engine" not in st.session_state:
    st.session_state.engine = None
    st.session_state.storage = EvolutionStorage()

# Title
st.title("🧬 Self-Evolving Agent Ecosystem")
st.markdown("**Watch AI agents evolve through natural selection**")

# Sidebar
st.sidebar.header("⚙️ Controls")

mode = st.sidebar.radio("Mode", ["🚀 Simulation (Free & Fast)", "💰 Real LLM"])
simulation_mode = (mode == "🚀 Simulation (Free & Fast)")

api_key = None
if not simulation_mode:
    api_key = st.sidebar.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))

population_size = st.sidebar.slider("Population Size", 10, 50, 20)
tasks_per_gen = st.sidebar.slider("Tasks per Generation", 1, 5, 3)

if st.sidebar.button("🚀 Initialize Ecosystem"):
    if not simulation_mode and not api_key:
        st.sidebar.error("Need API key for LLM mode")
    else:
        task_env = TaskEnvironment(api_key, simulation_mode=simulation_mode)
        st.session_state.engine = EvolutionEngine(task_env, population_size)
        st.sidebar.success("✅ Ecosystem initialized!")

if st.session_state.engine:
    st.sidebar.divider()
    
    col1, col2, col3 = st.sidebar.columns(3)
    
    if col1.button("▶️ +1"):
        events = st.session_state.engine.run_generation(tasks_per_gen)
        st.rerun()
    
    if col2.button("⏭️ +10"):
        progress = st.sidebar.progress(0)
        for i in range(10):
            st.session_state.engine.run_generation(tasks_per_gen)
            progress.progress((i + 1) / 10)
        progress.empty()
        st.rerun()
    
    if col3.button("🔄 Reset"):
        st.session_state.engine = None
        st.rerun()
    
    st.sidebar.divider()
    st.sidebar.subheader("💾 Save Progress")
    
    if st.sidebar.button("💾 Save Checkpoint"):
        filepath = st.session_state.storage.save_checkpoint(st.session_state.engine)
        st.sidebar.success(f"Saved: {os.path.basename(filepath)}")
    
    if st.sidebar.button("📄 Export Report"):
        filepath = st.session_state.storage.export_report(st.session_state.engine)
        with open(filepath, 'r') as f:
            st.sidebar.download_button(
                "📥 Download Report",
                f.read(),
                file_name=os.path.basename(filepath),
                mime="text/markdown"
            )

# Main content
if st.session_state.engine:
    engine = st.session_state.engine
    
    # Phase badge
    phase = EvolutionPhase.get_phase(engine.generation)
    st.markdown(f"### {phase['name']} | Generation {engine.generation}")
    st.markdown(f"*{phase['description']}*")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Population", len(engine.population))
    with col2:
        if engine.history:
            st.metric("Avg Fitness", f"{engine.history[-1]['avg_fitness']:.3f}")
    with col3:
        st.metric("Graveyard", len(engine.graveyard))
    with col4:
        st.metric("Hall of Fame", len(engine.hall_of_fame))
    
    st.divider()
    
    # Two tabs
    tab1, tab2, tab3 = st.tabs(["📊 Evolution Overview", "👑 Top Agents", "📖 Stories & Events"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Fitness Over Time")
            if len(engine.history) > 1:
                df = pd.DataFrame(engine.history)
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=df['generation'], y=df['avg_fitness'], name='Avg', line=dict(color='blue', width=3)))
                fig.add_trace(go.Scatter(x=df['generation'], y=df['max_fitness'], name='Max', line=dict(color='green', width=3, dash='dash')))
                fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0))
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("🎯 Specializations")
            if engine.history and engine.history[-1]['specializations']:
                specs = engine.history[-1]['specializations']
                fig = go.Figure(data=[go.Pie(labels=list(specs.keys()), values=list(specs.values()), hole=0.4)])
                fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0))
                st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        
        # Recent events
        st.subheader("📰 Recent Events")
        if engine.history and engine.history[-1]['events']:
            for event in engine.history[-1]['events']:
                st.markdown(f"- {event}")
        else:
            st.info("No events this generation")
    
    with tab2:
        st.subheader("👑 Top 10 Agents")
        
        for i, agent in enumerate(engine.population[:10], 1):
            with st.expander(f"#{i} {agent.name} - {agent.specialization.title()} (Fitness: {agent.fitness:.3f})"):
                st.markdown(agent.get_biography_summary())
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Hall of Fame")
            if engine.hall_of_fame:
                for agent in engine.hall_of_fame[:5]:
                    with st.expander(f"{agent.name} (Fitness: {agent.peak_fitness:.3f})"):
                        st.markdown(agent.get_biography_summary())
            else:
                st.info("No legendary agents yet. Keep evolving!")
        
        with col2:
            st.subheader("💀 Recent Deaths")
            if engine.graveyard:
                for agent in engine.graveyard[-5:]:
                    with st.expander(f"{agent.name} (Lived {agent.age} gens)"):
                        st.markdown(agent.get_biography_summary())
            else:
                st.info("No casualties yet")
        
        st.divider()
        
        # Evolution story
        st.subheader("📜 Evolution Story")
        st.markdown(engine.get_story_summary())

else:
    # Welcome screen
    st.info("👈 Initialize the ecosystem to begin!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🚀 Simulation Mode
        - ✅ **FREE** - No API costs
        - ⚡ **FAST** - Instant generations
        - 🧬 **Full evolution** - DNA-based matching
        
        Perfect for watching evolution happen!
        """)
    
    with col2:
        st.markdown("""
        ### 💰 LLM Mode
        - 🤖 Real AI responses
        - 🎯 Actual task quality
        - 💵 ~$0.001 per agent-task
        
        For production evaluation.
        """)
    
    st.divider()
    
    st.markdown("""
    ## What You'll See:
    
    1. **Evolution Phases**: Watch agents progress through phases from "Primordial Soup" to "Transcendence"
    2. **Agent Biographies**: Each agent has a unique name and life story with milestones
    3. **Specialization**: Agents naturally evolve into analysts, creators, hybrids, etc.
    4. **Hall of Fame**: Best agents are remembered forever
    5. **Events**: Birth announcements, achievements, near-death experiences, extinctions
    6. **Progress Tracking**: Save checkpoints and export detailed reports
    
    ## Evolution Phases:
    - 🌊 **Primordial Soup** (Gen 0-5): Chaos and random survival
    - 🌱 **Emergence** (Gen 5-15): First specialists appear
    - 🌳 **Diversification** (Gen 15-30): Multiple niches form
    - ⚡ **Optimization** (Gen 30-50): Strategies refine
    - ⚖️ **Equilibrium** (Gen 50-100): Stable ecosystem
    - 🌟 **Transcendence** (Gen 100+): Peak evolution
    """)

st.divider()
st.markdown("**🧬 Self-Evolving Agent Ecosystem** | Track every agent's journey through evolution")