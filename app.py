<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Production Quality Control Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    colors: {
                        darkbg: '#0F172A',
                        cardbg: '#1E293B',
                        sidebarbg: '#090D16',
                        accent: '#3B82F6'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-darkbg text-slate-100 font-sans antialiased min-h-screen flex flex-col md:flex-row">

    <div class="md:hidden bg-sidebarbg p-4 flex justify-between items-center border-b border-slate-800">
        <span class="font-bold text-lg"><i class="fa-solid fa-chart-line text-blue-500 mr-2"></i> Quality Dashboard</span>
        <button id="mobile-menu-btn" class="text-slate-300 focus:outline-none">
            <i class="fa-solid fa-bars text-xl"></i>
        </button>
    </div>

    <aside id="sidebar" class="w-full md:w-80 bg-sidebarbg border-r border-slate-800 flex flex-col p-4 space-y-6 hidden md:flex shrink-0">
        <div class="hidden md:flex items-center space-x-3 px-2">
            <div class="bg-blue-600 p-2 rounded-lg text-white">
                <i class="fa-solid fa-industry text-xl"></i>
            </div>
            <div>
                <h1 class="font-bold text-base leading-tight">Quality Dashboard</h1>
                <p class="text-xs text-slate-400">Production Control System</p>
            </div>
        </div>

        <div class="bg-cardbg p-4 rounded-xl border border-slate-700/50 space-y-3 shadow-sm">
            <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400">Upload Production Data</label>
            <label class="flex flex-col items-center justify-center border-2 border-dashed border-slate-600 rounded-lg p-4 cursor-pointer hover:border-blue-500 transition">
                <i class="fa-solid fa-cloud-arrow-up text-2xl text-blue-400 mb-1"></i>
                <span class="text-xs text-slate-300 text-center font-medium">CSV, XLSX or XLS</span>
                <input type="file" id="file-uploader" accept=".csv, .xlsx, .xls" class="hidden">
            </label>
            <div id="upload-status" class="text-xs text-emerald-400 font-medium hidden flex items-center">
                <i class="fa-solid fa-circle-check mr-1.5"></i> <span id="record-count-text">Loaded successfully!</span>
            </div>
        </div>

        <div id="mapping-container" class="space-y-3 opacity-50 pointer-events-none transition">
            <div class="text-xs font-semibold uppercase tracking-wider text-slate-400 px-1">Column Mapping Settings</div>
            <div class="bg-cardbg p-3 rounded-xl border border-slate-700/50 space-y-2.5 text-xs">
                <div>
                    <label class="block text-slate-400 mb-1">Unit / Serial No.</label>
                    <select id="map-unit" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
                <div>
                    <label class="block text-slate-400 mb-1">Timestamp</label>
                    <select id="map-ts" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
                <div>
                    <label class="block text-slate-400 mb-1">Station Column</label>
                    <select id="map-stn" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
                <div>
                    <label class="block text-slate-400 mb-1">Result Status Column</label>
                    <select id="map-res" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
                <div>
                    <label class="block text-slate-400 mb-1">Failure Reason Column</label>
                    <select id="map-fail" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
                <div>
                    <label class="block text-slate-400 mb-1">Test Duration Column</label>
                    <select id="map-time" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
                <div>
                    <label class="block text-slate-400 mb-1">Retry Count Column</label>
                    <select id="map-retry" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-slate-200 focus:outline-none focus:border-blue-500"></select>
                </div>
            </div>
        </div>

        <div class="space-y-1 pt-2 border-t border-slate-800">
            <div class="text-xs font-semibold uppercase tracking-wider text-slate-400 px-1 mb-2">Navigation</div>
            
            <button onclick="switchView('yield')" class="nav-btn w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center space-x-2.5 bg-blue-600 text-white shadow-sm" data-target="yield">
                <i class="fa-solid fa-chart-pie w-5 text-center"></i>
                <span>1. Production Yield Dashboard</span>
            </button>

            <div class="space-y-1">
                <button onclick="toggleExpand('operator-exp')" class="w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center justify-between text-slate-300 hover:bg-slate-800">
                    <span class="flex items-center space-x-2.5"><i class="fa-solid fa-user-gear w-5 text-center"></i><span>2. Operator Performance</span></span>
                    <i class="fa-solid fa-chevron-down text-xs text-slate-500"></i>
                </button>
                <div id="operator-exp" class="pl-7 pr-2 py-1 space-y-2 hidden">
                    <label class="block text-xs text-slate-400">Select Parameter</label>
                    <select id="param-op" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-xs text-slate-200"></select>
                    <button onclick="confirmView('operator')" class="w-full bg-blue-600 hover:bg-blue-500 text-white text-xs font-medium py-1.5 rounded transition">Confirm</button>
                </div>
            </div>

            <button onclick="switchView('line')" class="nav-btn w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center space-x-2.5 text-slate-300 hover:bg-slate-800" data-target="line">
                <i class="fa-solid fa-network-wired w-5 text-center"></i>
                <span>3. Manufacturing Line Monitoring</span>
            </button>

            <div class="space-y-1">
                <button onclick="toggleExpand('control-exp')" class="w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center justify-between text-slate-300 hover:bg-slate-800">
                    <span class="flex items-center space-x-2.5"><i class="fa-solid fa-sliders w-5 text-center"></i><span>4. Control Charts & Histograms</span></span>
                    <i class="fa-solid fa-chevron-down text-xs text-slate-500"></i>
                </button>
                <div id="control-exp" class="pl-7 pr-2 py-1 space-y-2 hidden">
                    <label class="block text-xs text-slate-400">Select Parameter</label>
                    <select id="param-cc" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-xs text-slate-200"></select>
                    <button onclick="confirmView('control')" class="w-full bg-blue-600 hover:bg-blue-500 text-white text-xs font-medium py-1.5 rounded transition">Confirm</button>
                </div>
            </div>

            <div class="space-y-1">
                <button onclick="toggleExpand('station-exp')" class="w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center justify-between text-slate-300 hover:bg-slate-800">
                    <span class="flex items-center space-x-2.5"><i class="fa-solid fa-code-compare w-5 text-center"></i><span>5. Compare Station</span></span>
                    <i class="fa-solid fa-chevron-down text-xs text-slate-500"></i>
                </button>
                <div id="station-exp" class="pl-7 pr-2 py-1 space-y-2 hidden">
                    <label class="block text-xs text-slate-400">Select Parameter</label>
                    <select id="param-stn" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-xs text-slate-200"></select>
                    <button onclick="confirmView('station')" class="w-full bg-blue-600 hover:bg-blue-500 text-white text-xs font-medium py-1.5 rounded transition">Confirm</button>
                </div>
            </div>

            <div class="space-y-1">
                <button onclick="toggleExpand('trend-exp')" class="w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center justify-between text-slate-300 hover:bg-slate-800">
                    <span class="flex items-center space-x-2.5"><i class="fa-solid fa-chart-line w-5 text-center"></i><span>6. Trend Monitoring</span></span>
                    <i class="fa-solid fa-chevron-down text-xs text-slate-500"></i>
                </button>
                <div id="trend-exp" class="pl-7 pr-2 py-1 space-y-2 hidden">
                    <label class="block text-xs text-slate-400">Select Parameter</label>
                    <select id="param-trend" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-xs text-slate-200"></select>
                    <button onclick="confirmView('trend')" class="w-full bg-blue-600 hover:bg-blue-500 text-white text-xs font-medium py-1.5 rounded transition">Confirm</button>
                </div>
            </div>

            <div class="space-y-1">
                <button onclick="toggleExpand('pf-exp')" class="w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition flex items-center justify-between text-slate-300 hover:bg-slate-800">
                    <span class="flex items-center space-x-2.5"><i class="fa-solid fa-scale-balanced w-5 text-center"></i><span>7. PASS vs FAIL Comparison</span></span>
                    <i class="fa-solid fa-chevron-down text-xs text-slate-500"></i>
                </button>
                <div id="pf-exp" class="pl-7 pr-2 py-1 space-y-2 hidden">
                    <label class="block text-xs text-slate-400">Select Parameter</label>
                    <select id="param-pf" class="w-full bg-slate-900 border border-slate-700 rounded p-1.5 text-xs text-slate-200"></select>
                    <button onclick="confirmView('pf')" class="w-full bg-blue-600 hover:bg-blue-500 text-white text-xs font-medium py-1.5 rounded transition">Confirm</button>
                </div>
            </div>
        </div>
    </aside>

    <main class="flex-1 p-6 md:p-8 overflow-y-auto">
        <div id="welcome-state" class="flex flex-col items-center justify-center h-full text-center space-y-4 py-20">
            <div class="bg-blue-500/10 text-blue-400 p-4 rounded-2xl border border-blue-500/20">
                <i class="fa-solid fa-file-excel text-4xl"></i>
            </div>
            <h2 class="text-2xl font-bold tracking-tight">Production Quality Control Dashboard</h2>
            <p class="text-slate-400 max-w-md text-sm">Please upload a CSV or XLSX file using the sidebar menu on the left to start exploring analytics.</p>
        </div>

        <div id="dashboard-content" class="space-y-6 hidden">
            
            <div id="view-yield" class="view-panel space-y-6">
                <h2 class="text-2xl font-bold tracking-tight">Production Yield Dashboard</h2>
                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 shadow-sm">
                        <div class="text-xs uppercase tracking-wider text-slate-400 font-medium">Total Tested Units</div>
                        <div id="m-total" class="text-2xl font-extrabold mt-1 text-slate-100">0 pcs</div>
                    </div>
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 shadow-sm">
                        <div class="text-xs uppercase tracking-wider text-slate-400 font-medium">PASSED Units</div>
                        <div class="flex items-baseline justify-between mt-1">
                            <div id="m-passed" class="text-2xl font-extrabold text-emerald-400">0 pcs</div>
                            <span id="m-pass-rate" class="text-sm font-semibold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded">0.0%</span>
                        </div>
                    </div>
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 shadow-sm">
                        <div class="text-xs uppercase tracking-wider text-slate-400 font-medium">FAILED Units</div>
                        <div class="flex items-baseline justify-between mt-1">
                            <div id="m-failed" class="text-2xl font-extrabold text-rose-400">0 pcs</div>
                            <span id="m-fail-rate" class="text-sm font-semibold text-rose-400 bg-rose-500/10 px-2 py-0.5 rounded">0.0%</span>
                        </div>
                    </div>
                </div>

                <hr class="border-slate-800">

                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                        <h3 class="font-bold text-base">Yield Rate Breakdown</h3>
                        <div id="chart-yield-pie" class="w-full h-72"></div>
                        <div class="grid grid-cols-2 gap-4 pt-2">
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Passed Devices</div>
                                <div id="sub-passed" class="text-lg font-bold text-emerald-400 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Failed Devices</div>
                                <div id="sub-failed" class="text-lg font-bold text-rose-400 mt-0.5">0 pcs</div>
                            </div>
                        </div>
                    </div>

                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                        <h3 class="font-bold text-base">Passed Units by Final Attempt</h3>
                        <div id="chart-retry-pie" class="w-full h-72"></div>
                        <div class="grid grid-cols-3 gap-2 pt-2">
                            <div class="bg-slate-900/50 p-2.5 rounded-lg border border-slate-800 text-center">
                                <div class="text-[11px] text-slate-400">First-Attempt</div>
                                <div id="try-1-val" class="text-sm font-bold text-emerald-400 mt-0.5">0 units</div>
                            </div>
                            <div class="bg-slate-900/50 p-2.5 rounded-lg border border-slate-800 text-center">
                                <div class="text-[11px] text-slate-400">Second-Attempt</div>
                                <div id="try-2-val" class="text-sm font-bold text-amber-400 mt-0.5">0 units</div>
                            </div>
                            <div class="bg-slate-900/50 p-2.5 rounded-lg border border-slate-800 text-center">
                                <div class="text-[11px] text-slate-400">3+ Attempts</div>
                                <div id="try-3-val" class="text-sm font-bold text-orange-400 mt-0.5">0 units</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div id="view-operator" class="view-panel space-y-6 hidden">
                <h2 class="text-2xl font-bold tracking-tight">Operator Performance Monitoring</h2>
                <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                    <h3 id="op-title" class="font-bold text-base">Station Distribution & Quartile Breakdown</h3>
                    <div id="chart-operator-box" class="w-full h-96"></div>
                    <div class="pt-4">
                        <h4 class="text-sm font-semibold text-slate-300 mb-3">Device Count per Quartile Range</h4>
                        <div class="grid grid-cols-2 md:grid-cols-5 gap-3">
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Min Count</div>
                                <div id="q-min" class="text-base font-bold text-slate-200 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Q1 or Lower</div>
                                <div id="q-q1" class="text-base font-bold text-slate-200 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Median Count</div>
                                <div id="q-med" class="text-base font-bold text-slate-200 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Q3 or Higher</div>
                                <div id="q-q3" class="text-base font-bold text-slate-200 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800 col-span-2 md:col-span-1">
                                <div class="text-xs text-slate-400">Max Count</div>
                                <div id="q-max" class="text-base font-bold text-slate-200 mt-0.5">0 pcs</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div id="view-line" class="view-panel space-y-6 hidden">
                <h2 class="text-2xl font-bold tracking-tight">Manufacturing Line Monitoring</h2>
                <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                    <h3 class="font-bold text-base">Failure Reason Pareto Chart & Device Count Highlights</h3>
                    <div id="chart-pareto" class="w-full h-96"></div>
                    <div class="pt-2">
                        <h4 class="text-sm font-semibold text-slate-300 mb-3">Device Count by Failure Type</h4>
                        <div id="pareto-metrics-grid" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3"></div>
                    </div>
                </div>
            </div>

            <div id="view-control" class="view-panel space-y-6 hidden">
                <h2 class="text-2xl font-bold tracking-tight">Control Charts & Histograms</h2>
                <div class="grid grid-cols-2 md:grid-cols-5 gap-3">
                    <div class="bg-cardbg p-3.5 rounded-xl border border-slate-700/50"><div class="text-xs text-slate-400">Mean</div><div id="cc-mean" class="text-lg font-bold mt-0.5">0.000</div></div>
                    <div class="bg-cardbg p-3.5 rounded-xl border border-slate-700/50"><div class="text-xs text-slate-400">Std Dev (sigma)</div><div id="cc-std" class="text-lg font-bold mt-0.5">0.000</div></div>
                    <div class="bg-cardbg p-3.5 rounded-xl border border-slate-700/50"><div class="text-xs text-slate-400">UCL (+3sigma)</div><div id="cc-ucl" class="text-lg font-bold text-rose-400 mt-0.5">0.000</div></div>
                    <div class="bg-cardbg p-3.5 rounded-xl border border-slate-700/50"><div class="text-xs text-slate-400">LCL (-3sigma)</div><div id="cc-lcl" class="text-lg font-bold text-rose-400 mt-0.5">0.000</div></div>
                    <div class="bg-cardbg p-3.5 rounded-xl border border-slate-700/50 col-span-2 md:col-span-1"><div class="text-xs text-slate-400">Total Samples</div><div id="cc-samples" class="text-lg font-bold mt-0.5">0 pcs</div></div>
                </div>

                <hr class="border-slate-800">

                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                        <h3 id="cc-chart-title" class="font-bold text-base">1. Control Chart</h3>
                        <div id="chart-control" class="w-full h-72"></div>
                        <div class="grid grid-cols-2 gap-4 pt-2">
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Inside +/-3sigma</div>
                                <div id="cc-in" class="text-base font-bold text-emerald-400 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                                <div class="text-xs text-slate-400">Outside (Outlier)</div>
                                <div id="cc-out" class="text-base font-bold text-rose-400 mt-0.5">0 pcs</div>
                            </div>
                        </div>
                    </div>

                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                        <h3 id="hist-chart-title" class="font-bold text-base">2. Histogram & Sigma Tiers</h3>
                        <div id="chart-histogram" class="w-full h-72"></div>
                        <div class="grid grid-cols-3 gap-2 pt-2">
                            <div class="bg-slate-900/50 p-2.5 rounded-lg border border-slate-800 text-center">
                                <div class="text-[11px] text-slate-400">Low (&lt; -1.5&sigma;)</div>
                                <div id="tier-low" class="text-sm font-bold text-amber-400 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-2.5 rounded-lg border border-slate-800 text-center">
                                <div class="text-[11px] text-slate-400">Core (&plusmn;1.5&sigma;)</div>
                                <div id="tier-mid" class="text-sm font-bold text-emerald-400 mt-0.5">0 pcs</div>
                            </div>
                            <div class="bg-slate-900/50 p-2.5 rounded-lg border border-slate-800 text-center">
                                <div class="text-[11px] text-slate-400">High (&gt; +1.5&sigma;)</div>
                                <div id="tier-high" class="text-sm font-bold text-amber-400 mt-0.5">0 pcs</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div id="view-station" class="view-panel space-y-6 hidden">
                <h2 class="text-2xl font-bold tracking-tight">Compare Station Analysis</h2>
                <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                    <h3 id="stn-box-title" class="font-bold text-base">Station Distribution</h3>
                    <div id="chart-station-box" class="w-full h-96"></div>
                    <div class="pt-4 space-y-3">
                        <h4 class="text-sm font-semibold text-slate-300">Station Summary Statistics Table</h4>
                        <div class="overflow-x-auto rounded-lg border border-slate-800">
                            <table id="table-station-summary" class="w-full text-left text-sm text-slate-300">
                                <thead class="bg-slate-900 text-xs uppercase text-slate-400 border-b border-slate-800"></thead>
                                <tbody class="divide-y divide-slate-800"></tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>

            <div id="view-trend" class="view-panel space-y-6 hidden">
                <h2 class="text-2xl font-bold tracking-tight">Trend / Tendency Monitoring</h2>
                <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                    <h3 id="trend-title" class="font-bold text-base">Trend Monitoring</h3>
                    <div id="chart-trend" class="w-full h-96"></div>
                    <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800 inline-block">
                        <div class="text-xs text-slate-400">Total Analyzed Samples for Trend</div>
                        <div id="trend-count" class="text-base font-bold text-slate-200 mt-0.5">0 pcs</div>
                    </div>
                </div>
            </div>

            <div id="view-pf" class="view-panel space-y-6 hidden">
                <h2 class="text-2xl font-bold tracking-tight">PASS vs FAIL Unit Comparison</h2>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                        <h3 class="font-bold text-base">Violin Distribution</h3>
                        <div id="chart-pf-violin" class="w-full h-80"></div>
                    </div>
                    <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                        <h3 class="font-bold text-base">Overlay Histogram</h3>
                        <div id="chart-pf-hist" class="w-full h-80"></div>
                    </div>
                </div>
                <div class="bg-cardbg p-5 rounded-xl border border-slate-700/50 space-y-4 shadow-sm">
                    <div id="pf-breakdown-metric" class="bg-slate-900/50 p-3 rounded-lg border border-slate-800 inline-block text-sm font-semibold"></div>
                    <h3 class="text-sm font-semibold text-slate-300 pt-2">Detailed Statistical Comparison Table</h3>
                    <div class="overflow-x-auto rounded-lg border border-slate-800">
                        <table id="table-pf-summary" class="w-full text-left text-sm text-slate-300">
                            <thead class="bg-slate-900 text-xs uppercase text-slate-400 border-b border-slate-800"></thead>
                            <tbody class="divide-y divide-slate-800"></tbody>
                        </table>
                    </div>
                </div>
            </div>

        </div>
    </main>

    <script>
        let globalData = [];
        let globalColumns = [];
        let numericColumns = [];
        let activeView = 'yield';

        // Mapping configuration state
        const mappingKeys = {
            unit: ['serial', 'sn', 'unit', 'meter', 'barcode', 'id'],
            ts: ['time', 'date', 'timestamp'],
            stn: ['station', 'ate', 'line', 'tester', 'stn'],
            res: ['result', 'status', 'pass', 'judge', 'outcome'],
            fail: ['fail', 'reason', 'symptom', 'error', 'item', 'failed'],
            time: ['duration', 'testtime', 'sec', 'timesec', 'elapsed'],
            retry: ['retry', 'attempt', 'try', 'count']
        };

        const excludeKeywords = ['station', 'stn', 'ate', 'id', 'index', 'serial', 'retry', 'attempt', 'unnamed'];

        // Mobile Menu Toggle
        document.getElementById('mobile-menu-btn').addEventListener('click', () => {
            const sidebar = document.getElementById('sidebar');
            sidebar.classList.toggle('hidden');
        });

        function toggleExpand(id) {
            const el = document.getElementById(id);
            el.classList.toggle('hidden');
        }

        // Plotly Template Dark Theme
        const darkLayoutConfig = {
            template: 'plotly_dark',
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#FFFFFF', size: 12 },
            legend: { font: { color: '#FFFFFF' } },
            margin: { t: 40, r: 20, b: 40, l: 50 }
        };

        function guessColumn(cols, keywords) {
            for (let kw of keywords) {
                for (let col of cols) {
                    let clean = col.toLowerCase().replace(/[_ \-]/g, '');
                    if (clean.includes(kw.toLowerCase())) return col;
                }
            }
            return null;
        }

        // Handle File Upload via SheetJS
        document.getElementById('file-uploader').addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (!file) return;

            const reader = new FileReader();
            const isCsv = file.name.endsWith('.csv');

            reader.onload = function(evt) {
                try {
                    let data = evt.target.result;
                    let workbook;
                    if (isCsv) {
                        workbook = XLSX.read(data, { type: 'binary' });
                    } else {
                        workbook = XLSX.read(new Uint8Array(data), { type: 'array' });
                    }
                    const sheetName = workbook.SheetNames.includes("ProductionData") ? "ProductionData" : workbook.SheetNames[0];
                    const worksheet = workbook.Sheets[sheetName];
                    globalData = XLSX.utils.sheet_to_json(worksheet, { defval: "" });

                    if (globalData.length === 0) {
                        alert("The uploaded file is empty.");
                        return;
                    }

                    globalColumns = Object.keys(globalData[0]);
                    setupMappingDropdowns();
                    processAndRenderDashboard();

                    document.getElementById('upload-status').classList.remove('hidden');
                    document.getElementById('record-count-text').innerText = `Loaded ${globalData.length.toLocaleString()} records successfully!`;
                    document.getElementById('mapping-container').classList.remove('opacity-50', 'pointer-events-none');
                    document.getElementById('welcome-state').classList.add('hidden');
                    document.getElementById('dashboard-content').classList.remove('hidden');
                } catch (err) {
                    alert(`Failed to load file: ${err.message}`);
                }
            };

            if (isCsv) {
                reader.readAsBinaryString(file);
            } else {
                reader.readAsArrayBuffer(file);
            }
        });

        function setupMappingDropdowns() {
            const mapFields = ['unit', 'ts', 'stn', 'res', 'fail', 'time', 'retry'];
            mapFields.forEach(field => {
                const select = document.getElementById(`map-${field}`);
                select.innerHTML = '<option value="">-- None --</option>';
                globalColumns.forEach(col => {
                    let opt = document.createElement('option');
                    opt.value = col;
                    opt.innerText = col;
                    select.appendChild(opt);
                });

                // Auto-select best guess
                let defaultCol = guessColumn(globalColumns, mappingKeys[field]);
                if (defaultCol) select.value = defaultCol;
                select.onchange = () => processAndRenderDashboard();
            });

            // Identify numeric columns
            numericColumns = globalColumns.filter(col => {
                let lower = col.toLowerCase();
                if (excludeKeywords.some(kw => lower.includes(kw))) return false;
                // Check if at least some values are numeric
                return globalData.some(row => !isNaN(parseFloat(row[col])) && row[col] !== "");
            });
            if (numericColumns.length === 0) {
                numericColumns = globalColumns.filter(col => globalData.some(row => !isNaN(parseFloat(row[col]))));
            }

            // Populate parameter dropdowns
            ['param-op', 'param-cc', 'param-stn', 'param-trend', 'param-pf'].forEach(id => {
                const sel = document.getElementById(id);
                sel.innerHTML = '';
                numericColumns.forEach(col => {
                    let opt = document.createElement('option');
                    opt.value = col;
                    opt.innerText = col;
                    sel.appendChild(opt);
                });
            });
        }

        function getMapping() {
            return {
                unit: document.getElementById('map-unit').value,
                ts: document.getElementById('map-ts').value,
                stn: document.getElementById('map-stn').value,
                res: document.getElementById('map-res').value,
                fail: document.getElementById('map-fail').value,
                time: document.getElementById('map-time').value,
                retry: document.getElementById('map-retry').value
            };
        }

        function processAndRenderDashboard() {
            const mapping = getMapping();

            // Enrich dataset with calculated helper properties
            globalData.forEach(row => {
                // Pass/Fail Group
                if (mapping.res && row[mapping.res] !== undefined) {
                    let val = String(row[mapping.res]).toUpperCase();
                    row.__Pass_Fail_Group = (val.includes('PASS') || val.includes('OK') || val === '1' || val.includes('SUCCESS')) ? 'PASSED' : 'FAILED';
                } else {
                    row.__Pass_Fail_Group = 'PASSED';
                }

                // Attempt Number logic
                if (mapping.retry && row[mapping.retry] !== undefined && !isNaN(row[mapping.retry])) {
                    let rVal = parseFloat(row[mapping.retry]);
                    let colName = mapping.retry.toLowerCase();
                    row.__Attempt_Number = colName.includes('retry') ? rVal + 1 : rVal;
                } else {
                    row.__Attempt_Number = NaN;
                }
            });

            // If no retry column, infer via unit repetition
            if (!mapping.retry && mapping.unit) {
                let counts = {};
                globalData.forEach(row => {
                    let u = row[mapping.unit];
                    if (u !== undefined && u !== '') {
                        counts[u] = (counts[u] || 0) + 1;
                        row.__Attempt_Number = counts[u];
                    } else {
                        row.__Attempt_Number = 1;
                    }
                });
            }

            renderActiveView();
        }

        function switchView(viewName) {
            activeView = viewName;
            document.querySelectorAll('.view-panel').forEach(p => p.classList.add('hidden'));
            document.getElementById(`view-${viewName}`).classList.remove('hidden');

            document.querySelectorAll('.nav-btn').forEach(b => {
                b.classList.remove('bg-blue-600', 'text-white');
                b.classList.add('text-slate-300', 'hover:bg-slate-800');
            });
            const activeBtn = document.querySelector(`[data-target="${viewName}"]`);
            if (activeBtn) {
                activeBtn.classList.remove('text-slate-300', 'hover:bg-slate-800');
                activeBtn.classList.add('bg-blue-600', 'text-white');
            }

            renderActiveView();
        }

        function confirmView(viewName) {
            switchView(viewName);
            // Close mobile sidebar if open
            if (window.innerWidth < 768) {
                document.getElementById('sidebar').classList.add('hidden');
            }
        }

        function renderActiveView() {
            if (globalData.length === 0) return;

            if (activeView === 'yield') renderYieldDashboard();
            else if (activeView === 'operator') renderOperatorPerformance();
            else if (activeView === 'line') renderManufacturingLine();
            else if (activeView === 'control') renderControlCharts();
            else if (activeView === 'station') renderCompareStation();
            else if (activeView === 'trend') renderTrendMonitoring();
            else if (activeView === 'pf') renderPassFailComparison();
        }

        // --- VIEW 1 RENDERER ---
        function renderYieldDashboard() {
            const total = globalData.length;
            const passed = globalData.filter(r => r.__Pass_Fail_Group === 'PASSED');
            const failed = globalData.filter(r => r.__Pass_Fail_Group === 'FAILED');

            const passRate = total > 0 ? (passed.length / total * 100).toFixed(1) : 0;
            const failRate = total > 0 ? (failed.length / total * 100).toFixed(1) : 0;

            document.getElementById('m-total').innerText = `${total.toLocaleString()} pcs`;
            document.getElementById('m-passed').innerText = `${passed.length.toLocaleString()} pcs`;
            document.getElementById('m-pass-rate').innerText = `${passRate}%`;
            document.getElementById('m-failed').innerText = `${failed.length.toLocaleString()} pcs`;
            document.getElementById('m-fail-rate').innerText = `${failRate}%`;

            document.getElementById('sub-passed').innerText = `${passed.length.toLocaleString()} pcs`;
            document.getElementById('sub-failed').innerText = `${failed.length.toLocaleString()} pcs`;

            // Yield Pie Chart
            Plotly.newPlot('chart-yield-pie', [{
                values: [passed.length > 0 ? passed.length : 1, failed.length],
                labels: ['PASSED', 'FAILED'],
                type: 'pie',
                hole: 0.4,
                marker: { colors: ['#2ECC71', '#E74C3C'] },
                textinfo: 'label+percent+value',
                textfont: { color: '#FFFFFF', size: 13 }
            }], { ...darkLayoutConfig, height: 280, showlegend: false }, { responsive: true });

            // Attempt Breakdown
            let t1 = 0, t2 = 0, t3plus = 0;
            passed.forEach(r => {
                let att = Math.round(r.__Attempt_Number);
                if (att === 1) t1++;
                else if (att === 2) t2++;
                else if (att >= 3) t3plus++;
                else t1++; // Default fallback
            });

            const validRetryTotal = t1 + t2 + t3plus;
            document.getElementById('try-1-val').innerText = `${t1.toLocaleString()} units`;
            document.getElementById('try-2-val').innerText = `${t2.toLocaleString()} units`;
            document.getElementById('try-3-val').innerText = `${t3plus.toLocaleString()} units`;

            Plotly.newPlot('chart-retry-pie', [{
                values: [t1, t2, t3plus],
                labels: ['Passed on Attempt 1', 'Passed on Attempt 2', 'Passed on Attempt 3 or Later'],
                type: 'pie',
                marker: { colors: ['#27AE60', '#F1C40F', '#E67E22'] },
                textinfo: 'label+percent+value',
                textposition: 'inside'
            }], { ...darkLayoutConfig, height: 280, showlegend: false }, { responsive: true });
        }

        // --- VIEW 2 RENDERER ---
        function renderOperatorPerformance() {
            const param = document.getElementById('param-op').value;
            if (!param) return;

            const mapping = getMapping();
            const stnCol = mapping.stn || globalColumns[0];

            let values = [];
            let dataPoints = globalData.map(r => {
                let v = parseFloat(r[param]);
                if (!isNaN(v)) {
                    values.push(v);
                    return { station: String(r[stnCol] || 'Unknown'), val: v };
                }
                return null;
            }).filter(Boolean);

            if (values.length === 0) return;

            // Box Plot by Station
            let stations = [...new Set(dataPoints.map(d => d.station))];
            let traces = stations.map(stn => {
                let stnVals = dataPoints.filter(d => d.station === stn).map(d => d.val);
                return {
                    y: stnVals,
                    name: stn,
                    type: 'box',
                    boxpoints: 'all',
                    jitter: 0.3,
                    pointpos: -1.8
                };
            });

            Plotly.newPlot('chart-operator-box', traces, {
                ...darkLayoutConfig,
                height: 380,
                yaxis: { title: param },
                xaxis: { title: 'Station' }
            }, { responsive: true });

            // Quartile statistics calculations
            values.sort((a, b) => a - b);
            const min = values[0];
            const max = values[values.length - 1];
            const q1 = quantile(values, 0.25);
            const med = quantile(values, 0.50);
            const q3 = quantile(values, 0.75);

            document.getElementById('q-min').innerText = `${values.filter(v => v === min).length} pcs (Val: ${min.toFixed(2)})`;
            document.getElementById('q-q1').innerText = `${values.filter(v => v <= q1).length.toLocaleString()} pcs`;
            document.getElementById('q-med').innerText = `${values.filter(v => v <= med).length.toLocaleString()} pcs (Med: ${med.toFixed(2)})`;
            document.getElementById('q-q3').innerText = `${values.filter(v => v >= q3).length.toLocaleString()} pcs`;
            document.getElementById('q-max').innerText = `${values.filter(v => v === max).length} pcs (Val: ${max.toFixed(2)})`;
        }

        // --- VIEW 3 RENDERER ---
        function renderManufacturingLine() {
            const mapping = getMapping();
            const failCol = mapping.fail || guessColumn(globalColumns, ['fail', 'reason', 'error', 'symptom']);

            if (!failCol) {
                document.getElementById('chart-pareto').innerHTML = '<div class="text-center text-slate-400 py-20">Failure column not mapped.</div>';
                return;
            }

            const invalidFails = ['N/A', 'NONE', 'PASSED', 'PASS', 'OK', '0', 'NAN', 'TRUE', 'FALSE', ''];
            let failCounts = {};
            let totalFails = 0;

            globalData.forEach(r => {
                let f = String(r[failCol] || '').trim();
                if (f !== '' && !invalidFails.includes(f.toUpperCase())) {
                    failCounts[f] = (failCounts[f] || 0) + 1;
                    totalFails++;
                }
            });

            let sortedFails = Object.keys(failCounts).map(k => ({ reason: k, count: failCounts[k] }))
                                    .sort((a, b) => b.count - a.count);

            if (sortedFails.length === 0) {
                document.getElementById('chart-pareto').innerHTML = '<div class="text-center text-slate-400 py-20">No failure records found.</div>';
                document.getElementById('pareto-metrics-grid').innerHTML = '';
                return;
            }

            let reasons = sortedFails.map(d => d.reason).reverse();
            let counts = sortedFails.map(d => d.count).reverse();

            Plotly.newPlot('chart-pareto', [{
                x: counts,
                y: reasons,
                type: 'bar',
                orientation: 'h',
                marker: { color: counts, colorscale: 'Reds' },
                text: counts,
                textposition: 'outside'
            }], {
                ...darkLayoutConfig,
                height: Math.max(350, sortedFails.length * 40),
                xaxis: { title: 'Count' },
                coloraxis: { showscale: false }
            }, { responsive: true });

            // Metrics grid
            let gridHtml = '';
            sortedFails.forEach(d => {
                let pct = (d.count / totalFails * 100).toFixed(1);
                gridHtml += `
                    <div class="bg-slate-900/50 p-3 rounded-lg border border-slate-800">
                        <div class="text-xs text-slate-400 truncate" title="${d.reason}">${d.reason}</div>
                        <div class="text-base font-bold text-slate-200 mt-0.5">${d.count.toLocaleString()} pcs <span class="text-xs font-normal text-slate-400">(${pct}%)</span></div>
                    </div>
                `;
            });
            document.getElementById('pareto-metrics-grid').innerHTML = gridHtml;
        }

        // --- VIEW 4 RENDERER ---
        function renderControlCharts() {
            const param = document.getElementById('param-cc').value;
            if (!param) return;

            let values = [];
            globalData.forEach(r => {
                let v = parseFloat(r[param]);
                if (!isNaN(v)) values.push(v);
            });

            if (values.length === 0) return;

            const n = values.length;
            const mean = values.reduce((a, b) => a + b, 0) / n;
            const variance = values.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / (n > 1 ? n - 1 : 1);
            const std = Math.sqrt(variance);
            const ucl = mean + 3 * std;
            const lcl = mean - 3 * std;

            document.getElementById('cc-mean').innerText = mean.toFixed(3);
            document.getElementById('cc-std').innerText = std.toFixed(3);
            document.getElementById('cc-ucl').innerText = ucl.toFixed(3);
            document.getElementById('cc-lcl').innerText = lcl.toFixed(3);
            document.getElementById('cc-samples',).innerText = `${n.toLocaleString()} pcs`;

            // Control Chart Scatter
            Plotly.newPlot('chart-control', [{
                y: values,
                mode: 'markers',
                marker: { color: '#3498DB', size: 6 },
                name: 'Value'
            }], {
                ...darkLayoutConfig,
                height: 260,
                shapes: [
                    { type: 'line', x0: 0, x1: 1, xref: 'paper', y0: mean, y1: mean, line: { color: '#2ECC71', width: 2 } },
                    { type: 'line', x0: 0, x1: 1, xref: 'paper', y0: ucl, y1: ucl, line: { color: '#E74C3C', width: 2, dash: 'dash' } },
                    { type: 'line', x0: 0, x1: 1, xref: 'paper', y0: lcl, y1: lcl, line: { color: '#E74C3C', width: 2, dash: 'dash' } }
                ]
            }, { responsive: true });

            const inBound = values.filter(v => v >= lcl && v <= ucl).length;
            const outBound = n - inBound;
            document.getElementById('cc-in').innerText = `${inBound.toLocaleString()} pcs (${(inBound/n*100).toFixed(1)}%)`;
            document.getElementById('cc-out').innerText = `${outBound.toLocaleString()} pcs (${(outBound/n*100).toFixed(1)}%)`;

            // Histogram & Sigma Tiers
            Plotly.newPlot('chart-histogram', [{
                x: values,
                type: 'histogram',
                histnorm: 'probability density',
                marker: { color: '#8E44AD' },
                opacity: 0.65,
                name: 'Histogram'
            }], {
                ...darkLayoutConfig,
                height: 260
            }, { responsive: true });

            const low15 = mean - 1.5 * std;
            const high15 = mean + 1.5 * std;
            const cntLow = values.filter(v => v < low15).length;
            const cntMid = values.filter(v => v >= low15 && v <= high15).length;
            const cntHigh = values.filter(v => v > high15).length;

            document.getElementById('tier-low').innerText = `${cntLow.toLocaleString()} pcs (${(cntLow/n*100).toFixed(1)}%)`;
            document.getElementById('tier-mid').innerText = `${cntMid.toLocaleString()} pcs (${(cntMid/n*100).toFixed(1)}%)`;
            document.getElementById('tier-high').innerText = `${cntHigh.toLocaleString()} pcs (${(cntHigh/n*100).toFixed(1)}%)`;
        }

        // --- VIEW 5 RENDERER ---
        function renderCompareStation() {
            const param = document.getElementById('param-stn').value;
            if (!param) return;

            const mapping = getMapping();
            const stnCol = mapping.stn || globalColumns[0];

            let stations = [...new Set(globalData.map(r => String(r[stnCol] || 'Unknown')))];
            let traces = stations.map(stn => {
                let stnVals = globalData.filter(r => String(r[stnCol] || 'Unknown') === stn)
                                         .map(r => parseFloat(r[param]))
                                         .filter(v => !isNaN(v));
                return { y: stnVals, name: stn, type: 'box', boxpoints: 'all' };
            });

            Plotly.newPlot('chart-station-box', traces, { ...darkLayoutConfig, height: 380 }, { responsive: true });

            // Summary Table Generation
            let tableData = stations.map(stn => {
                let vals = globalData.filter(r => String(r[stnCol] || 'Unknown') === stn)
                                     .map(r => parseFloat(r[param]))
                                     .filter(v => !isNaN(v));
                vals.sort((a,b) => a - b);
                let count = vals.length;
                if (count === 0) return null;
                let sum = vals.reduce((a,b) => a + b, 0);
                let mean = sum / count;
                let std = Math.sqrt(vals.reduce((a,b) => a + Math.pow(b - mean, 2), 0) / (count > 1 ? count - 1 : 1));
                return {
                    Station: stn,
                    Count: count,
                    Mean: mean.toFixed(3),
                    Std: std.toFixed(3),
                    Min: vals[0].toFixed(3),
                    Q1: quantile(vals, 0.25).toFixed(3),
                    Median: quantile(vals, 0.50).toFixed(3),
                    Q3: quantile(vals, 0.75).toFixed(3),
                    Max: vals[vals.length - 1].toFixed(3)
                };
            }).filter(Boolean);

            renderTable('table-station-summary', tableData);
        }

        // --- VIEW 6 RENDERER ---
        function renderTrendMonitoring() {
            const param = document.getElementById('param-trend').value;
            const mapping = getMapping();
            const tsCol = mapping.ts;

            if (!param || !tsCol) {
                document.getElementById('chart-trend').innerHTML = '<div class="text-center text-slate-400 py-20">Select valid parameter and ensure timestamp is mapped.</div>';
                return;
            }

            const stnCol = mapping.stn;
            let validRows = globalData.filter(r => r[tsCol] !== undefined && !isNaN(parseFloat(r[param])));
            
            // Sort by timestamp
            validRows.sort((a, b) => new Date(a[tsCol]) - new Date(b[tsCol]));

            let seriesMap = {};
            validRows.forEach(r => {
                let stn = stnCol ? String(r[stnCol] || 'Unknown') : 'Overall';
                if (!seriesMap[stn]) seriesMap[stn] = { x: [], y: [] };
                seriesMap[stn].x.push(r[tsCol]);
                seriesMap[stn].y.push(parseFloat(r[param]));
            });

            let traces = Object.keys(seriesMap).map(stn => ({
                x: seriesMap[stn].x,
                y: seriesMap[stn].y,
                mode: 'lines+markers',
                name: stn
            }));

            Plotly.newPlot('chart-trend', traces, { ...darkLayoutConfig, height: 380, xaxis: { title: 'Timestamp' }, yaxis: { title: param } }, { responsive: true });
            document.getElementById('trend-count').innerText = `${validRows.length.toLocaleString()} pcs`;
        }

        // --- VIEW 7 RENDERER ---
        function renderPassFailComparison() {
            const param = document.getElementById('param-pf').value;
            if (!param) return;

            let passVals = [], failVals = [];
            globalData.forEach(r => {
                let v = parseFloat(r[param]);
                if (!isNaN(v)) {
                    if (r.__Pass_Fail_Group === 'PASSED') passVals.push(v);
                    else failVals.push(v);
                }
            });

            // Violin Plot
            Plotly.newPlot('chart-pf-violin', [
                { y: passVals, type: 'violin', name: 'PASSED', box: { visible: true }, points: 'all', marker: { color: '#2ECC71' } },
                { y: failVals, type: 'violin', name: 'FAILED', box: { visible: true }, points: 'all', marker: { color: '#E74C3C' } }
            ], { ...darkLayoutConfig, height: 320, showlegend: false }, { responsive: true });

            // Histogram Overlay
            Plotly.newPlot('chart-pf-hist', [
                { x: passVals, type: 'histogram', histnorm: 'probability density', name: 'PASSED', marker: { color: '#2ECC71' }, opacity: 0.6 },
                { x: failVals, type: 'histogram', histnorm: 'probability density', name: 'FAILED', marker: { color: '#E74C3C' }, opacity: 0.6 }
            ], { ...darkLayoutConfig, height: 320, barmode: 'overlay' }, { responsive: true });

            document.getElementById('pf-breakdown-metric').innerText = `Pass: ${passVals.length.toLocaleString()} pcs | Fail: ${failVals.length.toLocaleString()} pcs`;

            // Statistical Comparison Table
            let pfSummaryData = [
                computeStatSummary('PASSED', passVals),
                computeStatSummary('FAILED', failVals)
            ].filter(Boolean);

            renderTable('table-pf-summary', pfSummaryData);
        }

        // Helper Statistics Utilities
        function quantile(arr, q) {
            const pos = (arr.length - 1) * q;
            const base = Math.floor(pos);
            const rest = pos - base;
            if (arr[base + 1] !== undefined) {
                return arr[base] + rest * (arr[base + 1] - arr[base]);
            } else {
                return arr[base];
            }
        }

        function computeStatSummary(groupName, vals) {
            if (vals.length === 0) return null;
            vals.sort((a,b) => a - b);
            let count = vals.length;
            let sum = vals.reduce((a,b) => a + b, 0);
            let mean = sum / count;
            let std = Math.sqrt(vals.reduce((a,b) => a + Math.pow(b - mean, 2), 0) / (count > 1 ? count - 1 : 1));
            return {
                'Pass_Fail_Group': groupName,
                Count: count,
                Mean: mean.toFixed(3),
                Std: std.toFixed(3),
                Min: vals[0].toFixed(3),
                Q1: quantile(vals, 0.25).toFixed(3),
                Median: quantile(vals, 0.50).toFixed(3),
                Q3: quantile(vals, 0.75).toFixed(3),
                Max: vals[vals.length - 1].toFixed(3)
            };
        }

        function renderTable(tableId, data) {
            const table = document.getElementById(tableId);
            const thead = table.querySelector('thead');
            const tbody = table.querySelector('tbody');

            thead.innerHTML = '';
            tbody.innerHTML = '';

            if (data.length === 0) return;

            let cols = Object.keys(data[0]);
            let headerRow = document.createElement('tr');
            cols.forEach(c => {
                let th = document.createElement('th');
                th.className = 'px-4 py-3 font-semibold';
                th.innerText = c.replace(/_/g, ' ');
                headerRow.appendChild(th);
            });
            thead.appendChild(headerRow);

            data.forEach(row => {
                let tr = document.createElement('tr');
                tr.className = 'hover:bg-slate-800/50 transition';
                cols.forEach(c => {
                    let td = document.createElement('td');
                    td.className = 'px-4 py-2.5 text-slate-300';
                    td.innerText = row[c];
                    tr.appendChild(td);
                });
                tbody.appendChild(tr);
            });
        }
    </script>
</body>
</html>
