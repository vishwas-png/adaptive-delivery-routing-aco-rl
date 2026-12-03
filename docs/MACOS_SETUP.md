# Setup: macOS (tested), with notes for Windows and Linux

## Can this project run on macOS?
Yes. It was built and tested entirely on a MacBook with Apple Silicon (arm64), macOS 26.6, and Python 3.12.13.
Everything is plain Python on the CPU. **No GPU, no CUDA and no cloud** are needed, and the full set of experiments takes about 5 minutes.

## macOS steps
```bash
# 1. Do NOT use the Python that ships with macOS (/usr/bin/python3 is 3.9, too old).
#    Install uv (a fast Python/venv manager), or install Python 3.12 from python.org or Homebrew.
brew install uv                      # or: curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Create the virtual environment inside the project folder
cd BTP
uv venv --python 3.12 .venv
source .venv/bin/activate            # do this in every new terminal

# 3. Install the libraries (exact versions we used)
uv pip install -r requirements.txt

# 4. Check
python --version                     # Python 3.12.x
python -m pytest -q                  # 8 passed
python demo.py
```
VS Code: open the folder, press Cmd+Shift+P, choose "Python: Select Interpreter", and pick `.venv/bin/python`.

## Windows teammates
```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python demo.py
```
The code uses `pathlib` for file paths and saves figures to files (no GUI windows), so it behaves the same on every operating system.

## Library list (and why each one is there)
| Library | Why | Do we need to learn all of it? |
|---|---|---|
| numpy | matrices (travel times, pheromone, Q-table), random numbers | No. Only arrays, indexing and `random.default_rng`. |
| networkx | road graph and Dijkstra | No. Only `Graph`, `grid_2d_graph` and `single_source_dijkstra`. |
| pandas | results tables (CSV, mean/std) | No. Only `DataFrame`, `groupby` and `to_csv`. |
| matplotlib | figures | No. Only `plot`, `bar`, `imshow` and `savefig`. |
| pytest | sanity tests | No. Only `assert` inside `test_*` functions. |

Not used, on purpose: PyTorch/TensorFlow (no neural networks before mid-sem), scikit-learn (no supervised learning), Gymnasium (our environment is small enough to write directly), and any cloud service.
