const API_BASE = '';
const CURRENCY_SYMBOL = '₹';

async function fetchAPI(endpoint) {
    const response = await fetch(`${API_BASE}${endpoint}`);
    if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
    }
    return response.json();
}

async function loadDashboard() {
    try {
        const kpis = await fetchAPI('/api/dashboard/kpis');
        document.getElementById('kpi-revenue').textContent = CURRENCY_SYMBOL + ' ' + (kpis.total_revenue || 0).toLocaleString();
        document.getElementById('kpi-customers').textContent = (kpis.total_customers || 0).toLocaleString();
        document.getElementById('kpi-orders').textContent = (kpis.total_orders || 0).toLocaleString();
        document.getElementById('kpi-aov').textContent = CURRENCY_SYMBOL + ' ' + (kpis.avg_order_value || 0).toFixed(2);
    } catch (error) {
        console.error('Error loading KPIs:', error);
    }
}

async function loadSalesCharts() {
    try {
        const monthly = await fetchAPI('/api/sales/monthly');
        const category = await fetchAPI('/api/sales/category');
        const store = await fetchAPI('/api/sales/store');
        const yearly = await fetchAPI('/api/sales/yearly');

        const months = monthly.map(d => `${d.Month_Name} ${d.Year}`);
        const monthlyRevenue = monthly.map(d => d.Revenue);

        new Chart(document.getElementById('monthlyRevenueChart'), {
            type: 'bar',
            data: {
                labels: months,
                datasets: [{
                    label: 'Revenue',
                    data: monthlyRevenue,
                    backgroundColor: '#0d6efd'
                }]
            },
            options: { responsive: true }
        });

        new Chart(document.getElementById('categoryChart'), {
            type: 'doughnut',
            data: {
                labels: category.map(d => d.Category),
                datasets: [{
                    data: category.map(d => d.Revenue),
                    backgroundColor: ['#0d6efd', '#198754', '#ffc107', '#dc3545', '#0dcaf0', '#6f42c1', '#fd7e14', '#20c997']
                }]
            },
            options: { responsive: true }
        });

        new Chart(document.getElementById('storeChart'), {
            type: 'bar',
            data: {
                labels: store.map(d => d.Store_Location),
                datasets: [{
                    label: 'Revenue',
                    data: store.map(d => d.Revenue),
                    backgroundColor: '#198754'
                }]
            },
            options: { responsive: true, indexAxis: 'y' }
        });

        new Chart(document.getElementById('yearlyChart'), {
            type: 'line',
            data: {
                labels: yearly.map(d => `Year ${d.Year}`),
                datasets: [{
                    label: 'Revenue',
                    data: yearly.map(d => d.Revenue),
                    borderColor: '#dc3545',
                    tension: 0.3
                }]
            },
            options: { responsive: true }
        });
    } catch (error) {
        console.error('Error loading sales charts:', error);
    }
}

async function executeOLAP() {
    const operation = document.getElementById('olapOperation').value;
    const year = document.getElementById('olapYear').value;
    const category = document.getElementById('olapCategory').value;
    const tbody = document.querySelector('#olapTable tbody');
    const thead = document.querySelector('#olapTable thead');

    try {
        let data;
        let endpoint;

        switch(operation) {
            case 'rollup':
                endpoint = '/api/olap/rollup?level=monthly';
                break;
            case 'drilldown':
                endpoint = `/api/olap/drilldown?year=${year || 2024}`;
                break;
            case 'slice':
                endpoint = `/api/olap/slice?year=${year || 2024}&category=${category || ''}`;
                break;
            case 'dice':
                endpoint = '/api/olap/dice?years=2023,2024&categories=Electronics,Clothing,Groceries';
                break;
            case 'pivot':
                endpoint = '/api/olap/pivot?rows=category&cols=month';
                break;
        }

        data = await fetchAPI(endpoint);
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">No data available</td></tr>';
            return;
        }

        const headers = Object.keys(data[0]);
        thead.innerHTML = `<tr>${headers.map(h => `<th>${h.replace(/_/g, ' ').toUpperCase()}</th>`).join('')}</tr>`;
        tbody.innerHTML = data.map(row => {
            return `<tr>${headers.map(h => `<td>${row[h] !== null ? row[h] : '-'}</td>`).join('')}</tr>`;
        }).join('');
    } catch (error) {
        console.error('OLAP error:', error);
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger">Error: ${error.message}</td></tr>`;
    }
}

async function loadCustomerAnalytics() {
    try {
        const clusters = await fetchAPI('/api/customers/clusters');
        const summary = await fetchAPI('/api/customers/clusters/summary');

        const clusterCounts = {};
        clusters.forEach(c => {
            clusterCounts[c.Cluster_Name] = (clusterCounts[c.Cluster_Name] || 0) + 1;
        });

        new Chart(document.getElementById('clusterChart'), {
            type: 'pie',
            data: {
                labels: Object.keys(clusterCounts),
                datasets: [{
                    data: Object.values(clusterCounts),
                    backgroundColor: ['#0d6efd', '#198754', '#ffc107', '#dc3545', '#0dcaf0', '#6f42c1']
                }]
            },
            options: { responsive: true }
        });

        if (summary.length > 0) {
            new Chart(document.getElementById('clusterRadarChart'), {
                type: 'radar',
                data: {
                    labels: ['Avg Recency', 'Avg Frequency', 'Avg Monetary'],
                    datasets: summary.map((s, i) => ({
                        label: s.Cluster_Name,
                        data: [s.Avg_Recency, s.Avg_Frequency, s.Avg_Monetary],
                        borderColor: ['#0d6efd', '#198754', '#ffc107', '#dc3545', '#0dcaf0', '#6f42c1'][i],
                        backgroundColor: 'transparent'
                    }))
                },
                options: { responsive: true }
            });
        }
    } catch (error) {
        console.error('Error loading customer analytics:', error);
    }
}

async function loadRecommendations() {
    try {
        const recs = await fetchAPI('/api/recommendations');
        const tbody = document.querySelector('#recommendationsTable tbody');

        tbody.innerHTML = recs.map(r => `
            <tr>
                <td><strong>${r.Cluster_Name}</strong></td>
                <td>${r.Customer_Count}</td>
                <td>${r.Avg_Recency} days</td>
                <td>${r.Avg_Frequency}</td>
                <td>${CURRENCY_SYMBOL}${r.Avg_Monetary.toFixed(2)}</td>
                <td>${r.Recommended_Action}</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading recommendations:', error);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    loadSalesCharts();
    loadCustomerAnalytics();
    loadRecommendations();
});
