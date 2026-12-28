# Simulação sem Hyper-V. Funções temporárias no escopo deste script.
$ErrorActionPreference = 'Stop'
$alvo = Join-Path $PSScriptRoot 'Preparar-VM.ps1'
$pastaTeste = $PSScriptRoot
$isoTeste = Join-Path $pastaTeste 'imagem-ficticia.iso'
$ramTeste = 10GB
$discoTeste = 120GB
$cpuTeste = 4
$existente = $false
function Get-VMHost { [pscustomobject]@{VirtualHardDiskPath=$pastaTeste} }
function Get-VM {
    param($Id)
    if ($Id -eq 'vm-simulada') { return [pscustomobject]@{Name='Intranet-HML'; State='Off'} }
    if ($existente) { [pscustomobject]@{Name='Intranet-HML'} } }
function Get-Volume { param($DriveLetter) [pscustomobject]@{SizeRemaining=$discoTeste} }
function Get-CimInstance {
    param($ClassName)
    [pscustomobject]@{FreePhysicalMemory=($ramTeste / 1KB);NumberOfLogicalProcessors=$cpuTeste}
}
function Test-Path {
    param($LiteralPath,$PathType)
    return ($pastaOcupada -or $LiteralPath -eq $pastaTeste -or $LiteralPath -eq $isoTeste)
}
$pastaOcupada = $false
$gravarSimulado = $false
$passos = [System.Collections.Generic.List[string]]::new()
function New-Item {
    param($ItemType,$Path)
    if (!$gravarSimulado) { throw 'Tentativa de gravação durante consulta ou WhatIf.' }
    $passos.Add('pasta')
}
function New-VHD {
    param($Path,[switch]$Dynamic,$SizeBytes)
    if (!$Dynamic -or $SizeBytes -ne 30GB) { throw 'Disco incorreto.' }
    $passos.Add((Split-Path $Path -Leaf))
}
function New-VM {
    param($Name,$Generation,$MemoryStartupBytes,$Path,$VHDPath)
    if ($Generation -ne 2 -or $MemoryStartupBytes -ne 6GB -or $VHDPath -notlike '*sistema.vhdx') { throw 'VM incorreta.' }
    $passos.Add('vm')
    [pscustomobject]@{Id='vm-simulada'}
}
function Set-VMProcessor {
    param($VM,$Count)
    if ($VM.Id -ne 'vm-simulada' -or $Count -ne 2) { throw 'CPU incorreta.' }
    $passos.Add('cpu')
}
function Set-VMMemory {
    param($VM,$DynamicMemoryEnabled,$StartupBytes)
    if ($VM.Id -ne 'vm-simulada' -or $DynamicMemoryEnabled -or $StartupBytes -ne 6GB) { throw 'RAM incorreta.' }
    $passos.Add('ram')
}
function Add-VMHardDiskDrive {
    param($VM,$Path)
    if ($VM.Id -ne 'vm-simulada' -or $Path -notlike '*dados.vhdx') { throw 'Anexo incorreto.' }
    $passos.Add('dados')
}
function Add-VMDvdDrive {
    param($VM,$Path,[switch]$PassThru)
    if ($VM.Id -ne 'vm-simulada' -or $Path -ne $isoTeste -or !$PassThru) { throw 'DVD incorreto.' }
    $passos.Add('dvd')
    return 'dvd-simulado'
}
function Set-VMFirmware {
    param($VM,$EnableSecureBoot,$SecureBootTemplate,$FirstBootDevice)
    if ($VM.Id -ne 'vm-simulada' -or $EnableSecureBoot -ne 'On' -or
        $SecureBootTemplate -ne 'MicrosoftUEFICertificateAuthority' -or $FirstBootDevice -ne 'dvd-simulado') {
        throw 'Firmware incorreto.'
    }
    $passos.Add('firmware')
}
function Confirmar-Bloqueio {
    param($Mensagem,[switch]$Criacao)
    try { & $alvo -Criar:$Criacao -WhatIf | Out-Null }
    catch {
        if ($_.Exception.Message -notlike "*$Mensagem*") { throw }
        return
    }
    throw "Bloqueio esperado não ocorreu para $Mensagem"
}
$dadosTeste = & $alvo
if ($dadosTeste[0].RamLivreGiB -ne 10 -or $dadosTeste[0].DiscoLivreGiB -ne 120) {
    throw 'Inventário incorreto.'
}
& $alvo -Criar -Iso $isoTeste -WhatIf | Out-Null
Confirmar-Bloqueio 'imagem local' -Criacao
$ramTeste = 5GB
Confirmar-Bloqueio 'Recursos insuficientes'
$ramTeste = 10GB
$discoTeste = 50GB
Confirmar-Bloqueio 'Recursos insuficientes'
$discoTeste = 120GB
$cpuTeste = 1
Confirmar-Bloqueio 'Recursos insuficientes'
$cpuTeste = 4
$existente = $true
Confirmar-Bloqueio 'já existe'
$existente = $false
$pastaOcupada = $true
Confirmar-Bloqueio 'já existe'
$pastaOcupada = $false
$ramTeste = 6GB
Confirmar-Bloqueio 'Recursos insuficientes'
$ramTeste = 10GB
$discoTeste = 60GB
Confirmar-Bloqueio 'Recursos insuficientes'
$discoTeste = 120GB
$gravarSimulado = $true
$saida = & $alvo -Criar -Iso $isoTeste
if ($saida[-1].State -ne 'Off' -or ($passos -join ',') -ne 'pasta,sistema.vhdx,dados.vhdx,vm,cpu,ram,dados,dvd,firmware') {
    throw 'Sequência de criação simulada incorreta.'
}
Write-Output '11 cenários simulados passaram. Nenhuma VM criada.'
