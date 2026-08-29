---
name: wsl-local-webapp-lan-access
description: "Use when a WSL web app must open from Windows LAN IP."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [wsl, windows, docker, local-webapp, lan-access, portproxy, nextjs]
    created_by: agent
---

# WSL Local Webapp LAN Access

## When to Use

Use this skill when Ryan has a web system running inside WSL/Docker and wants to access it from a Windows local-network IP such as `http://10.x.x.x:<port>/`, especially when `localhost` works but the LAN IP times out or opens without loading data.


## Principles

- Evidence first: prove each boundary separately — WSL app, Docker port binding, Windows listener/portproxy, browser/API via LAN IP.
- Do not assume the frontend page is enough. Verify a real data/API endpoint through the same IP the user will open.
- In WSL, Windows PowerShell commands need careful escaping of `$` as `\$` inside Bash strings.
- If the app is a Next.js dev server, LAN access can require both network forwarding and `allowedDevOrigins`.


## Workflow

1. Verify the app works inside WSL:

   ```bash
   docker compose ps
   curl -sS -o /dev/null -w 'HTTP %{http_code}\n' http://127.0.0.1:<port>/
   curl -sS 'http://127.0.0.1:<port>/<api-data-endpoint>'
   ```

2. Confirm the Windows LAN IP exists:

   ```bash
   powershell.exe -NoProfile -Command "Get-NetIPAddress -AddressFamily IPv4 | Where-Object { \$_.IPAddress -eq '<windows-ip>' } | Select-Object InterfaceAlias,IPAddress,PrefixLength | Format-Table -AutoSize"
   ```

3. Check whether Windows is only listening on loopback:

   ```bash
   powershell.exe -NoProfile -Command "Get-NetTCPConnection -LocalPort <port> -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,State,OwningProcess | Format-Table -AutoSize"
   powershell.exe -NoProfile -Command "netsh interface portproxy show v4tov4"
   ```

4. If LAN IP times out while WSL localhost works, create or update a Windows PowerShell Admin script that:
   - detects the current WSL IP with `wsl.exe -d <Distro> -- hostname -I`;
   - deletes the old `netsh interface portproxy` rule for the listen IP/port;
   - adds a new `v4tov4` rule from `<windows-ip>:<port>` to `<wsl-ip>:<port>`;
   - recreates a Windows Firewall inbound TCP allow rule for that IP/port;
   - runs `Test-NetConnection` at the end.

   See `references/wsl-windows-lan-access.md` for a proven script template.

5. If the page opens but data/dev resources do not load, inspect frontend logs:

   ```bash
   docker logs --tail 100 <frontend-container>
   ```

   If logs show `Blocked cross-origin request to Next.js dev resource`, add the Windows LAN IP to `allowedDevOrigins` in `next.config.*`, restart the frontend container, then verify again.

6. Verify through the final URL and API:

   ```bash
   curl -sS -o /dev/null -w 'page HTTP %{http_code}\n' http://<windows-ip>:<port>/
   curl -sS 'http://<windows-ip>:<port>/<api-data-endpoint>'
   ```


## Common Scenarios
- Accessing a webapp running in WSL2 from Windows host using `localhost:<port>`
- Accessing a webapp running in WSL2 from another device on the same LAN using WSL2's IP address
- Accessing a webapp running in Docker containers within WSL2 from Windows host or LAN devices

## Pitfalls
- **Misdiagnosing Windows Firewall as Docker binding issue**: When a service in WSL2 Docker is bound to `0.0.0.0:<port>` (accessible from all interfaces inside WSL2) but appears inaccessible from Windows/LAN, the culprit is often Windows Firewall blocking the port, not Docker configuration. Always verify firewall rules before changing Docker/compose configurations.
- **Assuming WSL2 IP is static**: The WSL2 Ethernet adapter IP (e.g., `172.x.x.x`) can change between reboots. For LAN access via Windows host IP, rely on Windows' built-in port proxying (which auto-updates) or configure a static IP/netsh rule.

## Windows Firewall Fix for Docker-in-WSL2 LAN Access
When accessing a webapp running in Docker containers within WSL2 from the Windows host or other LAN devices (e.g., `http://<windows-host-ip>:<port>/`), you may need to explicitly allow the port in Windows Firewall:

```cmd
netsh advfirewall firewall add rule name="WSL2 Docker LAN Access" dir=in action=allow protocol=TCP localport=<your-port>
```

Replace `<your-port>` with the host-port mapped in your `docker-compose.yml` (e.g., `8636` for frontend).

**Verification**:
1. From Windows host: `curl http://localhost:<port>/`
2. From Windows host using your IP: `curl http://<your-windows-ip>:<port>/`
3. From another LAN device: `http://<your-windows-ip>:<port>/`

This works because Windows automatically sets up port proxying from `localhost:<port>` and `<windows-host-ip>:<port>` to the WSL2 VM's IP:port, but Windows Firewall may block inbound connections to those addresses.
