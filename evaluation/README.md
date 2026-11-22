# signal_eval

Python module for the Signal Evaluation Workbench (CISC 594): historical replay of the dashboard's
rule-based signals, and walk-forward evaluation of ML signal models
(logistic regression, LightGBM, LSTM) against them.

```sh
cd evaluation
/opt/homebrew/bin/python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt        # Version 2: requirements-ml.txt
python -m signal_eval.data BTCUSDT 2024-01   # download + quality report
python -m pytest -q
```
