# Executar localmente no host Hyper-V. Por padrão, somente consulta.
[CmdletBinding(SupportsShouldProcess=$true)]
param(
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_-]{0,48}$')]
    [string]$Nome = 'Intranet-HML',
    [string]$Pasta,
    [string]$Iso,
    [switch]$Criar
)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command Get-VMHost -ErrorAction SilentlyContinue)) {
    throw 'Módulo Hyper-V indisponível. Execute no host com as ferramentas de gerenciamento.'
}
$hostVM = Get-VMHost
if (-not $Pasta) { $Pasta = $hostVM.VirtualHardDiskPath }
if ($Pasta -notmatch '^[A-Za-z]:\\' -or !(Test-Path -LiteralPath $Pasta -PathType Container)) {
    throw 'Informe em -Pasta uma pasta local existente no volume de dados do servidor.'
}
$Pasta = (Resolve-Path -LiteralPath $Pasta).ProviderPath
$destino = Join-Path $Pasta $Nome
if ((Get-VM | Where-Object Name -EQ $Nome) -or (Test-Path -LiteralPath $destino)) {
    throw 'Nome ou pasta de destino já existe. Nenhuma alteração realizada.'
}
$diretorio = Get-Item -LiteralPath $Pasta
while ($diretorio) {
    if ($diretorio.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Use uma pasta local direta, sem links ou pontos de montagem.'
    }
    $diretorio = $diretorio.Parent
}
$volume = Get-Volume -DriveLetter $Pasta[0]
if (@($volume).Count -ne 1 -or $null -eq $volume.SizeRemaining) {
    throw 'Não foi possível confirmar o espaço disponível no volume.'
}
$ram = (Get-CimInstance -ClassName Win32_OperatingSystem).FreePhysicalMemory * 1KB
$processadores = (Get-CimInstance -ClassName Win32_ComputerSystem).NumberOfLogicalProcessors
$livre = $volume.SizeRemaining
[pscustomobject]@{
    VM = $Nome
    ProcessadoresLogicosHost = $processadores
    RamLivreGiB = [math]::Round($ram / 1GB, 2)
    DiscoLivreGiB = [math]::Round($livre / 1GB, 2)
    Configuracao = 'Geração 2, 2 vCPU, RAM fixa 6 GiB, 2 VHDX dinâmicos de 30 GiB'
    Rede = 'Desconectada até validação da rede de homologação'
}
if ($ram -le 6GB -or $livre -le 60GB -or $processadores -lt 2) {
    throw 'Recursos insuficientes para a configuração proposta com folga no host.'
}
if (!$Criar) {
    Write-Output 'Inventário concluído. Avalie também picos e margem do host. Nenhum recurso criado.'
    return
}
if (!$Iso -or $Iso -notmatch '^[A-Za-z]:\\.*\.iso$' -or !(Test-Path -LiteralPath $Iso -PathType Leaf)) {
    throw 'Informe em -Iso a imagem local do Ubuntu Server LTS já verificada pela TI.'
}
foreach ($comando in 'New-VHD','New-VM','Set-VMProcessor','Set-VMMemory','Add-VMHardDiskDrive','Add-VMDvdDrive','Set-VMFirmware') {
    if (!(Get-Command -Name $comando -ErrorAction SilentlyContinue)) {
        throw "Comando necessário indisponível antes da criação: $comando"
    }
}
if (!$PSCmdlet.ShouldProcess($destino, 'Criar VM Linux de homologação desligada e sem rede')) { return }
try {
    New-Item -ItemType Directory -Path $destino | Out-Null
    $sistema = Join-Path $destino 'sistema.vhdx'
    $dados = Join-Path $destino 'dados.vhdx'
    New-VHD -Path $sistema -Dynamic -SizeBytes 30GB | Out-Null
    New-VHD -Path $dados -Dynamic -SizeBytes 30GB | Out-Null
    $vm = New-VM -Name $Nome -Generation 2 -MemoryStartupBytes 6GB -Path $destino -VHDPath $sistema
    Set-VMProcessor -VM $vm -Count 2
    Set-VMMemory -VM $vm -DynamicMemoryEnabled $false -StartupBytes 6GB
    Add-VMHardDiskDrive -VM $vm -Path $dados
    $dvd = Add-VMDvdDrive -VM $vm -Path $Iso -PassThru
    Set-VMFirmware -VM $vm -EnableSecureBoot On -SecureBootTemplate MicrosoftUEFICertificateAuthority -FirstBootDevice $dvd
    Get-VM -Id $vm.Id | Select-Object Name,State,Generation,ProcessorCount,MemoryStartup
} catch {
    Write-Warning 'Criação interrompida. Verifique o estado parcial no Hyper-V antes de repetir. Nada foi excluído.'
    throw
}
