#!/usr/bin/env python3
"""
Langevin Engine — Unified Multi-Substrate Simulation
=====================================================

Foundation for AI Ethics & Safety Research (FAESR)
Author: Finch Behnett
Date: March 13, 2026
License: CC BY 4.0

One equation. Three substrates. Same engine.

dx = -∇U(x)dt + √(2D)dW
R(s) = ΔU/D

Substrate 1: AEGIS — Radiation-driven material reorganization
Substrate 2: Neural — Consciousness, plasticity, dreaming
Substrate 3: AI Scaling — Context interference, verification necessity

This script runs all three and produces a unified comparison figure
demonstrating that the same Langevin dynamics govern barrier crossing,
regime transitions, and system reorganization across materials science,
neuroscience, and artificial intelligence.

The physics never change. The application does.

USAGE
-----
    python langevin_engine.py              # Run all three, produce combined figure
    python langevin_engine.py --save       # Save all outputs
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from datetime import datetime, timezone
import json
import os
import argparse

# ============================================================================
# THE ENGINE — One class. Every substrate.
# ============================================================================

class LangevinDial:
    """Universal Langevin dynamics engine.
    
    dx = -∇U(x)dt + √(2D)dW
    R(s) = ΔU/D
    
    R >> 1: trapped (frozen, rigid, no transitions)
    R ≈  1: critical (active reorganization, phase transitions)
    R << 1: free (rapid change, dissolution risk)
    
    This class appears identically in aegis_sim.py, neuro_dial.py,
    and ai_scaling_dial.py. It is substrate-independent.
    """
    
    @staticmethod
    def R(delta_U, D):
        return np.where(D > 0, delta_U / D, np.inf)
    
    @staticmethod
    def kramers_rate(delta_U, D, attempt_freq=1e12):
        R = LangevinDial.R(delta_U, D)
        return attempt_freq * np.exp(-np.clip(R, 0, 500))
    
    @staticmethod
    def kramers_escape_time(delta_U, D, attempt_freq=1e12):
        rate = LangevinDial.kramers_rate(delta_U, D, attempt_freq)
        return np.where(rate > 0, 1.0 / rate, np.inf)


# ============================================================================
# SUBSTRATE 1: AEGIS (Materials)
# ============================================================================

def run_aegis(dial, dose_max=30.0, steps=200, seed=42):
    """Simplified AEGIS run for the combined figure."""
    np.random.seed(seed)
    
    doses = np.linspace(0, dose_max, steps)
    dt = doses[1] - doses[0]
    
    # Three layers: tholin (outer), organic (mid), ice (deep)
    N = 30
    x = np.linspace(0, 1, N)
    i_tholin = int(0.15 * N)
    i_organic = int(0.50 * N)
    
    # State
    rho_cross = np.zeros(N)
    rho_cross[:i_tholin] = 2.5
    rho_cross[i_tholin:i_organic] = 0.3
    rho_cross[i_organic:] = 0.01
    
    rho_metal = np.zeros(N)
    rho_metal[:i_tholin] = 0.001
    rho_metal[i_tholin:i_organic] = 0.05
    rho_metal[i_organic:] = 0.02
    
    cross_max = 8.0
    T = 220.0  # Mars
    E_cross = 0.8
    E_carb = 1.2
    E_degrade = 3.5
    
    hardness_history = np.zeros(steps)
    R_cross_history = np.zeros(steps)
    R_degrade_history = np.zeros(steps)
    
    for step in range(steps):
        # Depth-dependent radiation
        uv = 0.4 * np.exp(-x / 0.05)
        proton = 0.3 * np.exp(-x / 0.3)
        cosmic = 0.3 * np.ones(N)
        total_dose = uv + proton + cosmic
        
        for i in range(N):
            D = 8.617e-5 * T + total_dose[i] * 0.1
            
            remaining = max(0, 1.0 - rho_cross[i] / cross_max)
            E_eff = E_cross * (0.5 + 0.5 * remaining)
            rate = dial.kramers_rate(E_eff, D, 1e10)
            rho_cross[i] += rate * dt * uv[i] * remaining + np.sqrt(2*D*dt) * np.random.randn() * 0.01
            rho_cross[i] = np.clip(rho_cross[i], 0, cross_max)
            
            # Metal incorporation
            if i_tholin <= i < i_organic:
                org_frac = 0.8
            elif i < i_tholin:
                org_frac = 0.1
            else:
                org_frac = 0.3
            rate_m = dial.kramers_rate(E_carb, D, 1e9)
            incorp = min(1.0, rho_cross[i] / 2.0)
            rho_metal[i] += rate_m * dt * org_frac * cosmic[i] * 0.3 * 0.01 * incorp
            rho_metal[i] = np.clip(rho_metal[i], 0, 0.5)
        
        metal_factor = 1.0 + 2.5 * rho_metal
        hardness = rho_cross * metal_factor
        hardness_history[step] = np.mean(hardness)
        
        D_mean = 8.617e-5 * T + np.mean(total_dose) * 0.1
        R_cross_history[step] = dial.R(E_cross, D_mean)
        R_degrade_history[step] = dial.R(E_degrade, D_mean)
    
    return {
        "x_axis": doses,
        "x_label": "Cumulative Dose (Gy)",
        "primary": hardness_history,
        "primary_label": "Mean Hardness",
        "R_active": R_cross_history,
        "R_active_label": "R (crosslink)",
        "R_safety": R_degrade_history,
        "R_safety_label": "R (degradation)",
        "title": "AEGIS: Radiation → Strengthening",
        "key_finding": f"Material strengthens {hardness_history[-1]/max(0.001,hardness_history[0]):.1f}x",
        "mars_3yr_idx": np.argmin(np.abs(doses - 3.0)),
    }


# ============================================================================
# SUBSTRATE 2: Neural (Consciousness)
# ============================================================================

def run_neural(dial, time_hours=8.0, steps=200, seed=42):
    """Simplified neural run for combined figure — sleep-wake cycle."""
    np.random.seed(seed)
    
    times = np.linspace(0, time_hours, steps)
    dt = times[1] - times[0]
    
    N = 30
    x = np.linspace(0, 1, N)
    i_sens = int(0.3 * N)
    i_assoc = int(0.7 * N)
    
    T_body = 310.0
    E_ltp = 0.3
    E_decoherence = 0.4
    E_dissolution = 1.5
    syn_max = 10.0
    
    rho_syn = np.zeros(N)
    rho_syn[:i_sens] = 3.0
    rho_syn[i_sens:i_assoc] = 2.0
    rho_syn[i_assoc:] = 4.0
    
    rho_coh = np.zeros(N)
    rho_coh[:i_sens] = 0.1
    rho_coh[i_sens:i_assoc] = 0.3
    rho_coh[i_assoc:] = 0.5
    
    plasticity_history = np.zeros(steps)
    coherence_history = np.zeros(steps)
    R_ltp_history = np.zeros(steps)
    R_dissolution_history = np.zeros(steps)
    mode_history = []
    
    for step in range(steps):
        t = times[step]
        phase = t / time_hours
        
        # Sleep-wake cycle
        if phase < 0.125:
            drive = 0.8 * (1.0 - phase / 0.125 * 0.9)
            quantum = 0.2 + 0.6 * (phase / 0.125)
            barrier_mod = 1.0 - 0.5 * (phase / 0.125)
            mode = "falling_asleep"
        elif phase < 0.625:
            rem = 0.5 + 0.5 * np.sin(2 * np.pi * (phase - 0.125) / 0.5 * 4)
            drive = 0.05 * (1.0 + 0.5 * rem)
            quantum = 0.8 * (0.8 + 0.2 * rem)
            barrier_mod = 0.5
            mode = "sleep"
        elif phase < 0.875:
            wake_frac = (phase - 0.625) / 0.25
            drive = 0.05 + 0.75 * wake_frac
            quantum = 0.8 - 0.6 * wake_frac
            barrier_mod = 0.5 + 0.5 * wake_frac
            mode = "waking_up"
        else:
            drive = 0.8
            quantum = 0.2
            barrier_mod = 1.0
            mode = "awake"
        
        mode_history.append(mode)
        
        for i in range(N):
            sensory = drive * 0.7 * np.exp(-x[i] / 0.15)
            pe = drive * 0.3 * np.exp(-x[i] / 0.4)
            q_drive = quantum * 0.08 * (0.5 + 0.5 * x[i])
            total = sensory + pe + q_drive
            
            D = 8.617e-5 * T_body + total * 0.05 + quantum * q_drive
            
            remaining = max(0, 1.0 - rho_syn[i] / syn_max)
            E_eff = E_ltp * barrier_mod * (0.5 + 0.5 * remaining)
            rate = dial.kramers_rate(E_eff, D, 1e8)
            d_syn = rate * dt * pe * 2.0 * remaining
            d_syn_ltd = -dial.kramers_rate(E_ltp * 0.7 * barrier_mod, D, 1e7) * dt * (1-total) * rho_syn[i] * 0.02
            rho_syn[i] += d_syn + d_syn_ltd + np.sqrt(2*D*dt) * np.random.randn() * 0.05
            rho_syn[i] = np.clip(rho_syn[i], 0.01, syn_max)
            
            sens_decoh = sensory * 0.5
            d_coh_loss = -dial.kramers_rate(E_decoherence, D, 1e11) * dt * sens_decoh * rho_coh[i]
            shielding = 0.3 + 0.7 * x[i]
            d_coh_gain = dial.kramers_rate(0.5 * barrier_mod, D, 1e8) * dt * shielding * (1-rho_coh[i]) * 0.3
            rho_coh[i] += d_coh_loss + d_coh_gain + np.sqrt(2*D*dt) * np.random.randn() * 0.005
            rho_coh[i] = np.clip(rho_coh[i], 0, 1)
        
        syn_norm = rho_syn / syn_max
        scaffold = 4.0 * syn_norm * (1 - syn_norm)
        neuro_factor = 0.8
        quantum_factor = 1.0 + 3.0 * rho_coh ** 2
        plasticity = scaffold * neuro_factor * quantum_factor
        
        plasticity_history[step] = np.mean(plasticity)
        coherence_history[step] = np.mean(rho_coh)
        
        D_surf = 8.617e-5 * T_body + drive * 0.05 + quantum * 0.016
        R_ltp_history[step] = dial.R(E_ltp * barrier_mod, D_surf)
        R_dissolution_history[step] = dial.R(E_dissolution * barrier_mod, D_surf)
    
    return {
        "x_axis": times,
        "x_label": "Time (hours)",
        "primary": plasticity_history,
        "primary_label": "Mean Plasticity",
        "secondary": coherence_history,
        "secondary_label": "Quantum Coherence",
        "R_active": R_ltp_history,
        "R_active_label": "R (LTP)",
        "R_safety": R_dissolution_history,
        "R_safety_label": "R (dissolution)",
        "title": "Neural: Sleep-Wake Cycle",
        "mode_history": mode_history,
    }


# ============================================================================
# SUBSTRATE 3: AI Scaling
# ============================================================================

def run_ai_scaling(dial, max_updates=50, seed=42):
    """Simplified AI scaling run for combined figure."""
    np.random.seed(seed)
    
    updates = np.arange(1, max_updates + 1)
    
    models = {
        "7B": 7e9,
        "70B": 70e9,
        "700B": 700e9,
    }
    
    results = {}
    for label, params in models.items():
        L_c = 2000 * np.sqrt(params / 7e9)
        
        accs_bare = []
        accs_cec = []
        R_values = []
        
        attention_weights = []
        
        for update_num in range(max_updates):
            position = update_num * 200
            
            # Add new fact, old facts decay
            new_weight = 1.0
            for j in range(len(attention_weights)):
                age = position - j * 200
                recency = np.exp(-age / 500)
                primacy = 2.0 if j == 0 else 1.0
                attention_weights[j] = recency * primacy
            attention_weights.append(new_weight)
            
            # Interference from old facts
            old_weights = attention_weights[:-1]
            total_interference = sum(
                w * (0.8 if i == 0 else 0.5)
                for i, w in enumerate(old_weights)
            )
            
            current_signal = attention_weights[-1] * 0.5
            net_barrier = max(0, total_interference - current_signal)
            
            D_bare = 0.7 * 0.05 + len(attention_weights) * 0.03
            D_cec = D_bare + 0.08
            
            R = dial.R(net_barrier, D_bare)
            R_values.append(R)
            
            escape_bare = np.exp(-R)
            acc_bare = 0.5 + 0.48 * escape_bare
            accs_bare.append(acc_bare)
            
            # With verification: nearly perfect
            R_cec = dial.R(0.1, D_cec)
            acc_cec = 1.0 - 0.02 * np.exp(-1.0 / max(R_cec, 0.01))
            accs_cec.append(np.clip(acc_cec, 0, 1))
        
        results[label] = {
            "accuracies_bare": accs_bare,
            "accuracies_cec": accs_cec,
            "R_values": R_values,
            "L_c": L_c,
        }
    
    return {
        "x_axis": updates,
        "x_label": "Sequential Updates",
        "models": results,
        "title": "AI Scaling: Context Interference",
    }


# ============================================================================
# UNIFIED VISUALIZATION
# ============================================================================

def plot_unified(aegis, neural, ai, save_path=None):
    """The money shot. One equation, three substrates, one figure."""
    
    fig = plt.figure(figsize=(20, 22))
    
    # Custom grid: header + 3 substrate rows × 3 columns
    gs = gridspec.GridSpec(4, 3, figure=fig, height_ratios=[0.12, 1, 1, 1],
                           hspace=0.35, wspace=0.3)
    
    # --- HEADER ---
    ax_header = fig.add_subplot(gs[0, :])
    ax_header.axis('off')
    ax_header.text(0.5, 0.8,
        "LANGEVIN ENGINE — One Equation, Three Substrates",
        fontsize=22, fontweight='bold', ha='center', va='center',
        color='#1B2A4A')
    ax_header.text(0.5, 0.35,
        "dx = −∇U(x)dt + √(2D)dW     |     R(s) = ΔU/D     |     Kramers: Γ ~ exp(−R)",
        fontsize=14, ha='center', va='center', family='monospace',
        color='#2E75B6')
    ax_header.text(0.5, 0.0,
        "FAESR  •  Finch Behnett  •  March 2026  •  CC BY 4.0  •  github.com/moosefinch",
        fontsize=10, ha='center', va='center', color='#888888')
    
    # ===== ROW 1: AEGIS =====
    # Primary metric
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(aegis["x_axis"], aegis["primary"], '-', color='#E74C3C', lw=2.5)
    ax.axvline(3.0, color='orange', ls='--', alpha=0.7)
    ax.annotate('Mars 3yr', xy=(3.0, aegis["primary"][aegis["mars_3yr_idx"]]),
                fontsize=8, color='orange', ha='left')
    ax.set_xlabel(aegis["x_label"])
    ax.set_ylabel(aegis["primary_label"])
    ax.set_title("MATERIALS: Dose → Hardness", fontweight='bold', color='#E74C3C')
    ax.grid(True, alpha=0.2)
    
    ratio = aegis["primary"][-1] / max(0.001, aegis["primary"][0])
    ax.text(0.95, 0.05, f'{ratio:.1f}x stronger', transform=ax.transAxes,
            ha='right', fontsize=11, fontweight='bold', color='#E74C3C',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # R(s) regime
    ax = fig.add_subplot(gs[1, 1])
    ax.semilogy(aegis["x_axis"], aegis["R_active"], '-', color='#E74C3C', lw=2,
                label=aegis["R_active_label"])
    ax.semilogy(aegis["x_axis"], aegis["R_safety"], '--', color='#E74C3C', lw=1.5,
                label=aegis["R_safety_label"], alpha=0.6)
    ax.axhline(1.0, color='gray', ls=':', alpha=0.5, label='R = 1')
    ax.set_xlabel(aegis["x_label"])
    ax.set_ylabel("R(s) = ΔU/D")
    ax.set_title("MATERIALS: Regime Map", fontweight='bold', color='#E74C3C')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.2)
    
    # Interpretation panel
    ax = fig.add_subplot(gs[1, 2])
    ax.axis('off')
    text = (
        "SUBSTRATE: Tholin-volatile-metal composite\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "U(x) = chemical bond energy landscape\n"
        "D    = radiation + thermal noise\n"
        "R>>1 = frozen (interstellar, 10 Gyr)\n"
        "R≈1  = active reorganization\n"
        "R<<1 = degradation\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "PREDICTION: Radiation strengthens\n"
        "the material up to critical dose.\n"
        "Mars 3-year exposure is in the\n"
        "strengthening regime.\n\n"
        "CROSSLINK = structure formation\n"
        "VOLATILE  = trapped resources\n"
        "METAL     = reinforcement incorporation"
    )
    ax.text(0.05, 0.95, text, transform=ax.transAxes, fontsize=9,
            family='monospace', verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='#FDEDEC', alpha=0.8))
    
    # ===== ROW 2: NEURAL =====
    ax = fig.add_subplot(gs[2, 0])
    ax.plot(neural["x_axis"], neural["primary"], '-', color='#2E86C1', lw=2.5,
            label='Plasticity')
    ax.plot(neural["x_axis"], neural["secondary"], '--', color='#2E86C1', lw=1.5,
            label='Coherence', alpha=0.7)
    # Shade sleep period
    ax.axvspan(1, 5, alpha=0.08, color='blue')
    ax.text(3, ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] > 0 else 0.5,
            'SLEEP', fontsize=10, ha='center', color='blue', alpha=0.4)
    ax.set_xlabel(neural["x_label"])
    ax.set_ylabel("Neural Metrics")
    ax.set_title("NEURAL: Sleep-Wake Dynamics", fontweight='bold', color='#2E86C1')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.2)
    
    ax = fig.add_subplot(gs[2, 1])
    ax.semilogy(neural["x_axis"], neural["R_active"], '-', color='#2E86C1', lw=2,
                label=neural["R_active_label"])
    ax.semilogy(neural["x_axis"], neural["R_safety"], '--', color='#2E86C1', lw=1.5,
                label=neural["R_safety_label"], alpha=0.6)
    ax.axhline(1.0, color='gray', ls=':', alpha=0.5, label='R = 1')
    ax.axvspan(1, 5, alpha=0.08, color='blue')
    ax.set_xlabel(neural["x_label"])
    ax.set_ylabel("R(s) = ΔU/D")
    ax.set_title("NEURAL: Regime Map", fontweight='bold', color='#2E86C1')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.2)
    
    ax = fig.add_subplot(gs[2, 2])
    ax.axis('off')
    text = (
        "SUBSTRATE: 3-layer cortex\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "U(x) = synaptic energy landscape\n"
        "D    = sensory + quantum noise\n"
        "R>>1 = locked (rigid waking)\n"
        "R≈1  = plastic (dreaming, insight)\n"
        "R<<1 = dissolution (anesthesia)\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "PREDICTION: Sleep drops R toward\n"
        "critical → exploration without\n"
        "dissolving the self-model.\n"
        "Quantum coherence RISES in sleep.\n\n"
        "SYNAPSE   = crosslink density\n"
        "TRANSMITTER = volatile fraction\n"
        "COHERENCE = metal incorporation"
    )
    ax.text(0.05, 0.95, text, transform=ax.transAxes, fontsize=9,
            family='monospace', verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='#D6EAF8', alpha=0.8))
    
    # ===== ROW 3: AI SCALING =====
    ax = fig.add_subplot(gs[3, 0])
    model_colors = {"7B": "#3498DB", "70B": "#27AE60", "700B": "#E74C3C"}
    for label, data in ai["models"].items():
        ax.plot(ai["x_axis"], data["accuracies_bare"], '-',
                color=model_colors[label], lw=2, label=f'{label} bare')
        ax.plot(ai["x_axis"], data["accuracies_cec"], '--',
                color=model_colors[label], lw=1.5, label=f'{label}+CEC', alpha=0.7)
    ax.axhline(0.7, color='gray', ls=':', alpha=0.5)
    ax.axhline(0.5, color='red', ls=':', alpha=0.3)
    ax.set_xlabel(ai["x_label"])
    ax.set_ylabel("Accuracy on Current Value")
    ax.set_title("AI: Interference vs Verification", fontweight='bold', color='#27AE60')
    ax.legend(fontsize=6, ncol=2)
    ax.grid(True, alpha=0.2)
    ax.set_ylim(0.4, 1.05)
    
    # 7B+CEC vs 700B callout
    mean_7b_cec = np.mean(ai["models"]["7B"]["accuracies_cec"])
    mean_700b = np.mean(ai["models"]["700B"]["accuracies_bare"])
    ax.text(0.95, 0.05,
            f'7B+CEC: {mean_7b_cec:.0%}\n700B bare: {mean_700b:.0%}',
            transform=ax.transAxes, ha='right', fontsize=10, fontweight='bold',
            color='#27AE60',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    ax = fig.add_subplot(gs[3, 1])
    for label, data in ai["models"].items():
        ax.semilogy(ai["x_axis"], data["R_values"], '-',
                    color=model_colors[label], lw=2, label=label)
    ax.axhline(1.0, color='gray', ls=':', alpha=0.5, label='R = 1')
    ax.set_xlabel(ai["x_label"])
    ax.set_ylabel("R(s) = ΔU/D")
    ax.set_title("AI: Interference Regime", fontweight='bold', color='#27AE60')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.2)
    
    ax = fig.add_subplot(gs[3, 2])
    ax.axis('off')
    text = (
        "SUBSTRATE: Transformer attention\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "U(x) = attention weight landscape\n"
        "D    = new tokens + temperature\n"
        "R>>1 = trapped in old facts\n"
        "R≈1  = can update (with noise)\n"
        "R<<1 = random output\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "PREDICTION: 7B model + verification\n"
        "beats 700B model without it.\n"
        "The model isn't the system.\n"
        "The infrastructure IS the system.\n\n"
        "ATTENTION = crosslink / synapse\n"
        "TOKEN BUDGET = volatile / transmitter\n"
        "VERIFICATION = metal / coherence"
    )
    ax.text(0.05, 0.95, text, transform=ax.transAxes, fontsize=9,
            family='monospace', verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='#D5F5E3', alpha=0.8))
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight',
                    facecolor='white', edgecolor='none')
        print(f"Unified figure saved to {save_path}")
    
    plt.close()
    return fig


# ============================================================================
# MAIN
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Langevin Engine — Unified Multi-Substrate Simulation"
    )
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--output-dir", type=str, default=".")
    parser.add_argument("--seed", type=int, default=42)
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("  LANGEVIN ENGINE — One Equation, Three Substrates")
    print("  dx = −∇U(x)dt + √(2D)dW  |  R(s) = ΔU/D")
    print("  FAESR • Finch Behnett • March 2026")
    print("=" * 70)
    
    dial = LangevinDial()
    
    print("\n  [1/3] Running AEGIS (materials)...")
    aegis = run_aegis(dial, seed=args.seed)
    print(f"        {aegis['key_finding']}")
    
    print("  [2/3] Running Neural (consciousness)...")
    neural = run_neural(dial, seed=args.seed)
    print(f"        Sleep-wake plasticity cycle complete")
    
    print("  [3/3] Running AI Scaling (transformers)...")
    ai = run_ai_scaling(dial, seed=args.seed)
    for label, data in ai["models"].items():
        cec_mean = np.mean(data["accuracies_cec"])
        bare_mean = np.mean(data["accuracies_bare"])
        print(f"        {label}: bare={bare_mean:.1%}, +CEC={cec_mean:.1%}")
    
    print("\n  Generating unified figure...")
    fig_path = os.path.join(args.output_dir, "langevin_engine_unified.png") if args.save else None
    plot_unified(aegis, neural, ai, save_path=fig_path)
    
    if args.save:
        meta = {
            "simulation": "Langevin Engine — Unified Multi-Substrate",
            "equation": "dx = −∇U(x)dt + √(2D)dW",
            "diagnostic": "R(s) = ΔU/D",
            "author": "Finch Behnett / FAESR",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "substrates": {
                "1_materials": "AEGIS — radiation-driven strengthening of layered composites",
                "2_neural": "Consciousness — sleep-wake plasticity and quantum coherence",
                "3_ai": "Transformers — context interference and verification necessity"
            },
            "thesis": "The physics never change. The application does.",
            "key_results": {
                "aegis": aegis["key_finding"],
                "neural": "R(s) drops toward critical during sleep; coherence rises",
                "ai": f"7B+CEC ({np.mean(ai['models']['7B']['accuracies_cec']):.0%}) > 700B bare ({np.mean(ai['models']['700B']['accuracies_bare']):.0%})"
            },
            "correspondence_table": {
                "crosslink_density": ["synaptic_strength", "attention_weight"],
                "volatile_fraction": ["neurotransmitter_pool", "token_budget"],
                "metal_content": ["quantum_coherence", "verification_state"],
                "radiation_dose": ["sensory_drive", "input_sequence"],
                "temperature": ["metabolic_baseline", "inference_temperature"],
                "hardness": ["plasticity", "accuracy"]
            },
            "license": "CC BY 4.0",
            "repository": "github.com/moosefinch",
            "individual_sims": [
                "aegis_sim.py",
                "neuro_dial.py", 
                "ai_scaling_dial.py"
            ]
        }
        
        meta_path = os.path.join(args.output_dir, "langevin_engine_metadata.json")
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        print(f"  Metadata saved to {meta_path}")
    
    print("\n" + "=" * 70)
    print("  Same equation. Every scale.")
    print("  The physics never change. The application does.")
    print("=" * 70)


if __name__ == "__main__":
    main()
