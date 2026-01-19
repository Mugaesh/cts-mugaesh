const API_URL = 'http://localhost:5000';

let predictionChart = null;
let departmentChart = null;

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Initializing dashboard...');
    loadDashboard();
    
    // Set default datetime to now
    const now = new Date();
    now.setMinutes(0);
    document.getElementById('predictionDateTime').value = 
        now.toISOString().slice(0, 16);
});

// Load all dashboard data
async function loadDashboard() {
    await loadStats();
    await loadPatients();
    await load24HourPredictions();
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_URL}/api/stats`);
        const data = await response.json();
        
        console.log('Stats data:', data); // Debug log
        
        if (data.success) {
            const stats = data.stats;
            document.getElementById('totalPatients').textContent = stats.total_patients;
            document.getElementById('admittedPatients').textContent = stats.currently_admitted;
            document.getElementById('dischargedPatients').textContent = stats.discharged;
            
            // Load department chart
            console.log('Department breakdown:', stats.by_department); // Debug log
            loadDepartmentChart(stats.by_department);
        }
    } catch (error) {
        console.error('Error loading stats:', error);
        document.getElementById('totalPatients').textContent = 'Error';
        document.getElementById('admittedPatients').textContent = 'Error';
        document.getElementById('dischargedPatients').textContent = 'Error';
    }
}

// Load patients table
async function loadPatients() {
    try {
        const response = await fetch(`${API_URL}/api/patients`);
        const data = await response.json();
        
        if (data.success) {
            const tbody = document.getElementById('patientsTableBody');
            tbody.innerHTML = '';
            
            data.patients.slice(0, 10).forEach(patient => {
                const row = document.createElement('tr');
                const statusClass = patient.status === 'admitted' ? 'status-admitted' : 'status-discharged';
                
                row.innerHTML = `
                    <td>${patient.id}</td>
                    <td>${patient.department}</td>
                    <td>${patient.diagnosis}</td>
                    <td>${patient.age}</td>
                    <td>${patient.gender}</td>
                    <td>${new Date(patient.admission_datetime).toLocaleString()}</td>
                    <td class="${statusClass}">${patient.status}</td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('Error loading patients:', error);
        document.getElementById('patientsTableBody').innerHTML = 
            '<tr><td colspan="7" class="loading">Error loading patients</td></tr>';
    }
}

// Load 24-hour predictions
async function load24HourPredictions() {
    try {
        const response = await fetch(`${API_URL}/api/predict/24hours`);
        const data = await response.json();
        
        if (data.success) {
            const predictions = data.predictions;
            
            // Update next hour prediction
            if (predictions.length > 0) {
                document.getElementById('nextHourPrediction').textContent = 
                    predictions[0].predicted_admissions;
            }
            
            // Create chart
            loadPredictionChart(predictions);
        }
    } catch (error) {
        console.error('Error loading predictions:', error);
    }
}

// Create 24-hour prediction chart
function loadPredictionChart(predictions) {
    const ctx = document.getElementById('predictionChart').getContext('2d');
    
    // Destroy existing chart if it exists
    if (predictionChart) {
        predictionChart.destroy();
    }
    
    const labels = predictions.map(p => {
        const date = new Date(p.datetime);
        return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    });
    
    const values = predictions.map(p => p.predicted_admissions);
    
    predictionChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Predicted Admissions',
                data: values,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 3,
                tension: 0.4,
                fill: true,
                pointRadius: 4,
                pointHoverRadius: 6,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleFont: {
                        size: 14
                    },
                    bodyFont: {
                        size: 13
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1,
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    ticks: {
                        font: {
                            size: 11
                        },
                        maxRotation: 45,
                        minRotation: 45
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Create department distribution chart
function loadDepartmentChart(departments) {
    const ctx = document.getElementById('departmentChart').getContext('2d');
    
    // Destroy existing chart
    if (departmentChart) {
        departmentChart.destroy();
    }
    
    // Check if we have data
    if (!departments || Object.keys(departments).length === 0) {
        console.log('No department data available');
        ctx.canvas.parentElement.innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">No department data available</p>';
        return;
    }
    
    const labels = Object.keys(departments);
    const values = Object.values(departments);
    
    console.log('Department data:', { labels, values }); // Debug
    
    departmentChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: [
                    '#667eea',
                    '#764ba2',
                    '#f093fb',
                    '#4facfe',
                    '#43e97b',
                    '#feca57',
                    '#ff6b6b',
                    '#48dbfb'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 12
                        },
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleFont: {
                        size: 14
                    },
                    bodyFont: {
                        size: 13
                    },
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} patients (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Make custom prediction
async function makePrediction() {
    const datetime = document.getElementById('predictionDateTime').value;
    
    if (!datetime) {
        alert('Please select a date and time');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ datetime: datetime })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const result = document.getElementById('predictionResult');
            result.innerHTML = `
                <h3>🔮 Prediction Result</h3>
                <p><strong>Date/Time:</strong> ${new Date(data.prediction.datetime).toLocaleString()}</p>
                <p><strong>Predicted Admissions:</strong> <span style="font-size: 1.5em; color: #667eea;">${data.prediction.predicted_admissions}</span> patients</p>
                <p><strong>Day:</strong> ${data.prediction.is_weekend ? 'Weekend' : 'Weekday'}</p>
            `;
            result.classList.add('show');
        }
    } catch (error) {
        console.error('Error making prediction:', error);
        alert('Error making prediction. Please try again.');
    }
}

// Show add patient modal
function showAddPatientForm() {
    document.getElementById('addPatientModal').classList.add('show');
}

// Close add patient modal
function closeAddPatientForm() {
    document.getElementById('addPatientModal').classList.remove('show');
    document.getElementById('addPatientForm').reset();
}

// Add new patient
async function addPatient(event) {
    event.preventDefault();
    
    const patientData = {
        department: document.getElementById('department').value,
        age: parseInt(document.getElementById('age').value),
        gender: document.getElementById('gender').value,
        diagnosis: document.getElementById('diagnosis').value
    };
    
    try {
        const response = await fetch(`${API_URL}/api/patients`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(patientData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('✅ Patient added successfully!');
            closeAddPatientForm();
            loadDashboard(); // Reload all data
        } else {
            alert('❌ Error: ' + data.error);
        }
    } catch (error) {
        console.error('Error adding patient:', error);
        alert('Error adding patient. Please try again.');
    }
}

// Auto-refresh dashboard every 60 seconds
setInterval(loadDashboard, 60000);

console.log('✅ Dashboard script loaded successfully!');
```

---

## **Now Do This:**

1. **Save the file** (Ctrl + S)
2. **Refresh your browser** (Ctrl + F5 or hard refresh)
3. **Open browser console** (F12) and check for logs
4. **Look for:**
```
  
  