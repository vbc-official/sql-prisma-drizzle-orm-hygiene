<#
.SYNOPSIS
PowerShell runner for standalone skill repository sql-prisma-drizzle-orm-hygiene.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/sql-prisma-drizzle-orm-hygiene'
)

$ErrorActionPreference = 'Stop'
$SkillId = '066'
$SkillSlug = 'sql-prisma-drizzle-orm-hygiene'
$RepoUrl = 'https://github.com/vbc-official/sql-prisma-drizzle-orm-hygiene.git'

$RequiredInputs = @(
    @{ Field = 'ORM Stack'; Detail = 'Prisma (version, adapter) or Drizzle ORM (node-postgres, postgres.js, Neon/HTTP).' },
    @{ Field = 'Slow Endpoint or Query Logs'; Detail = 'ORM query logs showing repeated queries or high latency.' },
    @{ Field = 'Schema Relations'; Detail = 'Prisma schema.prisma or Drizzle schema.ts relation definitions.' },
    @{ Field = 'Runtime Topology'; Detail = 'Long-lived Node/Bun server vs AWS Lambda/Vercel serverless functions.' }
)
$Checklist = @(
    'Refactored Prisma/Drizzle queries with O(1) query count and explicit column projections.',
    'Singleton pool and PgBouncer/serverless connection configuration.',
    'Before/after query-count and latency comparison per endpoint.',
    'Verification that all raw SQL uses parameterized tagged templates.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Preventing ORM N+1 Queries and Connection Bloat in Prisma/Drizzle'
            Category = 'Database & SQL Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
