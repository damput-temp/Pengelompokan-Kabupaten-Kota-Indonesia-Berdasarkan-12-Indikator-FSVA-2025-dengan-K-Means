$ErrorActionPreference = "Stop"

$finalDir = Split-Path -Parent $PSScriptRoot
$docxPath = Join-Path $finalDir "Laporan_Revisi_KMeans_FSVA_2025.docx"
$pdfPath  = Join-Path $finalDir "Laporan_Revisi_KMeans_FSVA_2025.pdf"

if (-not (Test-Path $docxPath)) {
    throw "File DOCX tidak ditemukan: $docxPath"
}

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($docxPath, $false, $true)
    $doc.Fields.Update() | Out-Null
    if ($doc.TablesOfContents.Count -ge 1) {
        $doc.TablesOfContents.Item(1).Update()
    }
    # 17 = wdExportFormatPDF
    $doc.ExportAsFixedFormat($pdfPath, 17)
    $doc.Close($false)
    Write-Output "PDF berhasil diekspor: $pdfPath"
}
finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
