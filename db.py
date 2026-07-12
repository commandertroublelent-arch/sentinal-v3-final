__pycache__/
*.pyc
.venv/
venv/
.env
.DS_Store

# Raw dataset is ~150MB — train locally/Colab, don't commit it.
# The trained models/*.pkl and models/metrics.json ARE committed
# on purpose so Render has them at deploy time.
creditcard.csv
