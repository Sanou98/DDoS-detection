# Script de surveillance de l'entraînement des modèles

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("="*59) -ForegroundColor Cyan
Write-Host " SURVEILLANCE ENTRAÎNEMENT MODÈLES ML" -ForegroundColor Yellow
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("="*59) -ForegroundColor Cyan
Write-Host ""

# Vérifier les fichiers modèles
$modelDir = "ml_models\models\"
$expectedFiles = @("ann_model.h5", "cnn_model.h5", "lstm_model.h5", "scaler.pkl", "metrics.json")

Write-Host "📊 État des fichiers modèles :" -ForegroundColor Cyan
Write-Host ""

$completedCount = 0
foreach ($file in $expectedFiles) {
    $path = Join-Path $modelDir $file
    if (Test-Path $path) {
        $fileInfo = Get-Item $path
        $sizeKB = [math]::Round($fileInfo.Length / 1KB, 2)
        $timeAgo = (Get-Date) - $fileInfo.LastWriteTime
        
        Write-Host "  ✅ " -NoNewline -ForegroundColor Green
        Write-Host "$file" -NoNewline -ForegroundColor White
        Write-Host " ($sizeKB KB)" -NoNewline -ForegroundColor Gray
        Write-Host " - il y a $([math]::Round($timeAgo.TotalMinutes, 0)) min" -ForegroundColor Gray
        
        $completedCount++
    } else {
        Write-Host "  ⏳ " -NoNewline -ForegroundColor Yellow
        Write-Host "$file" -NoNewline -ForegroundColor White
        Write-Host " - En attente..." -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("="*59) -ForegroundColor Cyan

# Calcul du pourcentage
$percentage = [math]::Round(($completedCount / $expectedFiles.Count) * 100, 0)

Write-Host " Progression : $completedCount/$($expectedFiles.Count) fichiers ($percentage%)" -ForegroundColor Yellow

# Barre de progression
$barLength = 50
$filledLength = [math]::Round(($percentage / 100) * $barLength)
$bar = "#" * $filledLength + "-" * ($barLength - $filledLength)
Write-Host " [$bar]" -ForegroundColor Cyan

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("="*59) -ForegroundColor Cyan
Write-Host ""

# Vérifier les processus Python
Write-Host "🔍 Processus d'entraînement :" -ForegroundColor Cyan
$pythonProcesses = Get-Process | Where-Object {$_.ProcessName -like "*python*" -and $_.CPU -gt 10}

if ($pythonProcesses) {
    foreach ($proc in $pythonProcesses) {
        $cpuTime = [math]::Round($proc.CPU / 60, 1)
        $memoryMB = [math]::Round($proc.WorkingSet / 1MB, 0)
        Write-Host "  🐍 Python - CPU: $cpuTime min, RAM: $memoryMB MB" -ForegroundColor Green
    }
} else {
    Write-Host "  ❌ Aucun processus d'entraînement actif" -ForegroundColor Red
}

Write-Host ""

# Statut final
if ($completedCount -eq $expectedFiles.Count) {
    Write-Host "🎉 " -NoNewline -ForegroundColor Green
    Write-Host "ENTRAÎNEMENT TERMINÉ !" -ForegroundColor Green
    Write-Host ""
    Write-Host "📝 Prochaines étapes :" -ForegroundColor Yellow
    Write-Host "  1. Démarrer l'API : python api\ddos_api.py" -ForegroundColor White
    Write-Host "  2. Démarrer le Dashboard : npm run dev" -ForegroundColor White
    Write-Host "  3. Tester : python test_incoming_data.py" -ForegroundColor White
} elseif ($completedCount -eq 0) {
    Write-Host "⏳ Entraînement non démarré ou fichiers non trouvés" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "📝 Pour démarrer l'entraînement :" -ForegroundColor Yellow
    Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host "  python ml_models\ddos_classifier.py --train" -ForegroundColor White
} else {
    Write-Host "⏳ Entraînement EN COURS..." -ForegroundColor Yellow
    Write-Host ""
    $remainingFiles = $expectedFiles.Count - $completedCount
    $estimatedMinutes = $remainingFiles * 5
    Write-Host "⏰ Temps estimé restant : ~$estimatedMinutes minutes" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "💡 Astuce : Relancez ce script pour voir la progression" -ForegroundColor Gray
    Write-Host "   .\check_training_status.ps1" -ForegroundColor Gray
}

Write-Host ""
