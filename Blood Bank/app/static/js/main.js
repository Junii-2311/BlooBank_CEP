/**
 * Blood Bank Management System - Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s';
            setTimeout(function() {
                alert.remove();
            }, 500);
        }, 5000);
    });
    
    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let valid = true;
            
            requiredFields.forEach(function(field) {
                if (!field.value.trim()) {
                    field.classList.add('error');
                    valid = false;
                } else {
                    field.classList.remove('error');
                }
            });
            
            if (!valid) {
                e.preventDefault();
                showNotification('Please fill in all required fields.', 'danger');
            }
        });
    });
    
    // Confirm delete actions
    const deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            const message = btn.getAttribute('data-confirm') || 'Are you sure?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
    
    // Auto-set today's date for date inputs
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    dateInputs.forEach(function(input) {
        if (!input.value && !input.getAttribute('data-no-default')) {
            input.value = today;
        }
        // Set min date to today for future date inputs
        if (input.hasAttribute('data-future-only')) {
            input.setAttribute('min', today);
        }
    });
    
    // Auto-set current time for time inputs
    const timeInputs = document.querySelectorAll('input[type="time"]');
    const now = new Date();
    const currentTime = now.toTimeString().slice(0, 5);
    timeInputs.forEach(function(input) {
        if (!input.value) {
            input.value = currentTime;
        }
    });
    
    // Blood group selection highlight
    const bloodCards = document.querySelectorAll('.blood-card');
    bloodCards.forEach(function(card) {
        card.addEventListener('click', function() {
            // Find the blood group select if on request page
            const bloodGroupSelect = document.getElementById('blood_group_id');
            if (bloodGroupSelect) {
                const bloodType = card.querySelector('.blood-type').textContent;
                const options = bloodGroupSelect.querySelectorAll('option');
                options.forEach(function(option) {
                    if (option.textContent.includes(bloodType)) {
                        option.selected = true;
                        bloodGroupSelect.dispatchEvent(new Event('change'));
                    }
                });
            }
        });
    });
    
    // Donor search autocomplete
    const donorSearchInput = document.getElementById('donor_search');
    if (donorSearchInput) {
        let timeout = null;
        donorSearchInput.addEventListener('input', function() {
            clearTimeout(timeout);
            const query = this.value;
            
            if (query.length < 2) return;
            
            timeout = setTimeout(function() {
                fetch('/donors/search?q=' + encodeURIComponent(query), {
                    headers: { 'X-Requested-With': 'XMLHttpRequest' }
                })
                .then(response => response.json())
                .then(data => {
                    displaySearchResults(data);
                });
            }, 300);
        });
    }
    
    // Priority level styling
    const prioritySelects = document.querySelectorAll('#priority');
    prioritySelects.forEach(function(select) {
        select.addEventListener('change', function() {
            const value = this.value;
            this.className = 'form-control';
            if (value === 'Emergency') {
                this.style.backgroundColor = '#fff5f5';
                this.style.borderColor = '#dc3545';
            } else if (value === 'Urgent') {
                this.style.backgroundColor = '#fffbf0';
                this.style.borderColor = '#ffc107';
            } else {
                this.style.backgroundColor = '';
                this.style.borderColor = '';
            }
        });
    });
    
    // Table row click handler
    const tableRows = document.querySelectorAll('table tbody tr[data-href]');
    tableRows.forEach(function(row) {
        row.style.cursor = 'pointer';
        row.addEventListener('click', function() {
            window.location.href = this.getAttribute('data-href');
        });
    });
    
});

/**
 * Display notification message
 */
function showNotification(message, type = 'info') {
    const container = document.querySelector('.main-content') || document.body;
    const alert = document.createElement('div');
    alert.className = 'alert alert-' + type;
    alert.innerHTML = '<i class="fas fa-info-circle"></i> ' + message;
    
    const topbar = container.querySelector('.topbar');
    if (topbar) {
        topbar.insertAdjacentElement('afterend', alert);
    } else {
        container.insertAdjacentElement('afterbegin', alert);
    }
    
    setTimeout(function() {
        alert.remove();
    }, 5000);
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

/**
 * Confirm action
 */
function confirmAction(message) {
    return confirm(message);
}

/**
 * Toggle element visibility
 */
function toggleElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.classList.toggle('hidden');
    }
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showNotification('Copied to clipboard!', 'success');
    });
}

/**
 * Display search results dropdown
 */
function displaySearchResults(results) {
    let dropdown = document.getElementById('search-results-dropdown');
    if (!dropdown) {
        dropdown = document.createElement('div');
        dropdown.id = 'search-results-dropdown';
        dropdown.style.cssText = 'position:absolute;background:white;border:1px solid #ddd;border-radius:4px;max-height:200px;overflow-y:auto;width:100%;z-index:1000;box-shadow:0 4px 6px rgba(0,0,0,0.1);';
        const input = document.getElementById('donor_search');
        input.parentElement.style.position = 'relative';
        input.parentElement.appendChild(dropdown);
    }
    
    dropdown.innerHTML = '';
    results.forEach(function(donor) {
        const item = document.createElement('div');
        item.style.cssText = 'padding:10px;cursor:pointer;border-bottom:1px solid #eee;';
        item.innerHTML = '<strong>' + donor.full_name + '</strong> <span class="badge badge-primary">' + donor.blood_group + '</span><br><small class="text-muted">' + donor.national_id + '</small>';
        item.addEventListener('click', function() {
            document.getElementById('donor_id').value = donor.donor_id;
            document.getElementById('donor_search').value = donor.full_name;
            dropdown.innerHTML = '';
        });
        item.addEventListener('mouseenter', function() { this.style.backgroundColor = '#f8f9fa'; });
        item.addEventListener('mouseleave', function() { this.style.backgroundColor = ''; });
        dropdown.appendChild(item);
    });
}
