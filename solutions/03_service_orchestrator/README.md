# 03 Service Orchestrator

把 Supervisor 包成一个本地可调用的 HTTP service。

## 运行 demo
```bash
python solutions/03_service_orchestrator/run_demo.py
```

## 启动服务
```bash
python solutions/03_service_orchestrator/server.py
```

然后请求：
```bash
curl -X POST http://127.0.0.1:8765/jobs \
  -H 'Content-Type: application/json' \
  -d '{"title":"demo","objective":"show local service orchestration","mode":"mock"}'
```
