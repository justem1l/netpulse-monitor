# NetPulse Troubleshooting Runbook

Quick reference for diagnosing common network, container, and monitoring issues.

## 1. Target Shows `status=DOWN` (DNS Check)
1. Verify DNS resolution inside the container:
   ```bash
   docker exec netpulse python -c "import socket; print(socket.gethostbyname('google.com'))"
   ```
2. Check `/etc/resolv.conf` inside the container or host DNS settings.
3. Confirm outbound UDP/TCP port 53 is not blocked by firewall rules.

## 2. Target Shows `status=DOWN` (TCP Check)
1. Test connectivity manually from Linux or Windows:
   ```bash
   nc -zv 1.1.1.1 53
   ```
   ```powershell
   Test-NetConnection -ComputerName 1.1.1.1 -Port 53
   ```
2. Check routing tables (`ip route`) and security group / firewall rules.

## 3. Target Shows `status=DOWN` (HTTP/HTTPS Check)
1. Inspect status code and TLS handshake:
   ```bash
   curl -Iv https://github.com
   ```
2. Check if a corporate proxy or SSL certificate issue is causing timeouts.

## 4. Prometheus Target Marked Down
1. Open Prometheus Targets UI at `http://localhost:9090/targets`.
2. Confirm the `netpulse` container is healthy:
   ```bash
   docker ps
   curl -s http://localhost:8000/health
   curl -s http://localhost:8000/metrics | head -n 20
   ```
3. Verify both containers share the same Docker network (`docker network inspect netpulse-monitor_monitoring`).

## 5. Kubernetes Pod Fails to Start (`CrashLoopBackOff`)
1. Inspect events and container logs:
   ```bash
   kubectl describe pod -l app=netpulse
   kubectl logs -l app=netpulse --previous
   ```
2. Verify `netpulse-config` ConfigMap exists and contains valid JSON:
   ```bash
   kubectl get configmap netpulse-config -o yaml
   ```
