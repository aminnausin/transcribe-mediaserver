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

$cudaRuntimeVersion = "12.9.2-cudnn-runtime-ubuntu24.04"

if (Test-Path ".env") {
    $envLine = Get-Content ".env" | Where-Object { $_ -match '^\s*CUDA_RUNTIME_VERSION=' } | Select-Object -Last 1
    if ($envLine) {
        $cudaRuntimeVersion = ($envLine -split '=', 2)[1].Trim().Trim('"').Trim("'")
    }
}

Write-Output "Commit: $commit"
Write-Output "Version: $version"
Write-Output "Variants: [$variants]"

foreach ($v in $variants) {
    $imageTag = if ($v -eq "gpu") { "$Tag-gpu" } else { $Tag }
    $buildArgs = @(
        "--build-arg", "GIT_COMMIT=$commit",
        "--build-arg", "GIT_TAG=$version"
    )

    if ($v -eq "gpu") {
        $buildArgs += @("--build-arg", "CUDA_RUNTIME_VERSION=$cudaRuntimeVersion")
    }

    docker build . -f "Dockerfile.$v" -t "${image}:$imageTag" @buildArgs
    if ($LASTEXITCODE -ne 0) { throw "Build failed: $v" }

    if ($Push) {
        docker push "${image}:$imageTag"
        if ($LASTEXITCODE -ne 0) { throw "Push failed: $v" }
    }
}
