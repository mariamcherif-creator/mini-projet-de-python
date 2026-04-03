'use strict';

$(document).ready(function() {

	// Area chart
	
	if ($('#apexcharts-area').length > 0) {
		var dashboardData = window.dashboardChartData || {};
		var areaData = dashboardData.area || {};
		var areaCategories = areaData.categories || ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'];
		var teachersSeries = areaData.teachers || [45, 60, 75, 51, 42, 42, 30];
		var studentsSeries = areaData.students || [24, 48, 56, 32, 34, 52, 25];

		var options = {
			chart: {
				height: 350,
				type: "area",
				toolbar: {
					show: false
				},
			},
			dataLabels: {
				enabled: false
			},
			stroke: {
				curve: "smooth"
			},
			series: [{
				name: "Teachers",
				data: teachersSeries
			}, {
				name: "Students",
				color: '#FFBC53',
				data: studentsSeries
			}],
			xaxis: {
				categories: areaCategories,
			}
		}
		var chart = new ApexCharts(
			document.querySelector("#apexcharts-area"),
			options
		);
		chart.render();
	}

	// Bar chart
	
	if ($('#bar').length > 0) {
		var dashboardData = window.dashboardChartData || {};
		var barData = dashboardData.bar || {};
		var barSeriesBoys = barData.boys ? [barData.boys] : [420, 532, 516, 575, 519, 517, 454, 392, 262, 383, 446, 551, 563, 421, 563, 254, 452];
		var barSeriesGirls = barData.girls ? [barData.girls] : [336, 612, 344, 647, 345, 563, 256, 344, 323, 300, 455, 456, 526, 652, 325, 425, 436];
		var barLabels = barData.labels || ['Boys', 'Girls'];

		var optionsBar = {
			chart: {
				type: 'bar',
				height: 350,
				width: '100%',
				stacked: true,
				toolbar: {
					show: false
				},
			},
			dataLabels: {
				enabled: false
			},
			plotOptions: {
				bar: {
					columnWidth: '45%',
				}
			},
			series: [{
				name: "Boys",
				color: '#fdbb38',
				data: barSeriesBoys,
			}, {
				name: "Girls",
				color: '#19affb',
				data: barSeriesGirls,
			}],
			labels: barLabels,
		xaxis: {
			labels: {
				show: false
			},
			axisBorder: {
				show: false
			},
			axisTicks: {
				show: false
			},
		},
		yaxis: {
			axisBorder: {
				show: false
			},
			axisTicks: {
				show: false
			},
			labels: {
				style: {
					colors: '#777'
				}
			}
		},
		title: {
			text: '',
			align: 'left',
			style: {
				fontSize: '18px'
			}
		}

	}
  
	var chartBar = new ApexCharts(document.querySelector('#bar'), optionsBar);
	chartBar.render();
	}
  
});