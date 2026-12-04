"""
Builds End_Sem_Report.tex from Mid_Sem_Report.tex (same NSUT format), replacing and adding
the end-semester content. Every replacement must match exactly once, otherwise the script stops,
so the mid-sem file is never silently mis-edited.

Run from the project root:   python docs/report/build_end_sem_report.py
Then compile End_Sem_Report.tex on Overleaf (upload the docs/report folder, or the zip this
script writes: docs/End_Sem_Report_Overleaf.zip).
"""
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "Mid_Sem_Report.tex").read_text(encoding="utf-8")


def rep(old, new):
    global src
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"expected 1 match, found {n}: {old[:80]!r}")
    src = src.replace(old, new)


# ------------------------------------------------------------------ front matter
rep(r"\includegraphics[width=3.6cm]{../nsut_logo.png}", r"\includegraphics[width=3.6cm]{nsut_logo.png}")   # logo sits next to the .tex
rep(r"%  B.Tech Project-II Mid-Semester Report (NSUT, ECE format)",
    r"%  B.Tech Project-II End-Semester (Final) Report (NSUT, ECE format)")
rep(r"%  Build:  tectonic Mid_Sem_Report.tex      (or upload this folder to Overleaf)",
    r"%  Build:  tectonic End_Sem_Report.tex      (or upload this folder to Overleaf)"
    "\n" r"%  Generated from Mid_Sem_Report.tex by build_end_sem_report.py")
rep(r"\newcommand{\SubmissionMonth}{September 2026}", r"\newcommand{\SubmissionMonth}{December 2026}")
rep(r"made it possible to complete this stage of the project.", r"made it possible to complete this project.")

ABSTRACT_START = r"Last-mile delivery vehicles must visit many customers in a single round"
a0 = src.index(ABSTRACT_START)
a1 = src.index("\n", a0)
src = src[:a0] + r"""Last-mile delivery vehicles must visit many customers in a single round, while traffic conditions and customer orders change during the day. This project studies \emph{adaptive} route planning for such dynamic delivery systems using Ant Colony Optimization (ACO) and Reinforcement Learning (RL), and reports all eight stages of the work. A reproducible simulator converts a synthetic road network into a travel-time matrix with Dijkstra's algorithm; Nearest-Neighbour, 2-opt and an exact Held--Karp reference serve as baselines for an Ant System variant of ACO and a tabular Q-learning router. Over 50 simulated cities per setting, ACO was 12.45 minutes faster than Nearest-Neighbour and 2.48 minutes faster than Nearest-Neighbour with 2-opt on 20-stop instances, and Q-learning found the optimum on all 50 eight-stop cities but its table grows to 22 million states at 20 stops. When a traffic jam and a new order occur mid-route, every tested re-planning strategy saved time compared with not re-planning (up to 4.43 minutes at 15 stops). A check with a perfect strategy-picker showed that in this one-event setting the simple rule ``try every strategy and keep the fastest plan'' already reaches the best possible result, so a learning component has nothing to learn there. A second simulator was therefore built in which several jams clear after an unknown time and orders arrive throughout the day. In it, RL was used as a decision layer above ACO that decides \emph{when} to re-plan. Learning from whole days failed because day-to-day variation (20--30 minutes) hides the effect of one decision (about 1 minute); replaying the same day with and without re-planning (a rollout) removed this noise and showed that re-planning made no difference in 91\% of 702 decisions. The resulting rule matched ``try all, keep the best'' on 30 unseen days (100.28 vs 100.29 minutes at 15 stops) with about 40\% fewer re-plans. Every claim was tested with the paired Wilcoxon signed-rank test with Holm correction; the advantage of warm-starting ACO with old pheromone, reported as preliminary at mid-semester, was not statistically significant. All data are simulated.""" + src[a1:]
rep(r"Dynamic Vehicle Routing, Travelling Salesman Problem, Re-planning.",
    r"Dynamic Vehicle Routing, Travelling Salesman Problem, Re-planning, Rollout, Statistical Testing.")

rep(r"""$\lambda$ & Pheromone reset strength for warm-started re-planning\\""",
    r"""$\lambda$ & Pheromone reset strength for warm-started re-planning\\
$L_{m}$ & Length (minutes) of the morning plan; used to scale event times and rewards\\
$A_{k}$ & Advantage of re-planning at decision $k$ (minutes saved, measured by replay)\\
$p$, $p_{\mathrm{Holm}}$ & Wilcoxon signed-rank p-value; Holm-adjusted p-value\\""")
rep(r"""AS & Ant System\\""", r"""AS & Ant System\\
CI & Confidence interval\\""")

# ------------------------------------------------------------------ chapter 1
rep(r"""  \item Evaluate all methods quantitatively over multiple random instances (final semester: integrate RL with ACO into a hybrid adaptive planner).""",
    r"""  \item Integrate RL with ACO into a hybrid adaptive planner, and test it in a dynamic setting where the future is uncertain.
  \item Evaluate all methods over many random instances and establish which differences are statistically significant.""")
rep(r"""  \item At the end of the semester: a hybrid ACO+RL adaptive planner and a final report.""",
    r"""  \item A hybrid ACO+RL planner in which RL decides when to re-plan and ACO plans the route, with statistically tested comparisons and a final report.""")
rep(r"""\section{Scope of the Mid-Semester Work}
The complete project is divided into eight stages (\tabref{tab:plan}, Chapter~4). This report covers Stages 1--5: problem formulation, the simulation environment, baselines, ACO, and the dynamic re-planning layer together with a small-scale Q-learning prototype. All data are \emph{simulated}; results involving RL and dynamic re-planning are \emph{preliminary}.""",
    r"""\section{Scope of this Report}
The complete project is divided into eight stages (\tabref{tab:plan}, Chapter~4). Stages 1--5 (problem formulation, simulation environment, baselines, ACO, the one-event dynamic layer and a small-scale Q-learning prototype) were presented at mid-semester. This final report adds Stage 6 (a simulator with an uncertain future and an RL decision layer above ACO), Stage 7 (statistical testing on 50 instances per setting) and Stage 8 (integrated demonstration and documentation), and revises the mid-semester results with the larger evaluation. All data are \emph{simulated}.""")

# ------------------------------------------------------------------ chapter 2
rep(r"""This motivates the hybrid planned for the final semester of this project, in which learned values will inform ACO.""",
    r"""This motivated the hybrid of this project. As Chapter~3 explains, the final design gives RL a different role: instead of shaping pheromone, it decides \emph{when} ACO-based re-planning should be run.""")
rep(r"""\section{Summary of the Literature}""",
    r"""\section{Rollout and Policy Improvement}
Bertsekas, Tsitsiklis and Wu~\cite{bertsekas1997} introduced rollout algorithms for combinatorial optimization: the value of a decision is estimated by simulating the rest of the problem with a fixed base policy, once for each candidate decision, and the decision with the better simulated outcome is chosen. This is one step of policy iteration and is treated in detail in~\cite{bertsekas2019}. Because each candidate is evaluated on the \emph{same} simulated future, rollouts compare decisions without the noise that comes from comparing different episodes. This project uses this idea to learn when re-planning pays off.

\section{Statistical Comparison of Algorithms}
When algorithms are run on the same set of instances, their results are paired. Dem\v{s}ar~\cite{demsar2006} recommends the Wilcoxon signed-rank test~\cite{wilcoxon1945} for comparing two algorithms over multiple instances, because it does not assume normally distributed differences and is less affected by outliers than the paired t-test. When many comparisons are made, some will appear significant by chance; the Holm procedure~\cite{holm1979} controls the probability of even one false positive across a family of tests. Bootstrap resampling~\cite{efron1993} gives confidence intervals for a mean difference without distributional assumptions.

\section{Summary of the Literature}""")
rep(r"""Nazari \emph{et al.}~\cite{nazari2018}, Kool \emph{et al.}~\cite{kool2019} & Deep RL for VRP/TSP & Near-optimal on large instances & Heavy training/GPU; future direction\\""",
    r"""Nazari \emph{et al.}~\cite{nazari2018}, Kool \emph{et al.}~\cite{kool2019} & Deep RL for VRP/TSP & Near-optimal on large instances & Heavy training/GPU; future direction\\
Bertsekas \emph{et al.}~\cite{bertsekas1997} & Rollout algorithms & Simulating each choice improves a base policy & Basis of our replay learning\\
Dem\v{s}ar~\cite{demsar2006}; Holm~\cite{holm1979} & Statistical comparison of algorithms & Wilcoxon test; multiple-test correction & Basis of our evaluation\\""")
rep(r"""and measures when adaptation helps. No claim of algorithmic novelty is made at the mid-semester stage.""",
    r"""and measures when adaptation helps, with every comparison tested for statistical significance. It also asks where in a dynamic delivery system RL is actually useful. No claim of algorithmic novelty is made.""")

# ------------------------------------------------------------------ chapter 3
rep(r"""\texttt{simulation/} & Dynamic events and re-planning runner\\
\texttt{experiments/} & Three experiments producing all reported numbers\\""",
    r"""\texttt{simulation/} & Dynamic events, one-event re-planning runner, uncertain-day simulator (\texttt{day.py})\\
\texttt{rl/replan\_agent.py} & RL decision layer: when to re-plan\\
\texttt{utils/stats.py} & Wilcoxon test, Holm correction, bootstrap confidence intervals\\
\texttt{experiments/} & Experiments producing all reported numbers\\""")
rep(r"""Matplotlib~\cite{hunter2007} & All figures\\""", r"""Matplotlib~\cite{hunter2007} & All figures\\
SciPy~\cite{virtanen2020} & Wilcoxon signed-rank test\\""")
rep(r"""the optimal remaining route is computed with \eqref{eq:hk} as a reference.""",
    r"""the optimal remaining route is computed with \eqref{eq:hk} as a reference.

After mid-semester a seventh strategy, \texttt{best\_of\_all} (``try all, keep the best''), was added: it runs all strategies above and keeps the plan with the lowest remaining cost under $D_{1}$. Because the traffic does not change again after the events in this scenario, every plan's cost is known exactly when the decision is made, and \texttt{best\_of\_all} always equals the best of the six strategies for that instance.

\section{Uncertain-Day Simulator}\label{sec:day}
In the one-event scenario the future is fully known once the events happen, so no decision involves uncertainty. To create a setting in which deciding \emph{when} to re-plan is a genuine decision, a second simulator (\texttt{simulation/day.py}) models a full working day:
\begin{itemize}
  \item 1--3 traffic jams start at times $t_{s}\sim\mathcal{U}(0.05,0.6)\,L_{m}$, where $L_{m}$ is the length of the morning ACO plan. Each jam multiplies the traffic factor of roads within a radius $r\in\{0.5,1,1.5\}$\,km by $f\in\{2,3,5\}$, and \emph{clears} after a duration $\delta\sim\mathcal{U}(0.1,0.6)\,L_{m}$ that is not revealed to the vehicle. Jam centres lie on roads used by the morning plan, but not at a customer location.
  \item 1--3 new orders arrive at times $\mathcal{U}(0.05,0.6)\,L_{m}$ at random intersections.
  \item The vehicle notices every event since its previous stop when it reaches a stop. New orders are always inserted at the cheapest position \eqref{eq:insert}. If anything changed, a \emph{policy} chooses one action: \emph{keep} the stop order, re-plan with NN+2-opt, warm ACO, cold ACO (30 iterations each), or \texttt{best\_of\_all} over these.
  \item Each leg uses the fastest roads under the traffic at the moment the leg starts (navigation-style routing is always available). The score is the total driving time $D_{\mathrm{total}}$; waiting at the depot for a late order is not counted.
\end{itemize}
All events are drawn from the instance seed and are identical for every policy, so policies are compared on exactly the same day. The simulator was checked in three controlled settings (15 stops, 8 days each): when jams never clear, re-planning reduced driving time by about 3 minutes; with new orders only, re-planning and keeping were about equal; with clearing jams, the outcome depended on the day.

\section{Learning When to Re-plan}\label{sec:learn}
\subsection{Decision Model}
The RL agent is a decision layer above ACO. At each stop where something changed, it chooses between \emph{keep} and \emph{re-plan} (re-plan means \texttt{best\_of\_all}). Its state consists of three observable features, each in three bins:
\begin{enumerate}
  \item stops left as a share of today's stops: few ($\le 1/3$), some ($\le 2/3$), many;
  \item the promise of a quick re-plan, $g = \big(C(\pi_{\mathrm{keep}}) - C(\pi_{\mathrm{2opt}})\big)/C(\pi_{\mathrm{keep}})$ under the current traffic: none ($g\le0$), small ($g\le2\%$), big;
  \item the age of the newest active jam: no jam, new ($\le 0.1\,L_{m}$), old.
\end{enumerate}
This gives 27 states \emph{independently of the number of stops}, compared with $(n+1)2^{n}$ in \eqref{eq:states}, so a table remains sufficient at any city size.

\subsection{Attempt 1: Q-learning on Whole Days}
Q-learning \eqref{eq:qupdate} with $\gamma=1$ and $\alpha_{Q}=0.1$ was trained on 150 practice days (15 stops), each played four times, with $\varepsilon$ decreasing linearly from 1 to 0.05. The reward between consecutive decisions $k$ and $k+1$ is the negative driving time between them, scaled by the morning plan length:
\begin{equation}\label{eq:dayreward}
r_{k} = -100\,\frac{D_{k+1}-D_{k}}{L_{m}} .
\end{equation}

\subsection{Attempt 2: Replay Practice (Rollout)}
Following the rollout idea~\cite{bertsekas1997}, each practice day is first played with \texttt{best\_of\_all} at every decision, giving $D_{\mathrm{total}}^{\mathrm{all}}$. The same day is then replayed once per decision $k$ with \emph{keep} at decision $k$ only, giving $D_{\mathrm{total}}^{(k)}$. Because the simulator is deterministic, both runs share the city, the events and every other decision, and the advantage
\begin{equation}\label{eq:advantage}
A_{k} = D_{\mathrm{total}}^{(k)} - D_{\mathrm{total}}^{\mathrm{all}}
\end{equation}
measures exactly what re-planning at decision $k$ was worth ($A_{k}>0$: re-planning helped). For every state $s$, the learned rule re-plans if and only if the mean advantage over the practice decisions in $s$ is non-negative; states never seen in practice default to re-planning.

\section{Statistical Evaluation}\label{sec:stats}
All methods are evaluated on the same seeded instances, so each comparison of a method $X$ with a method $Y$ uses the paired differences $\Delta_{i} = C_{Y,i} - C_{X,i}$ (positive: $X$ is faster on instance $i$). Differences below $10^{-6}$ minutes are treated as ties. The two-sided Wilcoxon signed-rank test~\cite{wilcoxon1945} is applied to the non-zero differences. Within each experiment, the $m$ p-values are adjusted with the Holm procedure~\cite{holm1979}: with $p_{(1)}\le\dots\le p_{(m)}$,
\begin{equation}\label{eq:holm}
p^{\mathrm{Holm}}_{(i)} = \max_{j\le i}\ \min\!\big(1,\,(m-j+1)\,p_{(j)}\big),
\end{equation}
and a difference is called significant if $p^{\mathrm{Holm}}<0.05$. A 95\% bootstrap confidence interval~\cite{efron1993} of the mean difference is computed from 10{,}000 resamples of the instances. Each interval refers to one comparison on its own, so an interval that excludes zero can still belong to a non-significant comparison after correction.""")

rep(r"""Three experiments were conducted. All use seeds $0$--$9$ (ten cities per setting) unless stated otherwise, and every reported number is produced by a script and saved to a CSV file.""",
    r"""Six experiments were conducted, and every reported number is produced by a script and saved to a CSV file. At mid-semester, Experiments 1 and 3 used seeds $0$--$9$; for this report they were repeated with seeds $0$--$49$ (50 cities per setting), and the 50-city results are reported.""")
rep(r"""  \item \textbf{Experiment 3 (dynamic):} the six re-planning strategies on 15-stop cities (events after 5 stops) and 25-stop cities on a $10\times10$ grid (events after 8 stops).""",
    r"""  \item \textbf{Experiment 3 (dynamic, one event):} the six re-planning strategies and \texttt{best\_of\_all} on 15-stop cities (events after 5 stops) and 25-stop cities on a $10\times10$ grid (events after 8 stops).
  \item \textbf{Perfect-judge check:} 50 further scenarios per size (seeds 100--149) with randomly varied jam strength ($\times1.5$, 3 or 5), radius (0.5, 1 or 2\,km) and timing, to measure how much a perfect per-instance choice of strategy could gain.
  \item \textbf{Experiment 4 (uncertain day):} five simple policies (never re-plan; always NN+2-opt, warm ACO or cold ACO; \texttt{best\_of\_all} at every change) on 30 days per size (seeds 200--229).
  \item \textbf{Experiments 5--6 (when to re-plan):} the two learning attempts of Section~\ref{sec:learn}, trained on 150 fifteen-stop practice days (seeds 1000--1149) and tested on the 30 unseen days of Experiment~4 at 15 \emph{and} 25 stops, together with a hand-written rule that re-plans only when the promise $g$ is big.""")
rep(r"""Evaluation & 10 seeds per setting; mean $\pm$ standard deviation; per-seed wins/ties/losses\\""",
    r"""Uncertain day & 1--3 jams ($f\in\{2,3,5\}$, $r\in\{0.5,1,1.5\}$ km, duration $\mathcal{U}(0.1,0.6)L_{m}$); 1--3 orders; events in $\mathcal{U}(0.05,0.6)L_{m}$\\
Re-plan agent & 27 states, 2 actions; attempt 1: $\alpha_{Q}=0.1$, 600 practice days; attempt 2: replay of 150 days (702 decisions)\\
Evaluation & 50 cities (static, one-event), 30 days (uncertain day); Wilcoxon signed-rank, Holm, 95\% bootstrap CI\\""")
rep(r"""The system is implemented in Python~3.12 on macOS (Apple Silicon); no GPU is required, and the tools are listed in \tabref{tab:tools}. Eight automated tests verify""",
    r"""The system is implemented in Python~3.12 and runs on macOS and Windows laptops; no GPU is required, and the tools are listed in \tabref{tab:tools}. Twelve automated tests verify the uncertain-day simulator, the RL decision layer's reward bookkeeping and the statistics helpers, in addition to the eight original tests, which verify""")

# ------------------------------------------------------------------ chapter 4
rep(r"""All results in this chapter are obtained from the implementation on \emph{simulated} data and are reproducible with fixed seeds. Results for Q-learning and for dynamic re-planning are \emph{preliminary}.""",
    r"""All results in this chapter are obtained from the implementation on \emph{simulated} data and are reproducible with fixed seeds. Static and one-event results use 50 cities per setting (the mid-semester report used 10); a difference is described as significant only if it passed the test of Section~\ref{sec:stats}.""")
rep(r"""\tabref{tab:static8} and \tabref{tab:static20} summarise results over ten cities.""",
    r"""\tabref{tab:static8} and \tabref{tab:static20} summarise results over 50 cities.""")
rep(r"""\caption{Static routing, 8 stops, 10 cities (optimum from Held--Karp)}\label{tab:static8}""",
    r"""\caption{Static routing, 8 stops, 50 cities (optimum from Held--Karp)}\label{tab:static8}""")
rep(r"""Nearest-Neighbour & $66.68\pm7.37$ & 9.43\% & 28.09\% & --\\
NN + 2-opt & $62.20\pm8.00$ & 1.65\% & 6.45\% & --\\
ACO & $61.21\pm7.65$ & 0.07\% & 0.66\% & 8/10\\
ACO + 2-opt & $61.18\pm7.71$ & 0.00\% & 0.00\% & 10/10\\
Q-learning (20k episodes) & $61.18\pm7.71$ & 0.00\% & 0.00\% & 10/10\\""",
    r"""Nearest-Neighbour & $69.67\pm9.44$ & 7.07\% & 28.09\% & 11/50\\
NN + 2-opt & $65.81\pm8.75$ & 0.99\% & 7.35\% & 38/50\\
ACO & $65.34\pm8.65$ & 0.26\% & 5.01\% & 44/50\\
ACO + 2-opt & $65.33\pm8.66$ & 0.24\% & 5.01\% & 47/50\\
Q-learning (20k episodes) & $65.16\pm8.49$ & 0.00\% & 0.00\% & 50/50\\""")
rep(r"""\caption{Static routing, 20 stops, 10 cities}\label{tab:static20}""",
    r"""\caption{Static routing, 20 stops, 50 cities}\label{tab:static20}""")
rep(r"""Nearest-Neighbour & $109.66\pm14.63$\\
NN + 2-opt & $98.16\pm9.24$\\
ACO & $95.87\pm8.53$\\
ACO + 2-opt & $95.08\pm7.56$\\""",
    r"""Nearest-Neighbour & $109.07\pm12.79$\\
NN + 2-opt & $99.09\pm8.65$\\
ACO & $96.61\pm7.96$\\
ACO + 2-opt & $95.97\pm7.67$\\""")
rep(r"""On 20 stops, ACO reduced the mean route time by 12.6\% relative to NN and by 2.3\% relative to NN+2-opt. City by city, ACO was better than NN+2-opt in 6 cases, equal in 2 and worse in 2; ACO is therefore better on average but not uniformly. \figref{fig:gap} visualises the optimality gaps for 8 stops and \figref{fig:cost20} the mean route times for 20 stops.""",
    r"""On 20 stops, ACO reduced the mean route time by 11.4\% relative to NN and by 2.5\% relative to NN+2-opt. City by city, ACO was better than NN+2-opt in 30 cases, equal in 6 and worse in 14; both differences are statistically significant (Section~\ref{sec:statres}). On 8 stops, ACO, NN+2-opt and Q-learning are all within 1\% of the optimum, and their differences are not significant. \figref{fig:gap} visualises the optimality gaps for 8 stops and \figref{fig:cost20} the mean route times for 20 stops.""")
rep(r"""\includegraphics[width=0.72\linewidth]{05_static_gap_small.png}
\caption{Average gap to the optimum, 8 stops, 10 cities}""",
    r"""\includegraphics[width=0.72\linewidth]{05_static_gap_small_50.png}
\caption{Average gap to the optimum, 8 stops, 50 cities}""")
rep(r"""\includegraphics[width=0.72\linewidth]{06_static_cost_medium.png}
\caption{Mean route time with standard deviation, 20 stops, 10 cities}""",
    r"""\includegraphics[width=0.72\linewidth]{06_static_cost_medium_50.png}
\caption{Mean route time with standard deviation, 20 stops, 50 cities}""")
rep(r"""It is consequently not used in the dynamic experiments at this stage.""",
    r"""It is consequently not used as a route planner in the dynamic experiments. In the 50-city static experiment it found the optimum on all 50 eight-stop cities.""")
rep(r"""\caption{Dynamic scenario, 15 stops, 10 cities (mean optimum 99.20 min)}\label{tab:dyn15}""",
    r"""\caption{One-event scenario, 15 stops, 50 cities (mean optimum 99.27 min)}\label{tab:dyn15}""")
rep(r"""no\_replan & $105.33\pm16.67$ & 0 & 2/10 & --\\
reroute\_roads\_only & $101.33\pm18.55$ & $4.01\pm4.29$ & 6/10 & 0/10\\
nn\_2opt & $99.76\pm18.69$ & $5.57\pm5.68$ & 8/10 & 0/10\\
aco\_cold\_30 & $100.02\pm19.93$ & $5.31\pm7.34$ & 6/10 & 2/10\\
aco\_warm\_30 & $99.72\pm18.86$ & $5.61\pm6.28$ & 7/10 & 1/10\\
aco\_cold\_100 & $100.02\pm19.93$ & $5.31\pm7.34$ & 6/10 & 2/10\\""",
    r"""no\_replan & $104.27\pm11.99$ & 0 & 11/50 & --\\
reroute\_roads\_only & $100.69\pm12.59$ & $3.58\pm3.75$ & 31/50 & 0/50\\
nn\_2opt & $100.28\pm13.07$ & $3.98\pm5.26$ & 35/50 & 6/50\\
aco\_cold\_30 & $100.16\pm12.91$ & $4.10\pm5.13$ & 32/50 & 6/50\\
aco\_warm\_30 & $99.83\pm12.59$ & $4.43\pm4.77$ & 38/50 & 3/50\\
aco\_cold\_100 & $100.16\pm12.91$ & $4.10\pm5.13$ & 32/50 & 6/50\\
\midrule
best\_of\_all & $99.39\pm12.53$ & $4.88\pm4.82$ & 50/50 & 0/50\\""")
rep(r"""\caption{Dynamic scenario, 25 stops, 10 cities}\label{tab:dyn25}""",
    r"""\caption{One-event scenario, 25 stops, 50 cities}\label{tab:dyn25}""")
rep(r"""no\_replan & $155.56\pm25.95$ & 0 & 3/10 & --\\
reroute\_roads\_only & $151.25\pm24.91$ & $4.31\pm4.34$ & 7/10 & 0/10\\
nn\_2opt & $153.47\pm25.44$ & $2.08\pm8.15$ & 4/10 & 4/10\\
aco\_cold\_30 & $152.88\pm28.73$ & $2.68\pm6.88$ & 4/10 & 3/10\\
aco\_warm\_30 & $150.86\pm25.28$ & $4.70\pm5.06$ & 7/10 & 1/10\\
aco\_cold\_100 & $152.83\pm28.72$ & $2.73\pm6.86$ & 4/10 & 3/10\\""",
    r"""no\_replan & $152.10\pm15.69$ & 0 & 13/50 & --\\
reroute\_roads\_only & $149.51\pm15.35$ & $2.59\pm3.32$ & 25/50 & 0/50\\
nn\_2opt & $151.07\pm16.69$ & $1.03\pm6.68$ & 21/50 & 19/50\\
aco\_cold\_30 & $149.63\pm17.49$ & $2.47\pm5.65$ & 25/50 & 12/50\\
aco\_warm\_30 & $148.59\pm16.05$ & $3.50\pm4.71$ & 30/50 & 5/50\\
aco\_cold\_100 & $149.55\pm17.47$ & $2.54\pm5.65$ & 26/50 & 12/50\\
\midrule
best\_of\_all & $147.81\pm15.45$ & $4.29\pm4.17$ & 50/50 & 0/50\\""")
rep(r"""\includegraphics[width=0.72\linewidth]{09_dynamic_saved_15.png}
\caption{Time saved relative to no re-planning, 15 stops, 10 cities}""",
    r"""\includegraphics[width=0.72\linewidth]{09_dynamic_saved_15_50.png}
\caption{Time saved relative to no re-planning, 15 stops, 50 cities}""")
rep(r"""\includegraphics[width=0.72\linewidth]{10_dynamic_saved_25.png}
\caption{Time saved relative to no re-planning, 25 stops, 10 cities}""",
    r"""\includegraphics[width=0.72\linewidth]{10_dynamic_saved_25_50.png}
\caption{Time saved relative to no re-planning, 25 stops, 50 cities}""")

o0 = src.index(r"""\begin{enumerate}
  \item \textbf{Adaptation reduces total time on average.}""")
o1 = src.index(r"""\subsection{Possible Beneficiaries}""")
src = src[:o0] + r"""\begin{enumerate}
  \item \textbf{Adaptation reduces total time.} At 15 stops every strategy saved significant time relative to \texttt{no\_replan} (3.58--4.43 minutes). At 25 stops, road re-routing, cold ACO and warm ACO did (2.47--3.50 minutes), while NN+2-opt did not.
  \item \textbf{Road-level re-routing never hurt} (worse than no re-planning in 0/50 cities in both settings).
  \item \textbf{Re-planning from scratch can be counter-productive.} At 25 stops, NN+2-opt and cold ACO were worse than not re-planning in 19/50 and 12/50 cities, because they discard a high-quality morning plan; warm ACO was worse in 5/50.
  \item \textbf{The warm-start advantage is not significant.} Warm ACO had the best mean among the six strategies, but compared with cold ACO it saved only 0.33 and 1.04 minutes, gave the identical route in 34/50 and 21/50 cities, and the difference is not significant after correction ($p_{\mathrm{Holm}}=0.48$ and $0.15$). The mid-semester observation is therefore revised: warm-starting never hurt on average, but its benefit is small and not established. At 25 stops, warm ACO was significantly better than NN+2-opt (2.48 minutes, $p_{\mathrm{Holm}}=0.002$).
  \item Cold ACO with 100 iterations gave the same result as with 30 iterations, indicating early convergence.
  \item \textbf{\texttt{best\_of\_all} is always the best strategy here}, by construction: after the events nothing changes, so the cost of every plan is known when deciding.
\end{enumerate}

\subsection{Is There Anything to Learn? The Perfect-Judge Check}
Before building the hybrid, the maximum gain of any strategy-selection method was measured. A \emph{perfect judge} picks, for each scenario, the strategy that turned out best. Over 50 scenarios per size with randomly varied events (\tabref{tab:oracle}), the perfect judge was 0.96 minutes (15 stops) and 1.71 minutes (25 stops) better than always using warm ACO, so selection has value. However, \texttt{best\_of\_all} achieves exactly the perfect judge in this setting, without any learning, because every plan's cost is known at decision time. A learned strategy-selector could at best tie with it. This finding redirected Stage~6 to a setting with an uncertain future (Section~\ref{sec:day}). With varied events, warm ACO was also no longer the best single strategy at 25 stops (road re-routing was 0.60 minutes better on average).

\begin{table}[!htbp]
\centering
\caption{Perfect-judge check: mean total time (min), 50 scenarios per size with varied events}\label{tab:oracle}
\small
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{@{}lcc@{}}
\toprule
\textbf{Strategy} & \textbf{15 stops} & \textbf{25 stops}\\
\midrule
no\_replan & 108.70 & 164.21\\
Best single strategy & 105.75 (warm ACO) & 161.81 (re-route roads)\\
Always warm ACO & 105.75 & 162.41\\
Perfect judge = \texttt{best\_of\_all} & \textbf{104.80} & \textbf{160.70}\\
\bottomrule
\end{tabular}
\end{table}

\subsection{The Uncertain Day}
\tabref{tab:day} and \figref{fig:day} compare the simple policies on 30 uncertain days per size. Always re-planning with one fixed method was about equal to never re-planning on average, and was worse than never re-planning on 7--15 of 30 days: because jams clear, a re-plan around a jam is a bet that can lose. \texttt{best\_of\_all} at every change was the only policy with a significant saving (2.21 and 1.96 minutes per day, $p_{\mathrm{Holm}}=0.009$ and $<0.001$) and was worse than never re-planning on only 2 and 1 days. Choosing the best of these five policies for each day in hindsight would improve on \texttt{best\_of\_all} by 1.11 and 1.93 minutes, which is the room available to a learned decision layer. A first run on only 8 days had suggested that re-planning hurts on such days; with 30 days this did not hold, which illustrates why the larger, statistically tested evaluation was needed.

\begin{table}[!htbp]
\centering
\caption{Uncertain day, 30 days per size: driving time (min) and days worse than never re-planning}\label{tab:day}
\small
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{@{}lcccc@{}}
\toprule
& \multicolumn{2}{c}{\textbf{15 stops}} & \multicolumn{2}{c}{\textbf{25 stops}}\\
\textbf{Policy} & \textbf{Driving} & \textbf{Worse days} & \textbf{Driving} & \textbf{Worse days}\\
\midrule
Never re-plan & $102.49\pm18.70$ & -- & $154.30\pm18.20$ & --\\
Always NN+2-opt & $102.42\pm17.67$ & 7/30 & $157.68\pm23.11$ & 15/30\\
Always warm ACO & $101.47\pm16.89$ & 8/30 & $154.22\pm16.22$ & 10/30\\
Always cold ACO & $101.59\pm17.62$ & 9/30 & $153.76\pm15.68$ & 11/30\\
\texttt{best\_of\_all} at every change & $\mathbf{100.29\pm18.35}$ & 2/30 & $\mathbf{152.34\pm18.46}$ & 1/30\\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=\linewidth]{12_day_strategies.png}
\caption{Uncertain day: minutes saved per day relative to never re-planning, with 95\% confidence intervals}\label{fig:day}
\end{figure}

\subsection{Learning When to Re-plan}
\textbf{Attempt 1 (Q-learning on whole days) failed.} On the 30 unseen days it drove 101.14 and 153.30 minutes, 0.85 and 0.96 minutes \emph{more} than \texttt{best\_of\_all}, did not improve during training, and learned an inconsistent table. The cause is the signal-to-noise ratio: the driving time of two different days differs by 20--30 minutes because of the city and the events, while the decision changes a day by about one minute, so 600 practice days were too few to separate the two.

\textbf{Attempt 2 (replay practice) removed the noise.} Over 702 decisions from 150 practice days, re-planning made no difference in 639 (91\%), helped in 43 (6\%) and hurt in 20 (3\%), with a mean advantage of $+0.02$ minutes per decision (\figref{fig:replay}). Re-planning made no difference in most cases because \texttt{best\_of\_all} often keeps the current order or finds an equivalent one. The learned rule re-plans in 17 of the 24 situations seen in practice and keeps the plan in 7; the 3 situations never seen default to re-planning. Five of the 7 keep-situations have a \emph{newly started} jam (for example 6 of 12 re-plans hurt with some stops left, a small promise and a new jam), which is consistent with the risk of re-planning around a jam that may clear soon; these situations contain only 5--144 decisions each, so this pattern is indicative.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.8\linewidth]{13_replay_decisions.png}
\caption{Replay practice: effect of re-planning at each of 702 decisions (same day replayed with and without re-planning)}\label{fig:replay}
\end{figure}

\tabref{tab:exam} and \figref{fig:exam} show the test on the 30 unseen days. The replay rule matched \texttt{best\_of\_all} (100.28 vs 100.29 minutes at 15 stops; 152.45 vs 152.34 at 25 stops; differences not significant) while re-planning about 3.0 instead of 4.7--4.9 times per day, i.e.\ about 40\% less computation. It was trained only on 15-stop days and performed equally at 25 stops, confirming that the 27-state representation transfers across city sizes. The hand-written rule re-planned only 0.6 times per day and lost 0.19 and 0.40 minutes (not significant).

\begin{table}[!htbp]
\centering
\caption{Deciding when to re-plan: 30 unseen days per size}\label{tab:exam}
\small
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{@{}lcccc@{}}
\toprule
& \multicolumn{2}{c}{\textbf{15 stops}} & \multicolumn{2}{c}{\textbf{25 stops}}\\
\textbf{Policy} & \textbf{Driving (min)} & \textbf{Re-plans/day} & \textbf{Driving (min)} & \textbf{Re-plans/day}\\
\midrule
Never re-plan & 102.49 & 0 & 154.30 & 0\\
\texttt{best\_of\_all} at every change & 100.29 & 4.67 & 152.34 & 4.93\\
Hand-written rule (big promise only) & 100.47 & 0.60 & 152.74 & 0.63\\
RL attempt 1 (whole days) & 101.14 & 2.13 & 153.30 & 2.07\\
RL attempt 2 (replay rule) & \textbf{100.28} & \textbf{3.00} & \textbf{152.45} & \textbf{2.93}\\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=\linewidth]{14_replan_exam.png}
\caption{Deciding when to re-plan on 30 unseen days: driving time relative to \texttt{best\_of\_all} (left) and re-plans per day (right)}\label{fig:exam}
\end{figure}

\subsection{Statistical Tests}\label{sec:statres}
\figref{fig:stats} summarises the key comparisons; the complete list of 45 tests is in \texttt{docs/STATS.md}. With the mid-semester data of ten cities, only one comparison (ACO vs NN at 20 stops) was significant after correction, which motivated the 50-city repetition. With 50 cities, the following are significant: ACO vs NN at 8 and 20 stops (4.33 and 12.45 minutes); ACO and ACO+2-opt vs NN+2-opt at 20 stops (2.48 and 3.12 minutes); re-planning vs not re-planning in the one-event scenario (all strategies at 15 stops, road re-routing, cold and warm ACO at 25 stops); warm ACO vs NN+2-opt at 25 stops; and \texttt{best\_of\_all} vs never re-planning on the uncertain day. Not significant: any difference among ACO, NN+2-opt and Q-learning at 8 stops (all near the optimum), warm vs cold ACO, warm ACO vs road re-routing, and any decision rule vs \texttt{best\_of\_all}.

\begin{figure}[!htbp]
\centering
\includegraphics[width=\linewidth]{15_statistical_tests.png}
\caption{Key comparisons: mean saving with 95\% confidence interval; filled = significant after Holm correction}\label{fig:stats}
\end{figure}

\subsection{Why Deep RL Was Not Pursued}\label{sec:nodeep}
The mid-semester plan included a Deep Q-Network~\cite{mnih2015} to overcome the state-space growth of \eqref{eq:states}. The end-semester results removed the reason for it: (i) as a route planner, RL would compete with ACO, which is already within 0.26\% of the optimum at 8 stops and significantly better than the heuristics at 20 stops, while published deep RL methods~\cite{kool2019,nazari2018} approach but do not generally beat strong classical solvers at these sizes; (ii) as a decision layer, the 27-state table works at any number of stops, as shown by the transfer from 15 to 25 stops; (iii) the replay experiment measured the available gain directly: 91\% of decisions do not matter and the learned table already matches \texttt{best\_of\_all}, so a more expressive model has little left to find. Deep RL would also need GPU training, repeated training runs to be tested statistically, and would be harder to interpret. It was therefore not implemented; this conclusion is based on measured limits, not on a Deep RL experiment.

""" + src[o1:]

# ------------------------------------------------------------------ contributions, progress, future
rep(r"""\StudentOne & Simulation environment, Dijkstra travel-time model, baselines (NN, 2-opt), exact reference, metrics\\
\StudentTwo & Ant Colony Optimization, convergence and pheromone analysis, warm-start pheromone strategy\\
\StudentThree & Q-learning formulation and implementation, training and scalability experiments\\
\StudentFour & Dynamic events, re-planning runner, experiment design, visualisation, testing and demonstration\\""",
    r"""\StudentOne & Simulation environment, Dijkstra travel-time model, baselines (NN, 2-opt), exact reference, metrics; 50-city static experiments\\
\StudentTwo & Ant Colony Optimization, convergence and pheromone analysis, warm-start pheromone strategy; \texttt{best\_of\_all} strategy and perfect-judge check\\
\StudentThree & Q-learning router; RL decision layer for re-planning (both attempts), replay learning\\
\StudentFour & Dynamic events, one-event runner and uncertain-day simulator, experiment design, statistical testing, visualisation, testing and demonstration\\""")
rep(r"""Noisy runtime measurements & Background load on the laptop & Runtimes reported as indicative only\\""",
    r"""Noisy runtime measurements & Background load on the laptop & Runtimes reported as indicative only\\
A learned strategy-selector could not beat \texttt{best\_of\_all} & Future fully known after the event & New simulator with jams that clear at unknown times\\
8-day run suggested re-planning hurts & Too few days & 30 days: did not hold; motivated statistical testing\\
RL attempt 1 lost to \texttt{best\_of\_all} & Day-to-day noise $\gg$ effect of one decision & Replay (rollout) learning on the same day\\
Almost no mid-semester claim significant & Only 10 cities & 50 cities per setting; Wilcoxon with Holm\\
Experiment stopped by low memory & Laptop memory shared with other programs & Two worker processes; per-day results saved to resume\\""")
rep(r"""6 & Hybrid ACO + RL & Pending & End semester\\
7 & Scale-up and extended experiments & Pending & End semester\\
8 & Final system and report & Pending & End semester\\""",
    r"""6 & Hybrid ACO + RL & Completed & RL decides when ACO-based re-planning runs; uncertain-day simulator\\
7 & Scale-up and extended experiments & Completed & 50 cities, statistical tests, varied events; DQN not pursued (Section~\ref{sec:nodeep})\\
8 & Final system and report & Completed & Integrated demo, final report, slides\\""")
rep(r"""\textbf{Deviations and reasons:} (i) a synthetic city was used instead of real map data, to allow controlled and reproducible dynamic events within the available time; (ii) the RL component uses tabular Q-learning rather than deep RL, because the tabular method is exact and sufficient at the current problem size, while its measured scaling limit (\tabref{tab:rlsweep}) justifies function approximation later; (iii) integration of RL with ACO was moved to the second half of the project.""",
    r"""\textbf{Deviations and reasons:} (i) a synthetic city was used instead of real map data, to allow controlled and reproducible dynamic events; (ii) the hybrid uses RL to decide \emph{when} to re-plan rather than to initialise pheromone in the Ant-Q style, because a route-level Q-table cannot be trained at 15--25 stops and the perfect-judge check showed where a decision layer can add value; (iii) Deep RL was not implemented, for the reasons in Section~\ref{sec:nodeep}; (iv) the work was completed later than the mid-semester timeline (December instead of mid-November 2026).""")

f0 = src.index(r"""\section{Scope for Future Work}""")
f1 = src.index(r"""% =====================================================================
%  CHAPTER 5: CONCLUSION""")
src = src[:f0] + r"""\section{Scope for Future Work}
\begin{itemize}
  \item \textbf{Real road networks:} OpenStreetMap data and recorded travel times instead of a synthetic grid.
  \item \textbf{Realistic constraints:} vehicle capacity, customer time windows and several vehicles, where assigning new orders to vehicles adds a further decision.
  \item \textbf{Events during a leg:} reacting to a jam in the middle of a road rather than only at stops.
  \item \textbf{Settings where timing matters more:} a cost for each re-plan (driver attention, promised arrival times) or predictable patterns such as rush hours, in which a learned decision layer has more to gain.
  \item \textbf{Deep RL for large instances:} with 100 or more stops, a trained neural policy could plan faster than ACO; this requires GPU resources.
  \item \textbf{Ant-Q-style initialisation:} using Q-values to initialise pheromone on small instances~\cite{gambardella1995}.
  \item \textbf{Parameter sensitivity:} systematic study of ACO parameters and the warm-start reset strength $\lambda$.
\end{itemize}

""" + src[f1:]

rep(r"""This report presented the mid-semester progress on adaptive route planning for dynamic delivery systems. Stages 1--5 of the eight-stage plan have been completed: a reproducible simulation environment with a Dijkstra-based travel-time model, classical baselines with an exact reference, an Ant Colony Optimization planner, a dynamic layer with traffic spikes and new orders, and a tabular Q-learning prototype.""",
    r"""This report presented the complete project on adaptive route planning for dynamic delivery systems. All eight stages were completed: a reproducible simulation environment with a Dijkstra-based travel-time model, classical baselines with an exact reference, an Ant Colony Optimization planner, a tabular Q-learning router, a one-event dynamic layer, an uncertain-day simulator, an RL decision layer that decides when ACO-based re-planning is run, and a statistical evaluation of every claim on 50 instances per setting.""")
c0 = src.index(r"""The key achievements are: (i) ACO obtained near-optimal routes""")
c1 = src.index(r"""% =====================================================================
%  REFERENCES""")
src = src[:c0] + r"""The key findings are: (i) ACO produced the best routes, significantly better than Nearest-Neighbour (12.45 minutes at 20 stops) and than Nearest-Neighbour with 2-opt (2.48 minutes); (ii) Q-learning found optimal routes on all 50 eight-stop cities, but its state space makes it unusable as a route planner at realistic sizes; (iii) re-planning after a traffic jam and a new order saved a significant 2.5--4.4 minutes per round, while the advantage of warm-starting ACO with old pheromone, suggested at mid-semester, was not significant; (iv) when the future is uncertain, re-planning with one fixed method is a gamble, and trying all methods and keeping the fastest plan is the reliable choice; (v) RL is most useful not as a route planner but as a decision layer about when to re-plan: learned by replaying the same day with and without re-planning, it matched the best strategy with about 40\% fewer re-plans, and the replay showed that 91\% of re-planning decisions do not change the outcome, which explains why the gain is in computation rather than driving time.

The main lessons were methodological: comparing every method with an exact reference exposed a mistuned learning rate; measuring the maximum possible gain before building the hybrid showed that a learned selector would have been pointless in the one-event setting; comparing decisions on the same replayed day removed the noise that defeated the first RL attempt; and ten instances were too few to support most mid-semester claims. The limitations are the synthetic city, a single vehicle without capacity or time windows, event detection only at stops, and gains of a few minutes per round, which are small for one vehicle but relevant for a fleet. Future work should move to real road networks, multiple vehicles with constraints, and settings in which the timing of re-planning has a cost.

""" + src[c1:]

# ------------------------------------------------------------------ references (kept in order of first citation)
rep(r"""\bibitem{hagberg2008}""", r"""\bibitem{bertsekas1997} D. P. Bertsekas, J. N. Tsitsiklis, and C. Wu, ``Rollout algorithms for combinatorial optimization,'' \emph{Journal of Heuristics}, vol. 3, no. 3, pp. 245--262, 1997.

\bibitem{bertsekas2019} D. P. Bertsekas, \emph{Reinforcement Learning and Optimal Control}. Belmont, MA, USA: Athena Scientific, 2019.

\bibitem{demsar2006} J. Dem\v{s}ar, ``Statistical comparisons of classifiers over multiple data sets,'' \emph{Journal of Machine Learning Research}, vol. 7, pp. 1--30, 2006.

\bibitem{wilcoxon1945} F. Wilcoxon, ``Individual comparisons by ranking methods,'' \emph{Biometrics Bulletin}, vol. 1, no. 6, pp. 80--83, 1945.

\bibitem{holm1979} S. Holm, ``A simple sequentially rejective multiple test procedure,'' \emph{Scandinavian Journal of Statistics}, vol. 6, no. 2, pp. 65--70, 1979.

\bibitem{efron1993} B. Efron and R. J. Tibshirani, \emph{An Introduction to the Bootstrap}. New York, NY, USA: Chapman \& Hall, 1993.

\bibitem{hagberg2008}""")
rep(r"""\bibitem{wilcoxon1945} F. Wilcoxon, ``Individual comparisons by ranking methods,'' \emph{Biometrics Bulletin}, vol. 1, no. 6, pp. 80--83, 1945.

\end{thebibliography}""", r"""\bibitem{virtanen2020} P. Virtanen \emph{et al.}, ``SciPy 1.0: Fundamental algorithms for scientific computing in Python,'' \emph{Nature Methods}, vol. 17, pp. 261--272, 2020.

\end{thebibliography}""")

# ------------------------------------------------------------------ appendices
rep(r"""python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # numpy, pandas, networkx, ...
python -m pytest -q               # 8 automated tests
python demo.py                    # live demo (about 2 s)
python main.py                    # all experiments (about 5 min)
\end{verbatim}
\end{small}
Results are written to \texttt{results/*.csv} and figures to \texttt{results/figures/}. Re-running \texttt{main.py} reproduces identical route costs; only runtimes vary.""",
    r"""python3.12 -m venv .venv          # Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt   # numpy, pandas, networkx, scipy, ...
python -m pytest -q               # 12 automated tests
python demo.py                    # live demo (30-60 s)
python main.py                    # mid-semester experiments (10 cities)
python -m experiments.run_static 50
python -m experiments.run_dynamic 50
python -m experiments.oracle_check
python -m experiments.run_day
python -m experiments.run_replan_rl
python -m experiments.run_replan_rollout 2
python -m experiments.run_stats
python -m experiments.make_endsem_figures
\end{verbatim}
\end{small}
Results are written to \texttt{results/*.csv} and figures to \texttt{results/figures/}. Re-running reproduces identical route costs; only runtimes vary. The learning experiments take 10--30 minutes each on a four-core laptop.""")
rep(r"""  (true optimum, reference)   97.2 m
\end{verbatim}
\end{small}""", r"""  (true optimum, reference)   97.2 m
STEP 7 - (end-sem) A full uncertain day
  Morning plan (ACO): 80.0 min.
    minute   6.9: traffic jam, roads x3 slower within 1.5 km
                  (clears at minute 38.3)
    minute  14.3: new order
    minute  21.2: new order
    minute  29.1: traffic jam, x2 within 1 km (clears at 65.0)
    minute  40.4: traffic jam, x2 within 0.5 km (clears at 85.3)
STEP 8 - Same day, three ways of deciding WHEN to re-plan
  policy                            driving   saved
  Never re-plan                      84.6 m   0.0 m
  Try all, keep the best             97.2 m -12.6 m
  Learned rule (replay practice)     84.6 m   0.0 m
\end{verbatim}
\end{small}
On this particular day, re-planning around jams that soon cleared cost 12.6 minutes; over 30 days, \texttt{best\_of\_all} saves about 2 minutes per day on average (\tabref{tab:day}).""")

out = HERE / "End_Sem_Report.tex"
out.write_text(src, encoding="utf-8")
print("wrote", out)

# Overleaf zip: the .tex, the logo and only the figures the report uses, in one folder
import re
zpath = HERE.parent / "End_Sem_Report_Overleaf.zip"
used = sorted(set(re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", src)) - {"nsut_logo.png"})
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(out, "End_Sem_Report/End_Sem_Report.tex")
    z.write(HERE / "nsut_logo.png", "End_Sem_Report/nsut_logo.png")
    for name in used:
        z.write(HERE / "figures" / name, f"End_Sem_Report/figures/{name}")
print("wrote", zpath, "with", len(used), "figures")
