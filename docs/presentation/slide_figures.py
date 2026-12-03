"""
Assets for the mid-sem slides (run from the project root with the project venv):

    python docs/presentation/slide_figures.py

Creates, in docs/presentation/assets/:
  - eq_*.png          equations rendered in a Times-style math font (STIX), sized for >= 24 pt on a slide
  - rl_greedy_seed0.json   greedy-route cost during Q-learning training (seed 0, 8 stops) for the native chart
Nothing here is a new experiment: the RL curve re-runs the same seeded training used in the report (identical numbers).
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from baseline.exact import held_karp
from environment.city import City
from rl.q_learning import QLearningRouter
from utils.metrics import route_cost

ASSETS = Path(__file__).resolve().parent / "assets"
ASSETS.mkdir(exist_ok=True)

plt.rcParams.update({"mathtext.fontset": "stix", "font.family": "STIXGeneral"})

EQUATIONS = {
    "eq_travel": r"$t_{uv}=\frac{\ell_{uv}\,\kappa_{uv}}{v_f}\times 60$",
    "eq_route": r"$C(\pi)=d_{0\pi_1}+\sum_{k=1}^{n-1} d_{\pi_k\pi_{k+1}}+d_{\pi_n 0}$",
    "eq_aco_p": r"$p_{ij}=\frac{\tau_{ij}^{\alpha}\,\eta_{ij}^{\beta}}{\sum_{l\in U}\,\tau_{il}^{\alpha}\,\eta_{il}^{\beta}},\qquad \eta_{ij}=\frac{1}{d_{ij}}$",
    "eq_aco_u": r"$\tau_{ij}\leftarrow(1-\rho)\,\tau_{ij}+\sum_{a}\Delta\tau_{ij}^{a}$",
    "eq_q": r"$Q(s,a)\leftarrow Q(s,a)+\alpha\,[\,r+\gamma\,\max_{a'}Q(s',a')-Q(s,a)\,]$",
}
FONT_PT = 30   # rendered at 300 dpi and placed at natural size -> glyphs larger than 24 pt text


def render_equations():
    """Render each equation tightly (bbox_inches='tight') and record its natural size in inches."""
    from PIL import Image
    sizes = {}
    for name, tex in EQUATIONS.items():
        fig = plt.figure(figsize=(12, 3))
        fig.text(0.02, 0.5, tex, fontsize=FONT_PT, color="#1B2A2F", va="center")
        path = ASSETS / f"{name}.png"
        fig.savefig(path, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.06)
        plt.close(fig)
        w, h = Image.open(path).size
        sizes[name] = [round(w / 300, 3), round(h / 300, 3)]   # inches at natural size
    (ASSETS / "eq_sizes.json").write_text(json.dumps(sizes, indent=1))
    return sizes


def rl_curve():
    matrix = City(n_stops=8, seed=0).cost_matrix
    optimum = route_cost(held_karp(matrix), matrix)
    router = QLearningRouter(n_episodes=20000, seed=0)
    router.train(matrix, eval_every=500)
    episodes, costs = zip(*router.greedy_costs)
    data = {"episodes": list(episodes), "greedy_cost": [round(c, 2) for c in costs], "optimum": round(optimum, 2)}
    (ASSETS / "rl_greedy_seed0.json").write_text(json.dumps(data))
    return data


if __name__ == "__main__":
    print(render_equations())
    d = rl_curve()
    print("RL points:", len(d["episodes"]), "final", d["greedy_cost"][-1], "optimum", d["optimum"])
