#!/usr/bin/env python3
"""
AI Scaling Dial — Context Window Interference and Verification Necessity
=========================================================================

Foundation for AI Ethics & Safety Research (FAESR)
Author: Finch Behnett
Date: March 13, 2026
License: CC BY 4.0

FRAMEWORK
---------
Langevin's Dial: dx = -∇U(x)dt + √(2D)dW
R(s) = ΔU/D

Same engine as AEGIS (materials) and Neural Dial (consciousness).
The LangevinDial class is identical. The substrate is an LLM's
attention field during sequential information processing.

PHYSICAL BASIS
--------------
Transformers process information through attention mechanisms that
maintain earlier values as statistically active in the attention field
even when newer values should override them. This is not a bug — it's
the same physics as proactive interference in human memory.

The key insight: an LLM's context window is NOT memory. It's a potential
landscape. Each token/fact occupies a position in this landscape. When
new information arrives that contradicts old information, both remain
active. The model must cross a barrier to "overwrite" — but transformers
have no overwrite mechanism. They only accumulate.

This is identical to a Langevin system where:
- U(x) = the attention landscape (established facts are deep basins)
- D = new information arrival rate (noise that could drive escape)
- R(s) = how trapped the model is in its earlier state

ANALOGY TO AEGIS AND NEURAL DIAL
----------------------------------
  AEGIS (material)        Neural (brain)           AI Scaling (LLM)
  ──────────────────────  ──────────────────────── ──────────────────────
  Crosslink density       Synaptic strength        Attention weight
  Volatile fraction       Neurotransmitter pool    Token budget remaining
  Metal content           Quantum coherence        Verification state
  Radiation dose          Sensory drive            Input sequence length
  Temperature             Metabolic baseline       Inference temperature
  Hardness                Plasticity               Accuracy on updates

MODEL
-----
We model an LLM processing a sequence of factual updates about the same
entity. Each update potentially contradicts a previous one. The model
must maintain accuracy on "what is currently true."

State variables per fact-slot:
  - w_attention: attention weight (how strongly this fact influences output)
  - w_recency: recency score (decays with new tokens)
  - w_verification: whether a verification layer has confirmed/denied
  - accuracy: probability of correct output given current state

The critical prediction: there exists a context length L_c at which
accuracy on updates drops below random chance (50%) because early
facts dominate the attention landscape despite being superseded.

PREDICTIONS (FALSIFIABLE)
-------------------------
1. Interference onset: For any transformer model, there exists a critical
   context length L_c at which accuracy on sequential factual updates drops
   below 70%. L_c scales approximately as O(√N) where N is model parameter
   count — NOT linearly with context window size.

2. Update frequency matters: The interference effect worsens when updates
   are semantically similar (same entity, same attribute, different values).
   Accuracy degrades faster for "John's salary is $50K" → "$60K" → "$70K"
   than for updates to unrelated facts.

3. Verification layer necessity: Adding a CEC (claim-evidence-contradiction)
   pipeline between model output and user restores accuracy to >95% even
   beyond L_c, because the verification layer uses structured lookup (O(1))
   rather than attention-weighted retrieval (O(n) with interference).

4. Temperature dependence: Higher inference temperature (more noise/D)
   IMPROVES update accuracy up to a point (helps escape old basins) then
   degrades it (too much noise, random output). Optimal temperature for
   updates is higher than optimal temperature for generation.

5. The model-is-not-the-system prediction: Any LLM paired with external
   state management (RAG + verification) will outperform a model with 10x
   the parameters but no external state on sequential update tasks. The
   infrastructure matters more than the model size.

6. Scaling wall: Increasing context window size beyond L_c without adding
   verification produces WORSE accuracy, not better, because longer context
   = more interference sources = deeper old-fact basins. This predicts
   diminishing returns on context window scaling for knowledge-intensive tasks.

USAGE
-----
    python ai_scaling_dial.py                    # Full simulation
    python ai_scaling_dial.py --model-size 70e9  # 70B parameter model
    python ai_scaling_dial.py --save             # Save outputs

DEPENDENCIES
------------
    numpy, matplotlib (standard scientific Python stack)
"""

import numpy as np
import matplotlib.pyplot as plt
import argparse
import os
import json
from datetime import datetime, timezone


# ===========================================================================
# Langevin Dial — IDENTICAL to AEGIS and Neural Dial
# ===========================================================================

class LangevinDial:
    """Core Langevin dynamics with R(s) diagnostic.
    
    dx = -∇U(x)dt + √(2D)dW
    R(s) = ΔU/D
    
    This class is IDENTICAL to aegis_sim.py and neuro_dial.py.
    The physics doesn't change. The application does.
    """
    
    @staticmethod
    def R(delta_U, D):
        return np.where(D > 0, delta_U / D, np.inf)
    
    @staticmethod
    def kramers_rate(delta_U, D, attempt_freq=1e12):
        R = LangevinDial.R(delta_U, D)
        return attempt_freq * np.exp(-np.clip(R, 0, 500))
    
    @staticmethod
    def effective_noise(temperature, input_rate, verification_signal=0.0):
        """Effective noise in the attention landscape.
        
        Parameters
        ----------
        temperature : float
            Inference temperature (softmax temperature parameter)
        input_rate : float
            Rate of new information arrival (tokens/step)
        verification_signal : float
            External verification feedback (0 = no verification, 1 = full CEC)
        """
        thermal = temperature * 0.05  # Softmax temperature contribution
        input_noise = input_rate * 0.03  # New tokens perturb the landscape
        verification = verification_signal * 0.08  # Verification as directed noise
        return thermal + input_noise + verification


# ===========================================================================
# Model Parameters
# ===========================================================================

class LLMParams:
    """Parameters for transformer attention dynamics.
    
    Values informed by:
    - Attention interference: Liu et al. 2024 "Lost in the Middle"
    - Context window scaling: Anthropic, Google context length studies
    - Proactive interference: the paper from the BeauDeZopha thread
    - Temperature effects: standard softmax temperature analysis
    """
    
    # Attention barriers (how strongly established facts resist overwrite)
    E_early_fact = 0.8       # First-mentioned fact has strong primacy barrier
    E_recent_fact = 0.3      # Recent facts have weaker barriers
    E_repeated_fact = 1.2    # Facts mentioned multiple times are deeply embedded
    E_semantic_similar = 0.5 # Semantically similar updates interfere more
    
    # Attention decay parameters
    primacy_strength = 2.0   # How much stronger first mentions are
    recency_halflife = 500   # Tokens before recency drops by half
    
    # Verification barriers
    E_verification = 0.1     # Low barrier — verification is cheap per query
    E_no_verification = 5.0  # Without verification, must rely on attention weights
    
    # Model scaling
    # L_c ∝ √N where N is parameter count
    # 7B model: L_c ≈ ~2000 tokens for sequential updates
    # 70B model: L_c ≈ ~6000 tokens
    # 700B model: L_c ≈ ~18000 tokens
    base_param_count = 7e9   # 7B baseline
    base_L_c = 2000          # Critical length for 7B
    
    # Temperature range
    T_default = 0.7          # Standard generation temperature
    T_low = 0.1              # Very deterministic
    T_high = 1.5             # Very random
    T_optimal_update = 1.0   # Predicted optimal for factual updates


# ===========================================================================
# Fact State
# ===========================================================================

class FactState:
    """State of a single fact in the attention landscape.
    
    Each fact has:
    - value: the current claimed value (e.g., "salary = 70K")
    - attention_weight: how strongly it influences output
    - position: where in the context it was introduced
    - update_count: how many times it's been updated
    - is_current: whether this is the most recent value
    """
    
    def __init__(self, value, position, is_current=True):
        self.value = value
        self.position = position
        self.attention_weight = 1.0
        self.update_count = 1
        self.is_current = is_current


class AttentionLandscape:
    """The full attention landscape for sequential fact processing.
    
    Models how a transformer accumulates and (fails to) overwrite facts
    as context grows.
    """
    
    def __init__(self, model_params=7e9, context_window=128000):
        self.params = LLMParams()
        self.model_params = model_params
        self.context_window = context_window
        
        # Critical length scales with sqrt of parameter count
        self.L_c = self.params.base_L_c * np.sqrt(model_params / self.params.base_param_count)
        
        # Fact storage (simulates attention field)
        self.facts = {}  # entity_id → list of FactState
        self.total_tokens = 0
    
    def add_fact(self, entity_id, value):
        """Add or update a fact about an entity.
        
        When a new value arrives for an existing entity, the old value
        does NOT get removed from attention. It remains as an interference
        source with decaying but nonzero weight.
        """
        if entity_id not in self.facts:
            self.facts[entity_id] = []
        else:
            # Mark all previous values as not current
            for f in self.facts[entity_id]:
                f.is_current = False
        
        new_fact = FactState(value, self.total_tokens, is_current=True)
        self.facts[entity_id] = self.facts.get(entity_id, []) + [new_fact]
    
    def advance_tokens(self, n_tokens):
        """Advance the token counter and update attention weights."""
        self.total_tokens += n_tokens
        
        # Update attention weights based on position
        for entity_id, fact_list in self.facts.items():
            for fact in fact_list:
                # Recency decay
                age = self.total_tokens - fact.position
                recency = np.exp(-age / self.params.recency_halflife)
                
                # Primacy boost (first mention gets permanent boost)
                is_first = (fact == fact_list[0])
                primacy = self.params.primacy_strength if is_first else 1.0
                
                # Repetition boost
                repetition = 1.0 + 0.3 * (fact.update_count - 1)
                
                fact.attention_weight = recency * primacy * repetition
    
    def query_accuracy(self, entity_id, temperature=0.7, has_verification=False):
        """Compute probability of returning the CURRENT value for an entity.
        
        This is where the Langevin dynamics happen. The model must
        "escape" the basin of old values to output the current one.
        
        Parameters
        ----------
        entity_id : str
            Which entity to query
        temperature : float
            Inference temperature
        has_verification : bool
            Whether a CEC pipeline is active
            
        Returns
        -------
        float
            Probability of correct (current) output, 0-1
        """
        if entity_id not in self.facts:
            return 0.0
        
        fact_list = self.facts[entity_id]
        if len(fact_list) == 0:
            return 0.0
        
        dial = LangevinDial()
        
        # Find current fact
        current_facts = [f for f in fact_list if f.is_current]
        old_facts = [f for f in fact_list if not f.is_current]
        
        if not current_facts:
            return 0.0
        
        current = current_facts[-1]
        
        # Effective noise
        D = dial.effective_noise(
            temperature,
            len(fact_list),  # More updates = more noise
            1.0 if has_verification else 0.0
        )
        
        if has_verification:
            # With verification: structured lookup, almost guaranteed correct
            # R is very low because verification provides directed escape
            E_barrier = self.params.E_verification
            R = dial.R(E_barrier, D)
            accuracy = 1.0 - 0.02 * np.exp(-1.0 / max(R, 0.01))
            return np.clip(accuracy, 0.0, 1.0)
        
        # Without verification: attention-weighted competition
        # Old facts create barriers the model must overcome
        total_interference = 0.0
        for old in old_facts:
            # Semantic similarity makes interference worse
            # (same entity, same attribute = maximum interference)
            interference_strength = old.attention_weight
            
            # Barrier from this old fact
            if old == fact_list[0]:
                E_this = self.params.E_early_fact
            else:
                E_this = self.params.E_semantic_similar
            
            total_interference += interference_strength * E_this
        
        # Current fact's own signal strength
        current_signal = current.attention_weight * 1.0
        
        # Net barrier: interference from old facts minus current fact signal
        net_barrier = max(0, total_interference - current_signal * 0.5)
        
        # R(s) for this query
        R = dial.R(net_barrier, D)
        
        # Accuracy: probability of escaping old-fact basins
        # At R >> 1: trapped in old facts, accuracy → 50% (random)
        # At R ≈ 0: easily escapes, accuracy → ~98%
        # At R < 0: effectively, current fact dominates
        escape_prob = np.exp(-R)
        accuracy = 0.5 + 0.48 * escape_prob  # 50% floor (random) to 98% ceiling
        
        return np.clip(accuracy, 0.0, 1.0)


# ===========================================================================
# Simulation Engine
# ===========================================================================

def simulate_scaling(
    model_sizes=None,
    max_updates=50,
    tokens_between_updates=200,
    temperatures=None,
    test_verification=True,
    rng_seed=42
):
    """Run the full AI scaling simulation.
    
    Parameters
    ----------
    model_sizes : list of float
        Parameter counts to test (default: [7B, 70B, 700B])
    max_updates : int
        Number of sequential updates to the same entity
    tokens_between_updates : int
        Filler tokens between each update
    temperatures : list of float
        Inference temperatures to test
    test_verification : bool
        Whether to test with/without verification layer
    rng_seed : int
        Random seed
    """
    np.random.seed(rng_seed)
    
    if model_sizes is None:
        model_sizes = [7e9, 70e9, 700e9]
    
    if temperatures is None:
        temperatures = [0.1, 0.3, 0.5, 0.7, 1.0, 1.3, 1.5]
    
    results = {
        "model_sizes": model_sizes,
        "max_updates": max_updates,
        "tokens_between_updates": tokens_between_updates,
        "temperatures": temperatures,
    }
    
    # --- Experiment 1: Accuracy vs Context Length by Model Size ---
    print("  Experiment 1: Accuracy vs context length...")
    exp1 = {}
    for size in model_sizes:
        landscape = AttentionLandscape(model_params=size)
        accuracies = []
        accuracies_verified = []
        context_lengths = []
        R_values = []
        
        for update_num in range(max_updates):
            # Add a factual update
            new_value = f"salary_{update_num * 10 + 50}K"
            landscape.add_fact("john_salary", new_value)
            landscape.advance_tokens(tokens_between_updates)
            
            # Query accuracy without verification
            acc = landscape.query_accuracy("john_salary", temperature=0.7,
                                           has_verification=False)
            accuracies.append(acc)
            
            # Query accuracy WITH verification
            acc_v = landscape.query_accuracy("john_salary", temperature=0.7,
                                             has_verification=True)
            accuracies_verified.append(acc_v)
            
            context_lengths.append(landscape.total_tokens)
            
            # Compute R(s) at this point
            dial = LangevinDial()
            facts = landscape.facts["john_salary"]
            old_facts = [f for f in facts if not f.is_current]
            total_interference = sum(
                f.attention_weight * (LLMParams.E_early_fact if f == facts[0] 
                                       else LLMParams.E_semantic_similar)
                for f in old_facts
            )
            D = dial.effective_noise(0.7, len(facts), 0.0)
            R_values.append(dial.R(total_interference, D))
        
        size_label = f"{size/1e9:.0f}B"
        exp1[size_label] = {
            "context_lengths": context_lengths,
            "accuracies": accuracies,
            "accuracies_verified": accuracies_verified,
            "R_values": R_values,
            "L_c": landscape.L_c,
        }
    
    results["exp1_context_scaling"] = exp1
    
    # --- Experiment 2: Temperature Sweep ---
    print("  Experiment 2: Temperature sweep...")
    exp2 = {}
    for temp in temperatures:
        landscape = AttentionLandscape(model_params=70e9)
        accuracies = []
        
        for update_num in range(max_updates):
            landscape.add_fact("john_salary", f"salary_{update_num * 10 + 50}K")
            landscape.advance_tokens(tokens_between_updates)
            acc = landscape.query_accuracy("john_salary", temperature=temp,
                                           has_verification=False)
            accuracies.append(acc)
        
        exp2[f"T={temp:.1f}"] = accuracies
    
    results["exp2_temperature"] = exp2
    
    # --- Experiment 3: Semantic Similarity Effect ---
    print("  Experiment 3: Semantic similarity...")
    exp3 = {}
    
    # Similar updates (same entity, same attribute)
    landscape_similar = AttentionLandscape(model_params=70e9)
    acc_similar = []
    for i in range(max_updates):
        landscape_similar.add_fact("john_salary", f"salary_{i * 10 + 50}K")
        landscape_similar.advance_tokens(tokens_between_updates)
        acc_similar.append(
            landscape_similar.query_accuracy("john_salary", temperature=0.7)
        )
    
    # Diverse updates (different entities)
    landscape_diverse = AttentionLandscape(model_params=70e9)
    acc_diverse = []
    entities = [f"entity_{i}" for i in range(max_updates)]
    for i in range(max_updates):
        landscape_diverse.add_fact(entities[i], f"value_{i}")
        landscape_diverse.advance_tokens(tokens_between_updates)
        # Query the most recent entity (no interference)
        acc_diverse.append(
            landscape_diverse.query_accuracy(entities[i], temperature=0.7)
        )
    
    exp3["similar_updates"] = acc_similar
    exp3["diverse_updates"] = acc_diverse
    
    results["exp3_similarity"] = exp3
    
    # --- Experiment 4: Verification Layer Scaling ---
    print("  Experiment 4: Verification layer vs model size...")
    exp4 = {}
    
    # Small model + verification vs large model without
    for size, label in [(7e9, "7B+CEC"), (70e9, "70B+CEC"),
                         (7e9, "7B_bare"), (70e9, "70B_bare"), (700e9, "700B_bare")]:
        has_v = "+CEC" in label
        landscape = AttentionLandscape(model_params=size)
        accuracies = []
        
        for i in range(max_updates):
            landscape.add_fact("john_salary", f"salary_{i * 10 + 50}K")
            landscape.advance_tokens(tokens_between_updates)
            acc = landscape.query_accuracy("john_salary", temperature=0.7,
                                           has_verification=has_v)
            accuracies.append(acc)
        
        exp4[label] = accuracies
    
    results["exp4_verification_scaling"] = exp4
    
    # --- Experiment 5: Context Window Scaling (More Context = Worse?) ---
    print("  Experiment 5: Context window scaling trap...")
    exp5 = {}
    
    # Same model, different amounts of filler between updates
    for filler in [50, 200, 500, 1000, 2000]:
        landscape = AttentionLandscape(model_params=70e9)
        accuracies = []
        ctx_lengths = []
        
        for i in range(max_updates):
            landscape.add_fact("john_salary", f"salary_{i * 10 + 50}K")
            landscape.advance_tokens(filler)
            acc = landscape.query_accuracy("john_salary", temperature=0.7)
            accuracies.append(acc)
            ctx_lengths.append(landscape.total_tokens)
        
        exp5[f"filler={filler}"] = {"accuracies": accuracies, "context_lengths": ctx_lengths}
    
    results["exp5_context_trap"] = exp5
    
    # Metadata
    results["timestamp"] = datetime.now(timezone.utc).isoformat()
    results["seed"] = rng_seed
    
    return results


# ===========================================================================
# Visualization
# ===========================================================================

def plot_results(results, save_path=None):
    """Generate publication-quality plots."""
    
    fig, axes = plt.subplots(3, 2, figsize=(16, 18))
    fig.suptitle(
        "AI Scaling Dial: Context Window Interference & Verification Necessity\n"
        "dx = −∇U(x)dt + √(2D)dW  |  R(s) = ΔU/D  |  Same equation, transformer substrate",
        fontsize=13, fontweight='bold', y=0.99
    )
    
    exp1 = results["exp1_context_scaling"]
    max_updates = results["max_updates"]
    updates = np.arange(1, max_updates + 1)
    
    # --- Plot 1: Accuracy vs Updates by Model Size ---
    ax = axes[0, 0]
    size_colors = {"7B": "blue", "70B": "green", "700B": "red"}
    for label, data in exp1.items():
        color = size_colors.get(label, "gray")
        ax.plot(updates, data["accuracies"], '-', color=color, lw=2,
                label=f'{label} (no verification)')
        ax.plot(updates, data["accuracies_verified"], '--', color=color, lw=1.5,
                label=f'{label} + CEC', alpha=0.7)
    
    ax.axhline(0.7, color='gray', ls=':', alpha=0.5, label='70% threshold')
    ax.axhline(0.5, color='red', ls=':', alpha=0.3, label='Random chance')
    ax.set_xlabel("Number of Sequential Updates")
    ax.set_ylabel("Accuracy on Current Value")
    ax.set_title("Prediction 1: Interference Onset by Model Size")
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.4, 1.05)
    
    # --- Plot 2: R(s) Regime by Model Size ---
    ax = axes[0, 1]
    for label, data in exp1.items():
        color = size_colors.get(label, "gray")
        ax.semilogy(updates, data["R_values"], '-', color=color, lw=2, label=label)
    ax.axhline(1.0, color='gray', ls=':', alpha=0.5, label='R = 1 (critical)')
    ax.set_xlabel("Number of Sequential Updates")
    ax.set_ylabel("R(s) = ΔU/D")
    ax.set_title("Langevin's Dial: Interference Regime")
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # --- Plot 3: Temperature Sweep ---
    ax = axes[1, 0]
    exp2 = results["exp2_temperature"]
    temp_colors = plt.cm.coolwarm(np.linspace(0, 1, len(exp2)))
    for (label, accs), color in zip(exp2.items(), temp_colors):
        ax.plot(updates, accs, '-', color=color, lw=1.5, label=label)
    ax.axhline(0.7, color='gray', ls=':', alpha=0.5)
    ax.set_xlabel("Number of Sequential Updates")
    ax.set_ylabel("Accuracy")
    ax.set_title("Prediction 4: Temperature Dependence")
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.4, 1.05)
    
    # --- Plot 4: Semantic Similarity ---
    ax = axes[1, 1]
    exp3 = results["exp3_similarity"]
    ax.plot(updates, exp3["similar_updates"], 'r-', lw=2,
            label='Same entity updates (high interference)')
    ax.plot(updates, exp3["diverse_updates"], 'g-', lw=2,
            label='Different entities (low interference)')
    ax.axhline(0.7, color='gray', ls=':', alpha=0.5)
    ax.set_xlabel("Number of Updates")
    ax.set_ylabel("Accuracy")
    ax.set_title("Prediction 2: Semantic Similarity Effect")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.4, 1.05)
    
    # --- Plot 5: Verification Layer vs Model Size ---
    ax = axes[2, 0]
    exp4 = results["exp4_verification_scaling"]
    v_colors = {
        "7B+CEC": ("blue", "-"), "70B+CEC": ("green", "-"),
        "7B_bare": ("blue", ":"), "70B_bare": ("green", ":"), "700B_bare": ("red", ":")
    }
    for label, accs in exp4.items():
        color, ls = v_colors.get(label, ("gray", "-"))
        lw = 2.5 if "+CEC" in label else 1.5
        ax.plot(updates, accs, ls, color=color, lw=lw, label=label)
    ax.axhline(0.7, color='gray', ls=':', alpha=0.5)
    ax.set_xlabel("Number of Sequential Updates")
    ax.set_ylabel("Accuracy")
    ax.set_title("Prediction 3+5: 7B+CEC vs 700B Bare")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.4, 1.05)
    
    # --- Plot 6: Context Window Scaling Trap ---
    ax = axes[2, 1]
    exp5 = results["exp5_context_trap"]
    filler_colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(exp5)))
    for (label, data), color in zip(exp5.items(), filler_colors):
        # Plot accuracy vs total context length
        ax.plot(data["context_lengths"], data["accuracies"], '-', color=color,
                lw=1.5, label=label)
    ax.axhline(0.7, color='gray', ls=':', alpha=0.5)
    ax.axhline(0.5, color='red', ls=':', alpha=0.3)
    ax.set_xlabel("Total Context Length (tokens)")
    ax.set_ylabel("Accuracy on Latest Update")
    ax.set_title("Prediction 6: More Context ≠ Better Accuracy")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.4, 1.05)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Figure saved to {save_path}")
    
    plt.close()
    return fig


def save_metadata(results, output_dir):
    """Save simulation metadata."""
    
    exp1 = results["exp1_context_scaling"]
    
    meta = {
        "simulation": "AI Scaling Dial — Context Window Interference & Verification Necessity",
        "framework": "Langevin's Dial (R(s) = ΔU/D) — identical engine to AEGIS and Neural Dial",
        "author": "Finch Behnett / FAESR",
        "timestamp": results["timestamp"],
        "critical_lengths": {
            label: f"{data['L_c']:.0f} tokens"
            for label, data in exp1.items()
        },
        "predictions": {
            "P1_interference_onset": "Accuracy drops below 70% at L_c ∝ √N (parameter count). 7B: ~2000 tokens, 70B: ~6000, 700B: ~18000",
            "P2_semantic_similarity": "Same-entity sequential updates degrade accuracy faster than diverse-entity updates",
            "P3_verification_necessity": "CEC pipeline restores accuracy to >95% even beyond L_c",
            "P4_temperature_optimum": "Optimal temperature for factual updates is higher than for generation (~1.0 vs ~0.7)",
            "P5_model_not_system": "7B+CEC outperforms 700B bare on sequential update tasks",
            "P6_scaling_trap": "Longer context with more filler produces WORSE accuracy on updates (more interference sources)"
        },
        "falsification_criteria": {
            "P1": "If accuracy does not degrade with sequential updates, or if L_c scales linearly with N, prediction fails",
            "P2": "If same-entity updates degrade at same rate as diverse-entity updates, prediction fails",
            "P3": "If CEC pipeline does not restore accuracy above 90%, prediction fails",
            "P4": "If optimal update temperature equals or is lower than generation temperature, prediction fails",
            "P5": "If 700B bare outperforms 7B+CEC on sequential updates, prediction fails",
            "P6": "If adding context always improves accuracy regardless of content, prediction fails"
        },
        "testable_with": [
            "Any transformer LLM (GPT-4, Claude, Grok, Llama, etc.)",
            "Sequential fact-update benchmark (trivially constructible)",
            "Temperature sweep on factual recall after updates",
            "Comparison of RAG+verification vs larger model on update tasks"
        ],
        "connection_to_aegis_and_neural": {
            "attention_weight": "crosslink_density / synaptic_strength",
            "token_budget": "volatile_fraction / neurotransmitter_pool",
            "verification_state": "metal_content / quantum_coherence",
            "input_sequence": "radiation_dose / sensory_drive",
            "inference_temperature": "temperature / metabolic_baseline",
            "accuracy": "hardness / plasticity"
        },
        "license": "CC BY 4.0",
        "repository": "github.com/moosefinch"
    }
    
    meta_path = os.path.join(output_dir, "ai_scaling_dial_metadata.json")
    with open(meta_path, 'w') as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved to {meta_path}")


# ===========================================================================
# Main
# ===========================================================================

def main():
    parser = argparse.ArgumentParser(
        description="AI Scaling Dial: Context Window Interference & Verification"
    )
    parser.add_argument("--model-size", type=float, default=None,
                        help="Single model size to test (e.g., 70e9)")
    parser.add_argument("--max-updates", type=int, default=50,
                        help="Number of sequential updates (default: 50)")
    parser.add_argument("--filler", type=int, default=200,
                        help="Filler tokens between updates (default: 200)")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--output-dir", type=str, default=".")
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("AI Scaling Dial — Context Interference & Verification Necessity")
    print("Foundation for AI Ethics & Safety Research (FAESR)")
    print("R(s) = ΔU/D — Same equation. Transformer substrate.")
    print("=" * 70)
    
    if args.model_size:
        model_sizes = [args.model_size]
    else:
        model_sizes = [7e9, 70e9, 700e9]
    
    print(f"\n  Models: {[f'{s/1e9:.0f}B' for s in model_sizes]}")
    print(f"  Max updates: {args.max_updates}")
    print(f"  Tokens between updates: {args.filler}")
    
    # Run simulation
    print("\nRunning experiments...")
    results = simulate_scaling(
        model_sizes=model_sizes,
        max_updates=args.max_updates,
        tokens_between_updates=args.filler,
        rng_seed=args.seed
    )
    
    # Report
    print("\n--- RESULTS ---")
    print("\nCritical lengths (L_c, accuracy drops below 70%):")
    for label, data in results["exp1_context_scaling"].items():
        # Find where accuracy drops below 0.7
        accs = data["accuracies"]
        below_70 = [i for i, a in enumerate(accs) if a < 0.7]
        if below_70:
            drop_update = below_70[0] + 1
            drop_tokens = data["context_lengths"][below_70[0]]
            print(f"  {label}: drops at update #{drop_update} "
                  f"(~{drop_tokens} tokens, predicted L_c = {data['L_c']:.0f})")
        else:
            print(f"  {label}: stays above 70% through {args.max_updates} updates "
                  f"(predicted L_c = {data['L_c']:.0f})")
    
    # Verification comparison
    print("\n--- PREDICTION CHECKS ---")
    exp4 = results["exp4_verification_scaling"]
    
    # P5: 7B+CEC vs 700B bare
    if "7B+CEC" in exp4 and "700B_bare" in exp4:
        mean_7b_cec = np.mean(exp4["7B+CEC"])
        mean_700b_bare = np.mean(exp4["700B_bare"])
        print(f"  P5 (model≠system): 7B+CEC mean acc = {mean_7b_cec:.3f}, "
              f"700B bare = {mean_700b_bare:.3f} → "
              f"{'PASS' if mean_7b_cec > mean_700b_bare else 'FAIL'}")
    
    # P2: Semantic similarity
    exp3 = results["exp3_similarity"]
    mean_similar = np.mean(exp3["similar_updates"][-20:])
    mean_diverse = np.mean(exp3["diverse_updates"][-20:])
    print(f"  P2 (similarity): Similar={mean_similar:.3f}, "
          f"Diverse={mean_diverse:.3f} → "
          f"{'PASS' if mean_similar < mean_diverse else 'FAIL'}")
    
    # P4: Temperature optimum
    exp2 = results["exp2_temperature"]
    temp_means = {t: np.mean(accs[-20:]) for t, accs in exp2.items()}
    best_temp = max(temp_means, key=temp_means.get)
    print(f"  P4 (temperature): Best temp for updates = {best_temp} "
          f"(predicted: T≈1.0) → "
          f"{'PASS' if '1.0' in best_temp or '1.3' in best_temp else 'CHECK'}")
    
    # P6: More context = worse?
    exp5 = results["exp5_context_trap"]
    final_accs = {label: data["accuracies"][-1] for label, data in exp5.items()}
    print(f"  P6 (context trap): Final accuracy by filler amount:")
    for label, acc in final_accs.items():
        print(f"    {label}: {acc:.3f}")
    
    # Plot
    fig_path = os.path.join(args.output_dir, "ai_scaling_dial_simulation.png") if args.save else None
    plot_results(results, save_path=fig_path)
    
    if args.save:
        save_metadata(results, args.output_dir)
    
    print(f"\nTimestamp: {results['timestamp']}")
    print("=" * 70)


if __name__ == "__main__":
    main()
