services:
  - type: web
    name: sentinel-fraud-detection
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app --bind 0.0.0.0:$PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      # V3 (optional — sensible defaults apply if unset):
      # - key: DEFAULT_RISK_THRESHOLD
      #   value: "0.5"
      # - key: MAX_BATCH_ROWS
      #   value: "5000"
      # - key: RATELIMIT_STORAGE_URI   # set to a Redis URL once you scale past 1 instance
      #   value: "memory://"
