# Fetch GitHub issues and check if Sarah onboarding issue already exists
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
    
    # Check if an onboarding issue for Sarah already exists
    $sarahIssue = $issues | Where-Object { $_.title -like "*Sarah*" -and $_.title -like "*Junior Backend Engineer*" } | Select-Object -First 1
    
    if ($sarahIssue) {
        Write-Host "Onboarding issue already exists for Sarah"
        Write-Host "Issue URL: $($sarahIssue.html_url)"
        Write-Host "Issue Number: $($sarahIssue.number)"
        $sarahIssue.html_url | Write-Output
    } else {
        Write-Host "No onboarding issue found for Sarah - would create new one"
    }
} catch {
    Write-Error "Failed to fetch GitHub issues: $($_.Exception.Message)"
    exit 1
}