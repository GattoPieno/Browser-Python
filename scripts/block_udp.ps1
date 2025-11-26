# ============================================================================
# Anti-IP-Leak: UDP Firewall Blocker for Chrome
# ============================================================================
# Purpose: Block UDP traffic to prevent WebRTC IP leaks at Windows Firewall level
# This script creates firewall rules to block Chrome from making direct UDP connections
# while allowing TCP traffic (HTTP/HTTPS/SOCKS proxy) to work normally
# ============================================================================

param(
    [string]$ChromePath = "",
    [switch]$Remove,
    [switch]$Silent
)

# Function to write colored output
function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    if (-not $Silent) {
        Write-Host $Message -ForegroundColor $Color
    }
}

# Function to check if running as Administrator
function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# Check for admin rights
if (-not (Test-Administrator)) {
    Write-ColorOutput "❌ ERROR: This script requires Administrator privileges!" "Red"
    Write-ColorOutput "Please run PowerShell as Administrator and try again." "Yellow"
    exit 1
}

# Define rule names
$RuleName_Out = "AntiDetect_Block_Chrome_UDP_Outbound"
$RuleName_In = "AntiDetect_Block_Chrome_UDP_Inbound"

# If Remove switch is set, remove existing rules and exit
if ($Remove) {
    Write-ColorOutput "🗑️ Removing UDP blocking rules..." "Yellow"
    
    # Remove outbound rule
    $existingOut = Get-NetFirewallRule -DisplayName $RuleName_Out -ErrorAction SilentlyContinue
    if ($existingOut) {
        Remove-NetFirewallRule -DisplayName $RuleName_Out
        Write-ColorOutput "✅ Removed outbound UDP block rule" "Green"
    } else {
        Write-ColorOutput "ℹ️ Outbound rule not found" "Cyan"
    }
    
    # Remove inbound rule
    $existingIn = Get-NetFirewallRule -DisplayName $RuleName_In -ErrorAction SilentlyContinue
    if ($existingIn) {
        Remove-NetFirewallRule -DisplayName $RuleName_In
        Write-ColorOutput "✅ Removed inbound UDP block rule" "Green"
    } else {
        Write-ColorOutput "ℹ️ Inbound rule not found" "Cyan"
    }
    
    Write-ColorOutput "✅ UDP blocking disabled - Chrome can now use UDP (WebRTC may leak IP)" "Green"
    exit 0
}

# Auto-detect Chrome path if not provided
if ([string]::IsNullOrEmpty($ChromePath)) {
    Write-ColorOutput "🔍 Auto-detecting Chrome installation..." "Cyan"
    
    $possiblePaths = @(
        "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
    )
    
    foreach ($path in $possiblePaths) {
        if (Test-Path $path) {
            $ChromePath = $path
            Write-ColorOutput "✅ Found Chrome at: $ChromePath" "Green"
            break
        }
    }
    
    if ([string]::IsNullOrEmpty($ChromePath)) {
        Write-ColorOutput "❌ ERROR: Chrome not found in standard locations!" "Red"
        Write-ColorOutput "Please specify Chrome path manually: -ChromePath 'C:\path\to\chrome.exe'" "Yellow"
        exit 1
    }
}

# Verify Chrome path exists
if (-not (Test-Path $ChromePath)) {
    Write-ColorOutput "❌ ERROR: Chrome not found at: $ChromePath" "Red"
    exit 1
}

Write-ColorOutput "`n🔒 Anti-IP-Leak: Creating UDP Firewall Rules" "Cyan"
Write-ColorOutput "================================================" "Cyan"
Write-ColorOutput "Chrome Path: $ChromePath" "White"
Write-ColorOutput "Action: Block all UDP traffic for Chrome" "White"
Write-ColorOutput "Effect: Prevents WebRTC IP leaks at firewall level" "White"
Write-ColorOutput "================================================`n" "Cyan"

# Remove existing rules if they exist
$existingOut = Get-NetFirewallRule -DisplayName $RuleName_Out -ErrorAction SilentlyContinue
if ($existingOut) {
    Write-ColorOutput "🗑️ Removing existing outbound rule..." "Yellow"
    Remove-NetFirewallRule -DisplayName $RuleName_Out
}

$existingIn = Get-NetFirewallRule -DisplayName $RuleName_In -ErrorAction SilentlyContinue
if ($existingIn) {
    Write-ColorOutput "🗑️ Removing existing inbound rule..." "Yellow"
    Remove-NetFirewallRule -DisplayName $RuleName_In
}

# Create outbound UDP blocking rule
try {
    New-NetFirewallRule `
        -DisplayName $RuleName_Out `
        -Description "Block UDP traffic for Chrome to prevent WebRTC IP leaks (AntiDetect Browser)" `
        -Direction Outbound `
        -Action Block `
        -Protocol UDP `
        -Program $ChromePath `
        -Enabled True `
        -Profile Any `
        | Out-Null
    
    Write-ColorOutput "✅ Created OUTBOUND UDP block rule" "Green"
} catch {
    Write-ColorOutput "❌ Failed to create outbound rule: $_" "Red"
    exit 1
}

# Create inbound UDP blocking rule
try {
    New-NetFirewallRule `
        -DisplayName $RuleName_In `
        -Description "Block UDP traffic for Chrome to prevent WebRTC IP leaks (AntiDetect Browser)" `
        -Direction Inbound `
        -Action Block `
        -Protocol UDP `
        -Program $ChromePath `
        -Enabled True `
        -Profile Any `
        | Out-Null
    
    Write-ColorOutput "✅ Created INBOUND UDP block rule" "Green"
} catch {
    Write-ColorOutput "❌ Failed to create inbound rule: $_" "Red"
    # Try to remove the outbound rule we just created
    Remove-NetFirewallRule -DisplayName $RuleName_Out -ErrorAction SilentlyContinue
    exit 1
}

Write-ColorOutput "`n✅ SUCCESS: UDP blocking enabled for Chrome!" "Green"
Write-ColorOutput "================================================" "Cyan"
Write-ColorOutput "🔒 WebRTC IP leaks are now blocked at firewall level" "Green"
Write-ColorOutput "✅ TCP traffic (HTTP/HTTPS/SOCKS proxy) still works" "Green"
Write-ColorOutput "✅ Chrome can browse normally through proxy" "Green"
Write-ColorOutput "❌ UDP traffic (STUN/TURN/WebRTC) is BLOCKED" "Yellow"
Write-ColorOutput "================================================`n" "Cyan"

Write-ColorOutput "ℹ️ To remove these rules later, run:" "Cyan"
Write-ColorOutput "   .\block_udp.ps1 -Remove`n" "White"

# Test: Display the created rules
Write-ColorOutput "📋 Created firewall rules:" "Cyan"
Get-NetFirewallRule -DisplayName $RuleName_Out | Select-Object DisplayName, Direction, Action, Enabled | Format-Table -AutoSize
Get-NetFirewallRule -DisplayName $RuleName_In | Select-Object DisplayName, Direction, Action, Enabled | Format-Table -AutoSize

exit 0
