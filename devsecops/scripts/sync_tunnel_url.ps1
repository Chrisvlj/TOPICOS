<#
.SYNOPSIS
Lee la URL HTTPS gratuita (*.trycloudflare.com) del contenedor `tunnel`,
actualiza N8N_PUBLIC_URL en .env.devsecops, recarga n8n sin reiniciar el túnel
y sincroniza N8N_WEBHOOK_URL y N8N_WEBHOOK_SECRET en GitHub Actions Secrets.
#>

$ErrorActionPreference = "Stop"

$envFile = ".env.devsecops"
if (-not (Test-Path $envFile)) {
    Write-Error "No existe $envFile. Copia .env.devsecops.example a .env.devsecops primero."
    exit 1
}

Write-Host "Buscando URL pública del túnel Cloudflare (*.trycloudflare.com)..."
$tunnelUrl = $null
for ($i = 0; $i -lt 15; $i++) {
    $logs = docker compose --env-file $envFile -f docker-compose.devsecops.yml logs tunnel 2>&1 | Out-String
    $matches = [regex]::Matches($logs, 'https://[a-z0-9-]+\.trycloudflare\.com')
    if ($matches.Count -gt 0) {
        $tunnelUrl = $matches[$matches.Count - 1].Value
        break
    }
    Start-Sleep -Seconds 2
}

if (-not $tunnelUrl) {
    Write-Error "No se encontró ninguna URL *.trycloudflare.com en los logs del contenedor tunnel."
    exit 1
}

Write-Host "URL pública detectada: $tunnelUrl"

# Actualizar N8N_PUBLIC_URL en .env.devsecops
$lines = Get-Content $envFile
$updated = $false
$webhookSecret = ""
for ($idx = 0; $idx -lt $lines.Count; $idx++) {
    if ($lines[$idx] -match '^N8N_PUBLIC_URL=') {
        $lines[$idx] = "N8N_PUBLIC_URL=$tunnelUrl/"
        $updated = $true
    }
    if ($lines[$idx] -match '^DEVSECOPS_WEBHOOK_SECRET=(.+)$') {
        $webhookSecret = $Matches[1].Trim()
    }
}
if (-not $updated) {
    $lines += "N8N_PUBLIC_URL=$tunnelUrl/"
}
Set-Content -Path $envFile -Value $lines -Encoding UTF8

# Recargar solo n8n (sin tocar el túnel para conservar la misma URL)
docker compose --env-file $envFile -f docker-compose.devsecops.yml up -d --no-deps n8n | Out-Null

# Sincronizar secretos en GitHub con gh CLI
$webhookUrl = "$tunnelUrl/webhook/pr-security-review"
gh secret set N8N_WEBHOOK_URL --body $webhookUrl
if ($webhookSecret) {
    gh secret set N8N_WEBHOOK_SECRET --body $webhookSecret
}

Write-Host "Sincronización completada:"
Write-Host "  N8N_PUBLIC_URL     = $tunnelUrl/"
Write-Host "  N8N_WEBHOOK_URL    = $webhookUrl (actualizado en GitHub Secrets)"
Write-Host "  N8N_WEBHOOK_SECRET = actualizado en GitHub Secrets"
