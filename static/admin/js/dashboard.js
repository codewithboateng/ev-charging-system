/**
 * LUMINA-STYLE DASHBOARD JAVASCRIPT
 * Handles Chart.js initialization and interactive features
 */

document.addEventListener("DOMContentLoaded", function () {

    // ============================================
    // CHART.JS INITIALIZATION
    // ============================================

    const ctx = document.getElementById("sessionsChart");

    if (ctx) {
        // Get data from Django context (injected as JSON in template)
        let dashboardData = { chart: {} };

        const dataScript = document.getElementById('dashboard-data');
        if (dataScript) {
            try {
                dashboardData = JSON.parse(dataScript.textContent);
            } catch (e) {
                console.warn('Failed to parse dashboard data, using defaults');
            }
        }

        const chartByPeriod = dashboardData.chart || {};

        const DEFAULT_PERIOD = 'week';

        function getPeriodData(period) {
            return chartByPeriod[period] || chartByPeriod[DEFAULT_PERIOD] || { labels: [], internal: [], external: [] };
        }

        const defaultChart = getPeriodData(DEFAULT_PERIOD);
        const labels = defaultChart.labels;
        const internalData = defaultChart.internal;
        const externalData = defaultChart.external;

        const chartData = {
            labels: labels,
            datasets: [
                {
                    label: 'Internal Drivers',
                    data: internalData,
                    backgroundColor: 'rgba(79, 70, 229, 0.1)',
                    borderColor: 'rgba(79, 70, 229, 1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    pointBackgroundColor: 'rgba(79, 70, 229, 1)',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                },
                {
                    label: 'External Drivers',
                    data: externalData,
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderColor: 'rgba(16, 185, 129, 1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    pointBackgroundColor: 'rgba(16, 185, 129, 1)',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                }
            ]
        };

        // Create gradients
        const gradientInternal = ctx.getContext('2d').createLinearGradient(0, 0, 0, 400);
        gradientInternal.addColorStop(0, 'rgba(79, 70, 229, 0.2)');
        gradientInternal.addColorStop(1, 'rgba(79, 70, 229, 0)');

        const gradientExternal = ctx.getContext('2d').createLinearGradient(0, 0, 0, 400);
        gradientExternal.addColorStop(0, 'rgba(16, 185, 129, 0.2)');
        gradientExternal.addColorStop(1, 'rgba(16, 185, 129, 0)');

        const chartConfig = {
            type: 'line',
            data: chartData,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                        align: 'end',
                        labels: {
                            usePointStyle: true,
                            boxWidth: 8,
                            padding: 20,
                            font: {
                                size: 12,
                                weight: '600',
                                family: "'Inter', sans-serif"
                            },
                            color: '#6B7280'
                        }
                    },
                    tooltip: {
                        backgroundColor: '#1F2937',
                        titleColor: '#F9FAFB',
                        bodyColor: '#F9FAFB',
                        padding: 12,
                        cornerRadius: 8,
                        displayColors: true,
                        boxPadding: 4,
                        titleFont: {
                            size: 13,
                            family: "'Inter', sans-serif",
                            weight: '600'
                        },
                        bodyFont: {
                            size: 12,
                            family: "'Inter', sans-serif"
                        },
                        callbacks: {
                            label: function (context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += context.parsed.y + ' sessions';
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            display: false,
                            drawBorder: false
                        },
                        ticks: {
                            font: {
                                size: 11,
                                weight: '500',
                                family: "'Inter', sans-serif"
                            },
                            color: '#9CA3AF',
                            padding: 10
                        }
                    },
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: '#F3F4F6',
                            drawBorder: false,
                            borderDash: [4, 4]
                        },
                        ticks: {
                            font: {
                                size: 11,
                                weight: '500',
                                family: "'Inter', sans-serif"
                            },
                            color: '#9CA3AF',
                            padding: 10,
                            callback: function (value) {
                                return value;
                            }
                        },
                        border: {
                            display: false
                        }
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                elements: {
                    line: {
                        tension: 0.4
                    },
                    point: {
                        radius: 0,
                        hoverRadius: 6,
                        hitRadius: 20
                    }
                }
            }
        };

        // Apply gradients to datasets
        chartData.datasets[0].backgroundColor = gradientInternal;
        chartData.datasets[0].borderColor = '#4F46E5';
        chartData.datasets[0].borderWidth = 2;
        chartData.datasets[0].pointBackgroundColor = '#4F46E5';

        chartData.datasets[1].backgroundColor = gradientExternal;
        chartData.datasets[1].borderColor = '#10B981';
        chartData.datasets[1].borderWidth = 2;
        chartData.datasets[1].pointBackgroundColor = '#10B981';

        const sessionsChart = new Chart(ctx, chartConfig);

        // ============================================
        // CHART FILTER BUTTONS
        // ============================================

        const filterButtons = document.querySelectorAll('.btn-filter');

        filterButtons.forEach(button => {
            button.addEventListener('click', function () {
                // Remove active class from all buttons
                filterButtons.forEach(btn => btn.classList.remove('active'));

                // Add active class to clicked button
                this.classList.add('active');

                // Get the selected period
                const period = this.getAttribute('data-period');

                // Update chart data based on period
                updateChartData(sessionsChart, period);
            });
        });

        /**
         * Update chart data based on selected time period
         */
        function updateChartData(chart, period) {
            const periodData = getPeriodData(period);
            if (!periodData.labels || !periodData.internal || !periodData.external) {
                return;
            }

            chart.data.labels = periodData.labels;
            chart.data.datasets[0].data = periodData.internal;
            chart.data.datasets[1].data = periodData.external;
            chart.update('active');
        }
    }

    // ============================================
    // REAL-TIME UPDATES (Optional)
    // ============================================

    /**
     * This function can be used to fetch updated dashboard data
     * from the backend at regular intervals
     */
    function refreshDashboardData() {
        // Example: Fetch updated data from Django backend
        // fetch('/admin/dashboard/api/stats/')
        //     .then(response => response.json())
        //     .then(data => {
        //         updateKPICards(data);
        //         updateRecentSessions(data);
        //         updateStationPerformance(data);
        //     })
        //     .catch(error => console.error('Error fetching dashboard data:', error));
    }

    // Optional: Auto-refresh every 5 minutes
    // setInterval(refreshDashboardData, 300000);

    // ============================================
    // ANIMATION ON SCROLL (Optional Enhancement)
    // ============================================

    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    // Observe all cards for fade-in animation
    document.querySelectorAll('.card, .kpi-card, .payment-card').forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(card);
    });

    // ============================================
    // UTILITY FUNCTIONS
    // ============================================

    /**
     * Format currency values
     */
    function formatCurrency(amount) {
        return 'GH₵ ' + parseFloat(amount).toFixed(2).replace(/\d(?=(\d{3})+\.)/g, '$&,');
    }

    /**
     * Format relative time (e.g., "5 minutes ago")
     */
    function formatTimeAgo(timestamp) {
        const now = new Date();
        const past = new Date(timestamp);
        const diffInSeconds = Math.floor((now - past) / 1000);

        if (diffInSeconds < 60) {
            return diffInSeconds + ' seconds ago';
        } else if (diffInSeconds < 3600) {
            const minutes = Math.floor(diffInSeconds / 60);
            return minutes + ' minute' + (minutes > 1 ? 's' : '') + ' ago';
        } else if (diffInSeconds < 86400) {
            const hours = Math.floor(diffInSeconds / 3600);
            return hours + ' hour' + (hours > 1 ? 's' : '') + ' ago';
        } else {
            const days = Math.floor(diffInSeconds / 86400);
            return days + ' day' + (days > 1 ? 's' : '') + ' ago';
        }
    }

    /**
     * Update KPI cards with new data
     */
    function updateKPICards(data) {
        if (data.total_revenue) {
            const revenueElement = document.querySelector('.kpi-revenue .kpi-value');
            if (revenueElement) {
                revenueElement.textContent = formatCurrency(data.total_revenue);
            }
        }

        if (data.total_sessions) {
            const sessionsElement = document.querySelector('.kpi-sessions .kpi-value');
            if (sessionsElement) {
                sessionsElement.textContent = data.total_sessions;
            }
        }

        // Add more updates as needed
    }

    /**
     * Mobile app panel toggle
     */
    const appPanel = document.getElementById('mobile-app-panel');
    const appPanelToggle = document.querySelector('.mobile-nav-toggle');
    const appPanelClose = document.querySelector('.mobile-nav-close');

    function toggleAppPanel(show) {
        if (!appPanel) return;
        if (show) {
            appPanel.classList.add('active');
            appPanel.setAttribute('aria-hidden', 'false');
            appPanelToggle?.setAttribute('aria-expanded', 'true');
        } else {
            appPanel.classList.remove('active');
            appPanel.setAttribute('aria-hidden', 'true');
            appPanelToggle?.setAttribute('aria-expanded', 'false');
        }
    }

    appPanelToggle?.addEventListener('click', () => toggleAppPanel(true));
    appPanelClose?.addEventListener('click', () => toggleAppPanel(false));
    appPanel?.addEventListener('click', (e) => {
        if (e.target === appPanel) {
            toggleAppPanel(false);
        }
    });

    console.log('Dashboard initialized successfully');

});

/**
 * INTEGRATION NOTES FOR DJANGO:
 * 
 * To inject real data from Django context into the chart:
 * 
 * 1. In your admin view, pass chart data in the context:
 *    context['chart_labels'] = ['Mon', 'Tue', 'Wed', ...]
 *    context['chart_internal'] = [12, 19, 15, ...]
 *    context['chart_external'] = [8, 12, 10, ...]
 * 
 * 2. In the template, add a JSON script block (already implemented):
 *    <script id="dashboard-data" type="application/json">
 *    {
 *        "labels": {{ chart_labels|safe }},
 *        "internal": {{ chart_internal|safe }},
 *        "external": {{ chart_external|safe }}
 *    }
 *    </script>
 * 
 * 3. This file automatically reads and parses the JSON data:
 *    - Looks for element with id="dashboard-data"
 *    - Parses JSON content
 *    - Falls back to sample data if parsing fails
 * 
 * This approach is cleaner than window.dashboardData because:
 * - Avoids JavaScript linter errors in the template
 * - Separates data from code
 * - Uses standard JSON format
 * - Easier to debug and validate
 */
