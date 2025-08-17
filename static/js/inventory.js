// Inventory Management System JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initializeTooltips();
    
    // Auto-hide alerts after 5 seconds
    autoHideAlerts();
    
    // Add form validation enhancements
    enhanceFormValidation();
    
    // Add keyboard shortcuts
    addKeyboardShortcuts();
    
    // Initialize search functionality
    initializeSearch();
});

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Auto-hide success alerts after 5 seconds
 */
function autoHideAlerts() {
    const alerts = document.querySelectorAll('.alert-success, .alert-info');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

/**
 * Enhance form validation with real-time feedback
 */
function enhanceFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(function(form) {
        const inputs = form.querySelectorAll('input, select, textarea');
        
        inputs.forEach(function(input) {
            input.addEventListener('blur', function() {
                validateField(input);
            });
            
            input.addEventListener('input', function() {
                clearFieldError(input);
            });
        });
    });
}

/**
 * Validate individual form field
 */
function validateField(field) {
    const value = field.value.trim();
    const fieldType = field.type;
    const isRequired = field.hasAttribute('required') || field.classList.contains('required');
    
    // Clear previous validation states
    field.classList.remove('is-valid', 'is-invalid');
    
    // Check if required field is empty
    if (isRequired && !value) {
        showFieldError(field, 'This field is required');
        return false;
    }
    
    // Validate specific field types
    switch (fieldType) {
        case 'number':
            if (value && (isNaN(value) || parseFloat(value) < 0)) {
                showFieldError(field, 'Please enter a valid positive number');
                return false;
            }
            break;
            
        case 'email':
            if (value && !isValidEmail(value)) {
                showFieldError(field, 'Please enter a valid email address');
                return false;
            }
            break;
    }
    
    // Field is valid
    if (value) {
        field.classList.add('is-valid');
    }
    return true;
}

/**
 * Show field error
 */
function showFieldError(field, message) {
    field.classList.add('is-invalid');
    
    let feedback = field.parentNode.querySelector('.invalid-feedback');
    if (!feedback) {
        feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        field.parentNode.appendChild(feedback);
    }
    feedback.textContent = message;
}

/**
 * Clear field error
 */
function clearFieldError(field) {
    field.classList.remove('is-invalid');
    const feedback = field.parentNode.querySelector('.invalid-feedback');
    if (feedback) {
        feedback.textContent = '';
    }
}

/**
 * Validate email format
 */
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Add keyboard shortcuts
 */
function addKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + N: Add new item
        if ((e.ctrlKey || e.metaKey) && e.key === 'n' && !e.shiftKey) {
            e.preventDefault();
            const addButton = document.querySelector('a[href*="add"]');
            if (addButton) {
                window.location.href = addButton.href;
            }
        }
        
        // Ctrl/Cmd + /: Focus search
        if ((e.ctrlKey || e.metaKey) && e.key === '/') {
            e.preventDefault();
            const searchInput = document.querySelector('input[name="search_query"]');
            if (searchInput) {
                searchInput.focus();
                searchInput.select();
            }
        }
        
        // Escape: Clear search/close modals
        if (e.key === 'Escape') {
            const searchInput = document.querySelector('input[name="search_query"]');
            if (searchInput && document.activeElement === searchInput) {
                searchInput.value = '';
                searchInput.blur();
            }
        }
    });
}

/**
 * Initialize search functionality
 */
function initializeSearch() {
    const searchInput = document.querySelector('input[name="search_query"]');
    if (!searchInput) return;
    
    let searchTimeout;
    
    searchInput.addEventListener('input', function() {
        clearTimeout(searchTimeout);
        
        // Debounce search to avoid too many requests
        searchTimeout = setTimeout(function() {
            // Could implement live search here if needed
        }, 300);
    });
}

/**
 * Confirm deletion with better UX
 */
function confirmDelete(itemId, itemName) {
    const modal = document.getElementById('deleteModal');
    if (!modal) return;
    
    const itemNameElement = document.getElementById('deleteItemName');
    const deleteForm = document.getElementById('deleteForm');
    
    if (itemNameElement) {
        itemNameElement.textContent = itemName;
    }
    
    if (deleteForm) {
        deleteForm.action = `/delete/${itemId}`;
    }
    
    const bootstrapModal = new bootstrap.Modal(modal);
    bootstrapModal.show();
    
    // Focus on cancel button for better UX
    modal.addEventListener('shown.bs.modal', function() {
        const cancelButton = modal.querySelector('.btn-secondary');
        if (cancelButton) {
            cancelButton.focus();
        }
    });
}

/**
 * Format currency values
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

/**
 * Calculate total value dynamically
 */
function updateTotalValue() {
    const quantityInput = document.querySelector('input[name="quantity"]');
    const priceInput = document.querySelector('input[name="price"]');
    const totalValueElement = document.getElementById('totalValue');
    
    if (!quantityInput || !priceInput || !totalValueElement) return;
    
    const quantity = parseFloat(quantityInput.value) || 0;
    const price = parseFloat(priceInput.value) || 0;
    const total = quantity * price;
    
    totalValueElement.textContent = formatCurrency(total);
}

/**
 * Show loading state for forms
 */
function showLoading(button) {
    if (!button) return;
    
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    button.disabled = true;
    
    // Store original text for restoration
    button.setAttribute('data-original-text', originalText);
}

/**
 * Hide loading state for forms
 */
function hideLoading(button) {
    if (!button) return;
    
    const originalText = button.getAttribute('data-original-text');
    if (originalText) {
        button.innerHTML = originalText;
        button.disabled = false;
        button.removeAttribute('data-original-text');
    }
}

/**
 * Add loading states to form submissions
 */
document.addEventListener('submit', function(e) {
    const form = e.target;
    const submitButton = form.querySelector('button[type="submit"]');
    
    if (submitButton) {
        showLoading(submitButton);
        
        // If form validation fails, restore button
        setTimeout(function() {
            if (form.classList.contains('was-validated') && !form.checkValidity()) {
                hideLoading(submitButton);
            }
        }, 100);
    }
});

/**
 * Stock level indicator helper
 */
function getStockLevelClass(quantity, threshold) {
    if (quantity === 0) return 'out-of-stock';
    if (quantity <= threshold) return 'low-stock';
    return 'in-stock';
}

/**
 * Auto-refresh for reports page
 */
function enableAutoRefresh(intervalMinutes = 5) {
    if (window.location.pathname.includes('/reports')) {
        setTimeout(function() {
            window.location.reload();
        }, intervalMinutes * 60 * 1000);
    }
}

// Enable auto-refresh for reports
enableAutoRefresh();

/**
 * Local storage helpers for form data
 */
function saveFormData(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const formData = new FormData(form);
    const data = {};
    
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    localStorage.setItem(`form_${formId}`, JSON.stringify(data));
}

function loadFormData(formId) {
    const savedData = localStorage.getItem(`form_${formId}`);
    if (!savedData) return;
    
    try {
        const data = JSON.parse(savedData);
        const form = document.getElementById(formId);
        if (!form) return;
        
        Object.keys(data).forEach(key => {
            const field = form.querySelector(`[name="${key}"]`);
            if (field && field.type !== 'hidden') {
                field.value = data[key];
            }
        });
    } catch (e) {
        console.warn('Could not load saved form data:', e);
    }
}

function clearFormData(formId) {
    localStorage.removeItem(`form_${formId}`);
}

// Export functions for global use
window.confirmDelete = confirmDelete;
window.formatCurrency = formatCurrency;
window.updateTotalValue = updateTotalValue;
window.showLoading = showLoading;
window.hideLoading = hideLoading;
