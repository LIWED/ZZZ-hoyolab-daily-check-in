param([string]$Time = '08:05')
$ErrorActionPreference = 'Stop'
python -m zzz_checkin.cli schedule --time $Time
