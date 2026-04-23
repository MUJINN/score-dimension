lsof -ti:8080 | xargs kill -9
nohup uvicorn app.main:app --host 0.0.0.0 --port 8080 --workers 4 > uvicorn_8080.log 2>&1 &