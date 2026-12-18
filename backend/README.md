# Backend

## Local development

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API health check is available at `GET /health`.
