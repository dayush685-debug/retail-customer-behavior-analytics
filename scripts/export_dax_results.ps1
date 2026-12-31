# Run the DAX measures in the dashboard that is open in Power BI Desktop and save
# the results for src/compare_dax_to_sql.py.
# Usage: powershell -ExecutionPolicy Bypass -File scripts\export_dax_results.ps1 -AdomdPath <dll>
# The DLL is Microsoft.AnalysisServices.AdomdClient.dll, from the NuGet package
# microsoft.analysisservices.adomdclient (net472 folder).
param([Parameter(Mandatory)][string]$AdomdPath)
$ErrorActionPreference = 'Stop'

$measures = 'Recorded Purchase Value', 'Customer Count', 'Average Purchase Amount',
    'Average Review Rating', 'Purchase Value Share %', 'Subscription Customer Count',
    'Subscription %', 'Discounted Purchase %', 'Express Shipping %', 'Repeat Buyer Count'
$columns = 'gender', 'category', 'age_group', 'shipping_type', 'payment_method',
    'purchase_frequency_days', 'subscription_status', 'discount_applied', 'customer_segment'
# Slicer combinations, including one that matches no customers.
$slicers = @(
    @{},
    @{ gender = 'Female' },
    @{ subscription_status = 'Yes' },
    @{ category = 'Clothing'; shipping_type = 'Express' },
    @{ gender = 'Male'; subscription_status = 'No'; category = 'Footwear' },
    @{ gender = 'Female'; subscription_status = 'Yes' }
)

# LoadFrom avoids Add-Type's failure on optional dependencies the DLL does not need here.
[void][Reflection.Assembly]::LoadFrom((Resolve-Path $AdomdPath).Path)
$servers = @(Get-Process msmdsrv -ErrorAction SilentlyContinue)
if ($servers.Count -ne 1) { throw "Open exactly one Power BI Desktop file. Found $($servers.Count)." }
$port = (Get-NetTCPConnection -State Listen -OwningProcess $servers[0].Id | Select-Object -First 1).LocalPort

$connection = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection "Data Source=localhost:$port"
$connection.Open()
try {
    $list = ($measures | ForEach-Object { "`"$_`", [$_]" }) -join ', '
    $results = foreach ($slicer in $slicers) {
        $filters = @($slicer.Keys | ForEach-Object { "TREATAS({`"$($slicer[$_])`"}, customer[$_])" })
        foreach ($column in @($null) + $columns) {
            $parts = @(if ($column) { "customer[$column]" }) + $filters
            # A total is one row; ROW-style output comes from omitting the group column.
            $query = "EVALUATE SUMMARIZECOLUMNS($(($parts + $list) -join ', '))"
            $command = $connection.CreateCommand()
            $command.CommandText = $query
            $reader = $command.ExecuteReader()
            $rows = @(while ($reader.Read()) {
                $row = [ordered]@{}
                for ($i = 0; $i -lt $reader.FieldCount; $i++) {
                    $name = $reader.GetName($i) -replace '^.*\[(.*)\]$', '$1'
                    $row[$name] = $reader.GetValue($i)
                }
                $row
            })
            $reader.Close()
            [ordered]@{ slicer = $slicer; column = $column; rows = $rows }
        }
    }
}
finally { $connection.Close() }

$output = Join-Path $PSScriptRoot '..\data\processed\dax_results.json'
$json = ConvertTo-Json @($results) -Depth 6
[IO.File]::WriteAllText([IO.Path]::GetFullPath($output), $json)
"Saved $(@($results).Count) DAX result sets"
