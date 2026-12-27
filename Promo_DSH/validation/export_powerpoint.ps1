param(
    [string]$PptxPath = 'D:\1\Commit-Message-Assistant\Promo_DSH\validation\preview\draft.pptx',
    [string]$OutDir = 'D:\1\Commit-Message-Assistant\Promo_DSH\validation\powerpoint_render'
)
$ErrorActionPreference = 'Stop'
$draft = $PptxPath
$outDir = $OutDir
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$app = $null
$pres = $null
try {
    $app = New-Object -ComObject PowerPoint.Application
    # WithWindow=false keeps the check headless; ReadOnly=true leaves the draft untouched.
    $pres = $app.Presentations.Open($draft, -1, 0, 0)
    Write-Output ("OPENED slides=" + $pres.Slides.Count)
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $name = ('slide-{0:00}.png' -f $i)
        $outPath = Join-Path $outDir $name
        $pres.Slides.Item($i).Export($outPath, 'PNG', 1280, 720)
        Write-Output ("EXPORTED " + $name)
    }
    $coverHi = Join-Path $outDir 'cover-1920.png'
    $pres.Slides.Item(1).Export($coverHi, 'PNG', 1920, 1080)
    Write-Output ("EXPORTED cover-1920.png")
    $pdf = Join-Path $outDir 'draft-powerpoint.pdf'
    $pres.SaveAs($pdf, 32)
    Write-Output ("PDF " + $pdf)
}
finally {
    if ($pres -ne $null) {
        try { $pres.Close() } catch {}
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($pres)
    }
    if ($app -ne $null) {
        try { $app.Quit() } catch {}
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($app)
    }
}
