"""
Runs every experiment and regenerates all CSVs + figures in results/.
    python main.py          (takes about 5 minutes on a laptop)
For the live demo use:  python demo.py
"""

from experiments import run_dynamic, run_rl, run_static

if __name__ == "__main__":
    print("\n### Experiment 1: static routing ###")
    run_static.main()
    print("\n### Experiment 2: Q-learning (preliminary) ###")
    run_rl.main()
    print("\n### Experiment 3: dynamic routing ###")
    run_dynamic.main()
    print("\nAll results written to results/ and results/figures/")
