'use strict';

$(document).ready(function() {

    // Area chart
    if ($('#apexcharts-area').length > 0) {
        var dashboardData = window.dashboardChartData || {};
        var areaData = dashboardData.area || {};
        var areaCategories = areaData.categories || ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'];
        var teachersSeries = areaData.teachers || [45, 60, 75, 51, 42, 42, 30];
        var studentsSeries = areaData.students || [24, 48, 56, 32, 34, 52, 25];
        var examsSeries = areaData.exams || [18, 22, 26, 30, 35, 37, 42];

        var options = {
            chart: {
                height: 350,
                type: 'area',
                toolbar: { show: false },
                animations: {
                    enabled: true,
                    easing: 'easeinout',
                    speed: 900,
                    animateGradually: { delay: 150 },
                    dynamicAnimation: { enabled: true, speed: 550 }
                }
            },
            dataLabels: { enabled: false },
            stroke: { curve: 'smooth' },
            series: [
                { name: 'Teachers', data: teachersSeries },
                { name: 'Students', color: '#FFBC53', data: studentsSeries },
                { name: 'Exams', color: '#3b82f6', data: examsSeries }
            ],
            xaxis: { categories: areaCategories },
            grid: { borderColor: '#eee', strokeDashArray: 4 },
            legend: { position: 'bottom', horizontalAlign: 'center' }
        };

        var chart = new ApexCharts(document.querySelector('#apexcharts-area'), options);
        chart.render();
    }

    // Bar chart (Boys/Girls)
    if ($('#bar').length > 0) {
        var dashboardData = window.dashboardChartData || {};
        var barData = dashboardData.bar || {};
        var barSeriesBoys = barData.boys ? barData.boys : 420;
        var barSeriesGirls = barData.girls ? barData.girls : 336;
        var barLabels = barData.labels || ['Boys', 'Girls'];

        var optionsBar = {
            chart: {
                type: 'bar',
                height: 370,
                width: '100%',
                stacked: true,
                toolbar: { show: false },
                animations: {
                    enabled: true,
                    easing: 'easeinout',
                    speed: 850,
                    animateGradually: { delay: 120 },
                    dynamicAnimation: { enabled: true, speed: 590 }
                }
            },
            dataLabels: { enabled: false },
            plotOptions: { bar: { columnWidth: '45%', borderRadius: 8 } },
            fill: {
                type: 'gradient',
                gradient: { shade: 'light', type: 'vertical', shadeIntensity: 0.4, gradientToColors: ['#fdd68d', '#8ed1ff'], inverseColors: false, opacityFrom: 0.95, opacityTo: 0.9, stops: [0, 100] }
            },
            series: [{ name: 'Boys', color: '#fdbb38', data: [barSeriesBoys] }, { name: 'Girls', color: '#19affb', data: [barSeriesGirls] }],
            labels: barLabels,
            xaxis: { labels: { show: true, style: { colors: '#777', fontSize: '13px' } }, axisBorder: { show: false }, axisTicks: { show: false } },
            yaxis: { axisBorder: { show: false }, axisTicks: { show: false }, labels: { style: { colors: '#777' } } },
            grid: { show: true, borderColor: '#eee', strokeDashArray: 4 },
            legend: { position: 'bottom', horizontalAlign: 'center' },
            title: { text: '', align: 'left', style: { fontSize: '18px' } }
        };

        var chartBar = new ApexCharts(document.querySelector('#bar'), optionsBar);
        chartBar.render();
    }

    // Average score bar chart
    if ($('#bar2').length > 0) {
        var dashboardData = window.dashboardChartData || {};
        var bar2Data = dashboardData.bar2 || {};
        var avgCategories = bar2Data.categories || ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        var avgData = bar2Data.scores || [65, 70, 72, 68, 71, 74, 69, 75, 73, 70, 72, 74];

        var optionsBar2 = {
            chart: { type: 'bar', height: 350, toolbar: { show: false }, animations: { enabled: true, easing: 'easeinout', speed: 750 } },
            dataLabels: { enabled: false },
            plotOptions: { bar: { columnWidth: '55%', borderRadius: 4 } },
            series: [{ name: 'Moyenne', data: avgData }],
            xaxis: { categories: avgCategories },
            yaxis: { min: 0, max: 100, labels: { style: { colors: '#777' } } },
            title: { text: 'Moyenne mensuelle des résultats', align: 'left', style: { fontSize: '16px' } }
        };

        var chartBar2 = new ApexCharts(document.querySelector('#bar2'), optionsBar2);
        chartBar2.render();
    }

    // Donut chart for personal grades
    if ($('#donut').length > 0) {
        var dashboardData = window.dashboardChartData || {};
        var donutData = dashboardData.donut || {};
        var donutLabels = donutData.labels || ['A+', 'A', 'B+', 'B', 'C+', 'C', 'D', 'F'];
        var donutSeries = donutData.series || [0, 0, 0, 0, 0, 0, 0, 0];

        var optionsDonut = {
            chart: { type: 'donut', height: 350, animations: { enabled: true, easing: 'easeinout', speed: 700 } },
            series: donutSeries,
            labels: donutLabels,
            colors: ['#28a745', '#20c997', '#007bff', '#6c757d', '#ffc107', '#fd7e14', '#dc3545', '#6f42c1'],
            plotOptions: { pie: { donut: { labels: { show: true, total: { show: true, label: 'Total' } } } } },
            responsive: [{ breakpoint: 480, options: { chart: { width: 200 }, legend: { position: 'bottom' } } }]
        };

        var chartDonut = new ApexCharts(document.querySelector('#donut'), optionsDonut);
        chartDonut.render();
    }

    // Teacher donut chart for distribution
    if ($('#teacher-donut-chart').length > 0) {
        var dashboardData = window.dashboardChartData || {};
        var teacherDonutData = dashboardData.teacherDonut || {};
        var teacherDonutLabels = teacherDonutData.labels || ['A (90-100%)', 'B (80-89%)', 'C (70-79%)', 'D (60-69%)', 'F (<60%)'];
        var teacherDonutSeries = teacherDonutData.series || [0, 0, 0, 0, 0];

        var optionsTeacherDonut = {
            chart: { type: 'donut', height: 350, animations: { enabled: true, easing: 'easeinout', speed: 700 } },
            series: teacherDonutSeries,
            labels: teacherDonutLabels,
            colors: ['#28a745', '#20c997', '#ffc107', '#fd7e14', '#dc3545'],
            plotOptions: { pie: { donut: { labels: { show: true, total: { show: true, label: 'Total' } } } } },
            responsive: [{ breakpoint: 480, options: { chart: { width: 200 }, legend: { position: 'bottom' } } }]
        };

        var chartTeacherDonut = new ApexCharts(document.querySelector('#teacher-donut-chart'), optionsTeacherDonut);
        chartTeacherDonut.render();
    }

});
