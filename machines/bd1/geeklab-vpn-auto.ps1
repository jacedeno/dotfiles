# BD-1 (Windows side): the GeekLab WireGuard tunnel off on the house LAN, on elsewhere.
# The same rules as Fedora's NetworkManager dispatcher (50-geeklab-home, next to this file):
#   - "House LAN" = any adapter other than the tunnel holding a 192.168.68.x address.
#   - On the house LAN: off.
#   - Away: on, but only once the network really reaches the internet (waits up to 4 min,
#     so a hotel/airport login page can be passed first). No internet: left alone.
#   - Turned off by hand away from home, it stays off until the next network change (the
#     task only runs on a new network connection and at logon).
# Installed to C:\ProgramData\GeekLab\ and run as SYSTEM by the scheduled task
# "GeekLab VPN auto" (machines/BD-1.md). Log: C:\ProgramData\GeekLab\vpn-auto.log
param([string]$HomeNet = '192.168.68.')
$tunnel = 'GeekLab'
$wg     = Join-Path $env:ProgramFiles 'WireGuard\wireguard.exe'
$conf   = Join-Path $env:ProgramFiles "WireGuard\Data\Configurations\$tunnel.conf.dpapi"
$log    = Join-Path $env:ProgramData 'GeekLab\vpn-auto.log'
function Log($m) {
    if ((Test-Path $log) -and (Get-Item $log).Length -gt 256KB) { Remove-Item $log -Force }
    Add-Content -Path $log -Value ("{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m)
}
function At-Home {
    [bool](Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object { $_.InterfaceAlias -ne $tunnel -and $_.IPAddress.StartsWith($HomeNet) })
}
function Tunnel-Up {
    $s = Get-Service -Name "WireGuardTunnel`$$tunnel" -ErrorAction SilentlyContinue
    return [bool]($s -and $s.Status -eq 'Running')
}
function Has-Internet {
    try {
        $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 'http://www.msftconnecttest.com/connecttest.txt'
        return ($r.Content -eq 'Microsoft Connect Test')
    } catch { return $false }
}

Start-Sleep -Seconds 5    # let DHCP settle before reading the addresses
if (At-Home) {
    if (Tunnel-Up) { & $wg /uninstalltunnelservice $tunnel; Log "house LAN: turned $tunnel off" }
    exit 0
}
if (Tunnel-Up) { exit 0 }
for ($i = 0; $i -lt 24; $i++) {          # 24 x 10 s = 4 min
    if (Has-Internet) {
        if ((At-Home) -or (Tunnel-Up)) { exit 0 }
        & $wg /installtunnelservice $conf
        Log "away, internet ok: turned $tunnel on"
        exit 0
    }
    Start-Sleep -Seconds 10
}
Log "away: no internet after 4 min, left $tunnel off"
