# WSL + Windows LAN access reference

Session-derived pattern for exposing a WSL/Docker web app on a Windows LAN IP.

## Symptoms

- `http://127.0.0.1:<port>/` works inside WSL.
- Docker shows the app bound to `0.0.0.0:<port>`.
- `http://<windows-lan-ip>:<port>/` times out, or the page opens but data/dev resources do not load.

## Evidence commands

```bash
hostname -I
ss -ltnp
curl -sS -o /dev/null -w 'local HTTP %{http_code}\n' http://127.0.0.1:<port>/
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'
```

PowerShell from WSL, escaping `$`:

```bash
powershell.exe -NoProfile -Command "Get-NetIPAddress -AddressFamily IPv4 | Where-Object { \$_.IPAddress -eq '<windows-ip>' } | Select-Object InterfaceAlias,IPAddress,PrefixLength | Format-Table -AutoSize"
powershell.exe -NoProfile -Command "Get-NetTCPConnection -LocalPort <port> -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,State,OwningProcess | Format-Table -AutoSize"
powershell.exe -NoProfile -Command "netsh interface portproxy show v4tov4"
```

## PowerShell Admin script template

Run in Windows PowerShell as Administrator.

```powershell
$ErrorActionPreference = 'Stop'

$ListenAddress = '<windows-ip>'
$Port = <port>
$Distro = '<wsl-distro-name>'
$RuleName = '<friendly-firewall-rule-name>'

Write-Host "Detectando IP atual do WSL ($Distro)..."
$WslIpsRaw = wsl.exe -d $Distro -- hostname -I
$WslIp = ($WslIpsRaw -split '\s+' | Where-Object { $_ -match '^\d+\.\d+\.\d+\.\d+$' -and $_ -notlike '127.*' } | Select-Object -First 1)

if (-not $WslIp) {
    throw "Nao consegui detectar o IP do WSL. Saida: $WslIpsRaw"
}

Write-Host "WSL IP: $WslIp"
Write-Host "Configurando portproxy: http://$ListenAddress`:$Port/ -> http://$WslIp`:$Port/"

netsh interface portproxy delete v4tov4 listenaddress=$ListenAddress listenport=$Port 2>$null | Out-Null
netsh interface portproxy add v4tov4 listenaddress=$ListenAddress listenport=$Port connectaddress=$WslIp connectport=$Port

$ExistingRule = Get-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue
if ($ExistingRule) {
    Remove-NetFirewallRule -DisplayName $RuleName
}

New-NetFirewallRule `
    -DisplayName $RuleName `
    -Direction Inbound `
    -Action Allow `
    -Protocol TCP `
    -LocalAddress $ListenAddress `
    -LocalPort $Port `
    -Profile Any | Out-Null

Write-Host "Portproxy atual:"
netsh interface portproxy show v4tov4

Write-Host "Teste local no Windows:"
Test-NetConnection -ComputerName $ListenAddress -Port $Port | Select-Object ComputerName,RemotePort,TcpTestSucceeded | Format-List

Write-Host "Pronto. Acesse: http://$ListenAddress`:$Port/"
Write-Host "Obs.: se reiniciar o WSL/Windows e parar de abrir, rode este script novamente."
```

## Next.js dev-server fix

If Docker/portproxy works but the browser page lacks data or dev resources, inspect logs:

```bash
docker logs --tail 100 <frontend-container>
```

If the log contains:

```text
Blocked cross-origin request to Next.js dev resource /_next/webpack-hmr from "<windows-ip>".
```

Patch `next.config.ts` or `next.config.js`:

```ts
const nextConfig = {
  allowedDevOrigins: [
    'localhost',
    '127.0.0.1',
    '<windows-ip>',
  ],
};

export default nextConfig;
```

Then restart the frontend container and re-check the page plus a real API/data endpoint through the LAN IP.
