# Surveillance simple de l'entraînement
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   SURVEILLANCE ENTRAÎNEMENT MODÈLES" -ForegroundColor Yellow  
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

$files = Get-ChildItem ml_models\models\ -ErrorAction SilentlyContinue

if ($files) {
    Write-Host "Fichiers créés :" -ForegroundColor Green
    $files | Format-Table Name, @{L='Taille';E={"$([int]($_.Length/1KB)) KB"}}, @{L='Créé';E={$_.LastWriteTime.ToString("HH:mm:ss")}} -AutoSize
    
    $count = $files.Count
    Write-Host "Progression : $count/5 fichiers" -ForegroundColor Yellow
    
    if ($count -eq 5) {
        Write-Host ""
        Write-Host "✅ ENTRAÎNEMENT TERMINÉ !" -ForegroundColor Green
        Write-Host ""
        Write-Host "Prochaines étapes :" -ForegroundColor Cyan
        Write-Host "1. Démarrer l'API : python api\ddos_api.py"
        Write-Host "2. Tester : python test_incoming_data.py"
    } else {
        Write-Host ""
        Write-Host "⏳ En cours... Relancez ce script dans 2-3 min" -ForegroundColor Yellow
        Write-Host "   .\monitor_training.ps1"
    }
} else {
    Write-Host "❌ Aucun fichier modèle trouvé" -ForegroundColor Red
}

Write-Host ""
