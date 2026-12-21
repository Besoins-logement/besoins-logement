# Valide le modèle TMDL avec la bibliothèque de Power BI Desktop (sans ouvrir Desktop).
# Usage : powershell -ExecutionPolicy Bypass -File outils\valider_tmdl.ps1 [dossier definition] [dossier de réécriture]
param(
    [string]$Dossier = (Join-Path $PSScriptRoot "..\restitution_globale.SemanticModel\definition"),
    [string]$Reecriture = ""
)
$ErrorActionPreference = "Stop"
$pkg = Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop" | Select-Object -First 1
if ($pkg) { $bin = Join-Path $pkg.InstallLocation "bin" } else { $bin = "C:\Program Files\Microsoft Power BI Desktop\bin" }
$null = [AppDomain]::CurrentDomain.add_AssemblyResolve({
    param($s, $e)
    $n = ($e.Name -split ',')[0]
    $p = Join-Path $bin ($n + '.dll')
    if (Test-Path $p) { return [Reflection.Assembly]::LoadFrom($p) }
    return $null
})
$null = [Reflection.Assembly]::LoadFrom((Join-Path $bin "Microsoft.PowerBI.Tabular.dll"))
try {
    $db = [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder((Resolve-Path $Dossier).Path)
} catch {
    $ex = $_.Exception
    while ($ex.InnerException) { $ex = $ex.InnerException }
    Write-Output ("ERREUR TMDL : " + $ex.GetType().Name + " : " + $ex.Message)
    exit 1
}
$m = $db.Model
$nbMesures = 0; foreach ($t in $m.Tables) { $nbMesures += $t.Measures.Count }
Write-Output ("TMDL valide : compatibilité " + $db.CompatibilityLevel + ", culture " + $m.Culture + ", " + $m.Tables.Count + " tables, " + $nbMesures + " mesures, " + $m.Relationships.Count + " relations, " + $m.Expressions.Count + " expression(s)")
foreach ($t in $m.Tables) {
    $p = $t.Partitions[0]
    Write-Output ("  " + $t.Name + " : " + $t.Columns.Count + " colonnes, " + $t.Measures.Count + " mesures, partition " + $p.SourceType)
}
if ($Reecriture) {
    if (Test-Path $Reecriture) { Remove-Item -Recurse -Force $Reecriture }
    [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::SerializeDatabaseToFolder($db, $Reecriture)
    Write-Output ("Réécrit dans " + $Reecriture)
}
