param(
    [string]$ArffPath = "outputs\weka_staleness_features.arff",
    [string]$OutputPath = "outputs\weka_j48_results.txt"
)

if (-not $env:WEKA_JAR) {
    throw "Set WEKA_JAR to the full path of weka.jar before running this script."
}

if (-not (Test-Path -LiteralPath $env:WEKA_JAR)) {
    throw "WEKA_JAR does not point to an existing file: $env:WEKA_JAR"
}

if (-not (Test-Path -LiteralPath $ArffPath)) {
    python scripts\run_parts5_8_pipeline.py
}

java -cp $env:WEKA_JAR weka.classifiers.trees.J48 -t $ArffPath -x 10 | Out-File -FilePath $OutputPath -Encoding utf8
Write-Host "Wrote $OutputPath"
