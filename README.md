# NetPulse Monitor

Lightweight containerized service monitor that checks **HTTP/HTTPS**, **DNS**, and **TCP** endpoints, exposes **Prometheus** metrics, visualizes health in **Grafana**, and includes **Kubernetes** manifests, **GitHub Actions CI**, and **Bash/PowerShell** troubleshooting scripts.

## Architecture

```text
+------------------+       scrape /metrics       +------------+       query       +---------+
|  netpulse (Py)   | <-------------------------- | Prometheus | <---------------- | Grafana |
|  HTTP/DNS/TCP    |                             |  (:9090)   |                   | (:3000) |
+--------+---------+                             +------------+                   +---------+
         |
         | structured logs
         v
  logs/monitor.log  --->  scripts/analyze_logs.sh
```

## Features

- **Multi-Protocol Probing (Python):** Monitors HTTP/HTTPS status & latency, DNS resolution, and TCP port reachability from `config/targets.json`.
- **Observability Stack:** Exposes `/metrics` and `/health` endpoints, scraped by Prometheus and pre-wired to a provisioned Grafana dashboard.
- **Container & Kubernetes Ready:** Non-root `Dockerfile` with healthcheck, `docker-compose.yml` for one-command local launch, and `k8s/` manifests (ConfigMap, Deployment with probes & resource limits, ClusterIP Service).
- **CI/CD Pipeline:** GitHub Actions workflow runs `flake8`, `pytest`, Bash syntax checks, and Docker image builds on every push and PR.
- **Cross-Platform Ops Scripts:** Bash log triage utility (`scripts/analyze_logs.sh`) and PowerShell live endpoint diagnostic script (`scripts/check_endpoints.ps1`).
- **Runbook Documentation:** Incident triage guide in `docs/RUNBOOK.md`.

## Quick Start (Docker Compose)

```bash
git clone https://github.com/justem1l/netpulse-monitor.git
cd netpulse-monitor
docker compose up -d --build
```

Once running:
- **App Health:** `http://localhost:8000/health`
- **Prometheus Metrics:** `http://localhost:8000/metrics`
- **Prometheus UI:** `http://localhost:9090`
- **Grafana Dashboard:** `http://localhost:3000` (default login: `admin` / `admin`)

## Deploying to Kubernetes (Minikube / Kind / k3s)

```bash
docker build -t netpulse-monitor:latest .
kubectl apply -f k8s/
kubectl get pods -l app=netpulse
kubectl port-forward svc/netpulse-svc 8000:8000
```

## Operations & Troubleshooting Scripts

**Analyze structured logs (Linux/Bash):**
```bash
chmod +x scripts/analyze_logs.sh
./scripts/analyze_logs.sh logs/monitor.log
```

**Run ad-hoc endpoint diagnostics (Windows/PowerShell):**
```powershell
.\scripts\check_endpoints.ps1 -ConfigPath config/targets.json
```

## Running Tests Locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
flake8 app tests --max-line-length=100
pytest -v
```

## Project Structure

```text
netpulse-monitor/
├── .github/workflows/ci.yml        # GitHub Actions CI pipeline
├── app/monitor.py                  # Core HTTP/DNS/TCP monitor & /metrics server
├── config/targets.json             # Monitored endpoint definitions
├── docs/RUNBOOK.md                 # Incident troubleshooting runbook
├── k8s/                            # Kubernetes ConfigMap, Deployment, Service
├── monitoring/                     # Prometheus config & auto-provisioned Grafana dashboard
├── scripts/
│   ├── analyze_logs.sh             # Bash log parser and failure summary
│   └── check_endpoints.ps1         # PowerShell TCP/DNS/HTTP diagnostic script
├── tests/test_monitor.py           # Pytest unit test suite
├── Dockerfile
└── docker-compose.yml
```
