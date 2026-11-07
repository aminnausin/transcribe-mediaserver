param(
    [ValidateSet("cpu", "gpu", "all")][string]$Variant = "all",
    [string]$Tag = "test",
    [switch]$Push
)

$image = "aminnausin/transcribe"
$commit = git rev-parse --short HEAD
$version = git describe --tags --abbrev=0 2>$null
if (-not $version) { $version = "unknown" }

$variants = if ($Variant -eq "all") { "cpu", "gpu" } else { $Variant }

Write-Output "Commit: $commit"
Write-Output "Version: $version"
Write-Output "Variants: [$variants]"

foreach ($v in $variants) {
    $imageTag = if ($v -eq "gpu") { "$Tag-gpu" } else { $Tag }

    docker build . -f "Dockerfile.$v" -t "${image}:$imageTag" --build-arg GIT_COMMIT=$commit --build-arg GIT_TAG=$version
    if ($LASTEXITCODE -ne 0) { throw "Build failed: $v" }

    if ($Push) {
        docker push "${image}:$imageTag"
        if ($LASTEXITCODE -ne 0) { throw "Push failed: $v" }
    }
}
