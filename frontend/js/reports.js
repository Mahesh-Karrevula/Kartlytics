// Reports Management System
class ReportsManager {
    constructor() {
        this.reportTemplates = [
            {
                id: 'weekly_sales',
                name: 'Weekly Sales Report',
                description: 'Comprehensive weekly sales analysis with trends and insights',
                icon: 'fas fa-chart-line',
                color: 'from-teal-600 to-teal-700'
            },
            {
                id: 'monthly_customer_insights',
                name: 'Monthly Customer Insights',
                description: 'Customer behavior analysis and segmentation insights',
                icon: 'fas fa-users',
                color: 'from-blue-600 to-blue-700'
            },
            {
                id: 'profit_summary',
                name: 'Profit Summary',
                description: 'Detailed profit analysis with margins and trends',
                icon: 'fas fa-rupee-sign',
                color: 'from-green-600 to-green-700'
            },
            {
                id: 'ml_summary',
                name: 'ML Summary',
                description: 'Machine learning predictions and model performance',
                icon: 'fas fa-brain',
                color: 'from-purple-600 to-purple-700'
            }
        ];

        this.scheduledReports = [];
        this.recentReports = [];
        this.initializeEventListeners();
        this.loadReportStats();
        this.loadScheduledReports();
        this.loadRecentReports();
    }

    initializeEventListeners() {
        // Report template selection
        document.addEventListener('click', (e) => {
            if (e.target.closest('.report-template-card')) {
                const card = e.target.closest('.report-template-card');
                const templateId = card.dataset.templateId;
                this.selectReportTemplate(templateId);
            }
        });

        // Filter controls
        const filterInputs = document.querySelectorAll('.filter-input');
        filterInputs.forEach(input => {
            input.addEventListener('change', () => this.updatePreview());
        });

        // Date range picker
        const dateRangePicker = document.getElementById('dateRangePicker');
        if (dateRangePicker) {
            dateRangePicker.addEventListener('change', () => this.updatePreview());
        }

        // Generate report button
        const generateBtn = document.getElementById('generateReportBtn');
        if (generateBtn) {
            generateBtn.addEventListener('click', () => this.generateReport());
        }

        // Preview button
        const previewBtn = document.getElementById('previewReportBtn');
        if (previewBtn) {
            previewBtn.addEventListener('click', () => this.previewReport());
        }

        // Schedule report button
        const scheduleBtn = document.getElementById('scheduleReportBtn');
        if (scheduleBtn) {
            scheduleBtn.addEventListener('click', () => this.showScheduleModal());
        }

        // Export buttons
        const exportBtns = document.querySelectorAll('.export-btn');
        exportBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const format = e.target.dataset.format;
                this.exportReport(format);
            });
        });

        // Schedule form
        const scheduleForm = document.getElementById('scheduleForm');
        if (scheduleForm) {
            scheduleForm.addEventListener('submit', (e) => this.createSchedule(e));
        }
    }

    selectReportTemplate(templateId) {
        // Remove active class from all templates
        document.querySelectorAll('.report-template-card').forEach(card => {
            card.classList.remove('ring-2', 'ring-teal-400');
        });

        // Add active class to selected template
        const selectedCard = document.querySelector(`[data-template-id="${templateId}"]`);
        if (selectedCard) {
            selectedCard.classList.add('ring-2', 'ring-teal-400');
        }

        // Update form with template data
        const template = this.reportTemplates.find(t => t.id === templateId);
        if (template) {
            document.getElementById('selectedTemplate').value = templateId;
            document.getElementById('templateName').textContent = template.name;
            document.getElementById('templateDescription').textContent = template.description;
        }

        this.updatePreview();
    }

    updatePreview() {
        const templateId = document.getElementById('selectedTemplate').value;
        const timePeriod = document.getElementById('timePeriod').value;
        const products = document.getElementById('products').value;
        const region = document.getElementById('region').value;
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;

        // Update preview section with current selections
        const previewContent = document.getElementById('previewContent');
        if (previewContent) {
            previewContent.innerHTML = `
                <div class="space-y-4">
                    <div class="flex items-center justify-between">
                        <h4 class="font-semibold text-white">Report Preview</h4>
                        <span class="text-sm text-gray-400">Template: ${this.getTemplateName(templateId)}</span>
                    </div>
                    <div class="grid grid-cols-2 gap-4 text-sm">
                        <div>
                            <span class="text-gray-400">Time Period:</span>
                            <span class="text-white ml-2">${timePeriod}</span>
                        </div>
                        <div>
                            <span class="text-gray-400">Products:</span>
                            <span class="text-white ml-2">${products}</span>
                        </div>
                        <div>
                            <span class="text-gray-400">Region:</span>
                            <span class="text-white ml-2">${region}</span>
                        </div>
                        <div>
                            <span class="text-gray-400">Date Range:</span>
                            <span class="text-white ml-2">${startDate} to ${endDate}</span>
                        </div>
                    </div>
                    <div class="bg-gray-800 rounded-lg p-4">
                        <p class="text-gray-300 text-sm">Report will include:</p>
                        <ul class="text-gray-400 text-sm mt-2 space-y-1">
                            <li>• Executive summary and key metrics</li>
                            <li>• Detailed data analysis and trends</li>
                            <li>• Visualizations and charts</li>
                            <li>• Recommendations and insights</li>
                        </ul>
                    </div>
                </div>
            `;
        }
    }

    getTemplateName(templateId) {
        const template = this.reportTemplates.find(t => t.id === templateId);
        return template ? template.name : 'Unknown Template';
    }

    async generateReport() {
        const templateId = document.getElementById('selectedTemplate').value;
        const format = document.getElementById('exportFormat').value;
        const timePeriod = document.getElementById('timePeriod').value;
        const products = document.getElementById('products').value;
        const region = document.getElementById('region').value;
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;

        if (!templateId) {
            this.showNotification('Please select a report template', 'error');
            return;
        }

        this.showNotification('Generating report...', 'info');

        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/generate.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    report_type: templateId,
                    format: format,
                    time_period: timePeriod,
                    products: products,
                    region: region,
                    start_date: startDate,
                    end_date: endDate,
                    include_charts: true,
                    include_tables: true,
                    include_summary: true,
                    include_recommendations: true
                })
            });

            const result = await response.json();

            if (result.success) {
                this.showNotification('Report generated successfully!', 'success');
                this.addToRecentReports(templateId, format, result.file_name);
                this.updateReportStats();

                // Trigger download
                if (result.download_url) {
                    this.downloadFile(result.download_url, result.file_name);
                }
            } else {
                this.showNotification(result.error || 'Failed to generate report', 'error');
            }
        } catch (error) {
            console.error('Error generating report:', error);
            this.showNotification('Error generating report. Please try again.', 'error');
        }
    }

    async previewReport() {
        const templateId = document.getElementById('selectedTemplate').value;

        if (!templateId) {
            this.showNotification('Please select a report template', 'error');
            return;
        }

        this.showNotification('Generating preview...', 'info');

        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/generate.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    report_type: templateId,
                    format: 'pdf',
                    preview: true,
                    include_charts: true,
                    include_tables: true,
                    include_summary: true
                })
            });

            const result = await response.json();

            if (result.success && result.preview_url) {
                // Open preview in new window
                window.open(result.preview_url, '_blank');
                this.showNotification('Preview opened in new window', 'success');
            } else {
                this.showNotification('Failed to generate preview', 'error');
            }
        } catch (error) {
            console.error('Error generating preview:', error);
            this.showNotification('Error generating preview', 'error');
        }
    }

    async exportReport(format) {
        const templateId = document.getElementById('selectedTemplate').value;

        if (!templateId) {
            this.showNotification('Please select a report template', 'error');
            return;
        }

        this.showNotification(`Exporting report in ${format.toUpperCase()} format...`, 'info');

        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/generate.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    report_type: templateId,
                    format: format,
                    include_charts: true,
                    include_tables: true,
                    include_summary: true
                })
            });

            const result = await response.json();

            if (result.success && result.download_url) {
                this.downloadFile(result.download_url, result.file_name);
                this.showNotification(`Report exported successfully in ${format.toUpperCase()} format!`, 'success');
                this.updateExportStats();
            } else {
                this.showNotification('Failed to export report', 'error');
            }
        } catch (error) {
            console.error('Error exporting report:', error);
            this.showNotification('Error exporting report', 'error');
        }
    }

    downloadFile(url, filename) {
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    showScheduleModal() {
        const modal = document.getElementById('scheduleModal');
        if (modal) {
            modal.classList.remove('hidden');
        }
    }

    hideScheduleModal() {
        const modal = document.getElementById('scheduleModal');
        if (modal) {
            modal.classList.add('hidden');
        }
    }

    async createSchedule(event) {
        event.preventDefault();

        const formData = new FormData(event.target);
        const scheduleData = {
            template_id: document.getElementById('selectedTemplate').value,
            frequency: formData.get('frequency'),
            time: formData.get('time'),
            day_of_week: formData.get('dayOfWeek'),
            day_of_month: formData.get('dayOfMonth'),
            email_recipients: formData.get('emailRecipients').split(',').map(email => email.trim()),
            format: formData.get('scheduleFormat')
        };

        if (!scheduleData.template_id) {
            this.showNotification('Please select a report template', 'error');
            return;
        }

        this.showNotification('Creating scheduled report...', 'info');

        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/schedule.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(scheduleData)
            });

            const result = await response.json();

            if (result.success) {
                this.showNotification('Scheduled report created successfully!', 'success');
                this.hideScheduleModal();
                this.loadScheduledReports();
                this.updateScheduledStats();
            } else {
                this.showNotification(result.error || 'Failed to create scheduled report', 'error');
            }
        } catch (error) {
            console.error('Error creating scheduled report:', error);
            this.showNotification('Error creating scheduled report', 'error');
        }
    }

    async loadReportStats() {
        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/stats.php');
            const stats = await response.json();

            if (stats.success) {
                document.getElementById('totalReports').textContent = stats.data.total_reports || 0;
                document.getElementById('monthlyReports').textContent = stats.data.monthly_reports || 0;
                document.getElementById('scheduledReports').textContent = stats.data.scheduled_reports || 0;
                document.getElementById('totalExports').textContent = stats.data.total_exports || 0;
            }
        } catch (error) {
            console.error('Error loading report stats:', error);
        }
    }

    async loadScheduledReports() {
        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/scheduled.php');
            const result = await response.json();

            if (result.success) {
                this.scheduledReports = result.data || [];
                this.renderScheduledReports();
            }
        } catch (error) {
            console.error('Error loading scheduled reports:', error);
        }
    }

    async loadRecentReports() {
        try {
            const response = await fetch('/E-Commerce-Data-Analytics-Platform/backend/api/reports/recent.php');
            const result = await response.json();

            if (result.success) {
                this.recentReports = result.data || [];
                this.renderRecentReports();
            }
        } catch (error) {
            console.error('Error loading recent reports:', error);
        }
    }

    renderScheduledReports() {
        const container = document.getElementById('scheduledReportsList');
        if (!container) return;

        if (this.scheduledReports.length === 0) {
            container.innerHTML = `
                <div class="text-center py-8 text-gray-400">
                    <i class="fas fa-clock text-2xl mb-2"></i>
                    <p>No scheduled reports</p>
                </div>
            `;
            return;
        }

        container.innerHTML = this.scheduledReports.map(schedule => `
            <div class="bg-gray-800 rounded-lg p-4 border border-gray-700">
                <div class="flex items-center justify-between mb-2">
                    <h4 class="font-semibold text-white">${this.getTemplateName(schedule.template_id)}</h4>
                    <span class="text-xs px-2 py-1 rounded ${this.getFrequencyColor(schedule.frequency)}">
                        ${schedule.frequency}
                    </span>
                </div>
                <div class="text-sm text-gray-400 space-y-1">
                    <p>Next: ${schedule.next_run}</p>
                    <p>Recipients: ${schedule.email_recipients.join(', ')}</p>
                    <p>Format: ${schedule.format.toUpperCase()}</p>
                </div>
                <div class="flex items-center gap-2 mt-3">
                    <button onclick="reportsManager.editSchedule('${schedule.id}')" 
                            class="text-blue-400 hover:text-blue-300 text-sm">
                        <i class="fas fa-edit"></i> Edit
                    </button>
                    <button onclick="reportsManager.deleteSchedule('${schedule.id}')" 
                            class="text-red-400 hover:text-red-300 text-sm">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            </div>
        `).join('');
    }

    renderRecentReports() {
        const tbody = document.getElementById('recentReportsTable');
        if (!tbody) return;

        if (this.recentReports.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" class="text-center py-8 text-gray-400">
                        No recent reports
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = this.recentReports.map(report => `
            <tr class="border-b border-gray-700 hover:bg-gray-800/50 transition-all">
                <td class="py-3 px-4 text-white">${report.name}</td>
                <td class="py-3 px-4 text-gray-300">${report.type}</td>
                <td class="py-3 px-4 text-gray-300">${report.generated_at}</td>
                <td class="py-3 px-4">
                    <span class="px-2 py-1 rounded text-xs ${this.getFormatColor(report.format)}">
                        ${report.format.toUpperCase()}
                    </span>
                </td>
                <td class="py-3 px-4 text-gray-300">${report.size}</td>
                <td class="py-3 px-4">
                    <div class="flex items-center gap-2">
                        <button onclick="reportsManager.downloadReport('${report.id}')" 
                                class="text-teal-400 hover:text-teal-300">
                            <i class="fas fa-download"></i>
                        </button>
                        <button onclick="reportsManager.previewReport('${report.id}')" 
                                class="text-blue-400 hover:text-blue-300">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button onclick="reportsManager.deleteReport('${report.id}')" 
                                class="text-red-400 hover:text-red-300">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join('');
    }

    getFrequencyColor(frequency) {
        const colors = {
            'daily': 'bg-blue-500/20 text-blue-400',
            'weekly': 'bg-green-500/20 text-green-400',
            'monthly': 'bg-purple-500/20 text-purple-400',
            'quarterly': 'bg-orange-500/20 text-orange-400'
        };
        return colors[frequency] || 'bg-gray-500/20 text-gray-400';
    }

    getFormatColor(format) {
        const colors = {
            'pdf': 'bg-red-500/20 text-red-400',
            'excel': 'bg-green-500/20 text-green-400',
            'csv': 'bg-blue-500/20 text-blue-400',
            'json': 'bg-yellow-500/20 text-yellow-400'
        };
        return colors[format] || 'bg-gray-500/20 text-gray-400';
    }

    addToRecentReports(templateId, format, fileName) {
        const report = {
            id: Date.now().toString(),
            name: this.getTemplateName(templateId),
            type: templateId,
            generated_at: new Date().toLocaleString(),
            format: format,
            size: this.formatFileSize(Math.random() * 5 + 1),
            file_name: fileName
        };

        this.recentReports.unshift(report);
        if (this.recentReports.length > 10) {
            this.recentReports.pop();
        }

        this.renderRecentReports();
    }

    formatFileSize(sizeInMB) {
        return `${sizeInMB.toFixed(1)} MB`;
    }

    updateReportStats() {
        const totalReports = document.getElementById('totalReports');
        const monthlyReports = document.getElementById('monthlyReports');

        if (totalReports) totalReports.textContent = parseInt(totalReports.textContent || 0) + 1;
        if (monthlyReports) monthlyReports.textContent = parseInt(monthlyReports.textContent || 0) + 1;
    }

    updateExportStats() {
        const totalExports = document.getElementById('totalExports');
        if (totalExports) totalExports.textContent = parseInt(totalExports.textContent || 0) + 1;
    }

    updateScheduledStats() {
        const scheduledReports = document.getElementById('scheduledReports');
        if (scheduledReports) scheduledReports.textContent = this.scheduledReports.length;
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg transition-all slide-in ${type === 'error' ? 'bg-red-600' :
                type === 'success' ? 'bg-green-600' :
                    type === 'warning' ? 'bg-yellow-600' : 'bg-blue-600'
            } text-white`;

        notification.innerHTML = `
            <div class="flex items-center gap-3">
                <i class="fas ${type === 'error' ? 'fa-exclamation-circle' :
                type === 'success' ? 'fa-check-circle' :
                    type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle'
            }"></i>
                <span>${message}</span>
                <button onclick="this.parentElement.parentElement.remove()" class="ml-2 hover:opacity-75">×</button>
            </div>
        `;

        document.body.appendChild(notification);

        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 3000);
    }

    // Additional methods for managing reports
    async downloadReport(reportId) {
        // Implementation for downloading specific report
        this.showNotification('Downloading report...', 'info');
    }

    async deleteReport(reportId) {
        // Implementation for deleting specific report
        this.showNotification('Deleting report...', 'info');
    }

    async editSchedule(scheduleId) {
        // Implementation for editing scheduled report
        this.showNotification('Editing schedule...', 'info');
    }

    async deleteSchedule(scheduleId) {
        // Implementation for deleting scheduled report
        this.showNotification('Deleting schedule...', 'info');
    }
}

// Initialize reports manager when DOM is loaded
let reportsManager;
document.addEventListener('DOMContentLoaded', function () {
    reportsManager = new ReportsManager();
}); 