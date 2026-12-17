param(
    [switch]$Apply # Run without -Apply first to preview changes safely
)

$RootPath = Get-Location
$MediaExtensions = @(".mp4", ".webm", ".mov", ".mp3", ".wav", ".glb", ".gltf")

Write-Host "Scanning: $RootPath" -ForegroundColor Cyan
if (-not $Apply) {
    Write-Host "DRY RUN MODE: No files will be modified or deleted. Run with -Apply to execute." -ForegroundColor Yellow
}

# 1. Patch HTML files (remove/replace video, audio, and 3D model blocks)
$htmlFiles = Get-ChildItem -Path $RootPath -Recurse -Include *.html, *.htm -File -ErrorAction SilentlyContinue
foreach ($file in $htmlFiles) {
    $content = Get-Content -Path $file.FullName -Raw -Encoding UTF8
    $original = $content

    # Replace <video> with its poster <img> if available, else remove it
    $content = [regex]::Replace($content, '(?is)<video\b([^>]*)>.*?</video>', {
        param($match)
        $attrs = $match.Groups[1].Value
        if ($attrs -match 'poster=["'']([^"'']+)["'']') {
            $posterUrl = $matches[1]
            return "<img src=`"$posterUrl`" alt=`"Preview`" style=`"width:100%;height:auto;object-fit:cover;`" />"
        }
        return "<!-- video removed -->"
    })

    # Remove <audio> and <model-viewer> (3D .glb) blocks
    $content = [regex]::Replace($content, '(?is)<audio\b[^>]*>.*?</audio>', '<!-- audio removed -->')
    $content = [regex]::Replace($content, '(?is)<model-viewer\b[^>]*>.*?</model-viewer>', '<!-- 3d model removed -->')

    if ($content -ne $original) {
        Write-Host "[HTML PATCH] $($file.FullName)" -ForegroundColor Green
        if ($Apply) {
            Set-Content -Path $file.FullName -Value $content -Encoding UTF8
        }
    }
}

# 2. Patch CSS files (strip legacy .svg font references so deleting fa-*.svg causes no 404s)
$cssFiles = Get-ChildItem -Path $RootPath -Recurse -Include *.css -File -ErrorAction SilentlyContinue
foreach ($file in $cssFiles) {
    $content = Get-Content -Path $file.FullName -Raw -Encoding UTF8
    $original = $content

    $content = [regex]::Replace($content, '(?i),?\s*url\([^)]*\.svg[^)]*\)\s*format\(["'']svg["'']\)', '')

    if ($content -ne $original) {
        Write-Host "[CSS PATCH]  $($file.FullName)" -ForegroundColor Green
        if ($Apply) {
            Set-Content -Path $file.FullName -Value $content -Encoding UTF8
        }
    }
}

# 3. Delete heavy media files (.mp4, .mp3, .glb, etc.) and legacy fa-*.svg font files
$filesToDelete = Get-ChildItem -Path $RootPath -Recurse -File -ErrorAction SilentlyContinue | Where-Object {
    ($MediaExtensions -contains $_.Extension.ToLower()) -or
    ($_.Name -match '^fa-.*\.svg$' -and $_.DirectoryName -match 'fonts|webfonts')
}

$totalSaved = 0
foreach ($file in $filesToDelete) {
    $totalSaved += $file.Length
    Write-Host "[DELETE FILE] $([math]::Round($file.Length / 1MB, 2)) MB - $($file.FullName)" -ForegroundColor Magenta
    if ($Apply) {
        Remove-Item -Path $file.FullName -Force
    }
}

# 4. Delete hidden .git folders
$gitFolders = Get-ChildItem -Path $RootPath -Recurse -Directory -Force -Filter ".git" -ErrorAction SilentlyContinue
foreach ($git in $gitFolders) {
    $size = (Get-ChildItem $git.FullName -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
    $totalSaved += $size
    Write-Host "[DELETE .GIT] $([math]::Round($size / 1MB, 2)) MB - $($git.FullName)" -ForegroundColor Red
    if ($Apply) {
        Remove-Item -Path $git.FullName -Recurse -Force
    }
}

Write-Host "`nTotal space to be freed: $([math]::Round($totalSaved / 1MB, 2)) MB" -ForegroundColor Cyan