$token = $env:GITHUB_TOKEN
if (-not $token) {
    Write-Error "Missing GITHUB_TOKEN environment variable."
    exit 1
}

$headers = @{
    Authorization = 'Bearer ' + $token
    Accept = 'application/vnd.github+json'
}

try {
    $issues = Invoke-RestMethod -Uri 'https://api.github.com/repos/Akash-How/accomplish-onboarding/issues?state=open' -Headers $headers
    $issues | ConvertTo-Json -Depth 10 | Write-Output
} catch {
    Write-Error "Failed to fetch GitHub issues: $($_.Exception.Message)"
    exit 1
}