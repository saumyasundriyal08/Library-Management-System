// Form validation functions for Library Management System

// Validate book search form - at least one field must be filled
function validateBookSearch() {
  const title = document.getElementById("title")?.value.trim();
  const author = document.getElementById("author")?.value.trim();
  const serial = document.getElementById("serial")?.value.trim();
  const errorElement = document.getElementById("search-error");
  
  if (!title && !author && !serial) {
    if (errorElement) {
      errorElement.textContent = "Please fill at least one search field";
      errorElement.style.display = "block";
    } else {
      alert("Please fill at least one search field");
    }
    return false;
  }
  
  if (errorElement) errorElement.style.display = "none";
  return true;
}

// Set default return date to 15 days after issue date
function setDefaultReturnDate() {
  const issueDate = document.getElementById('issue_date');
  const returnDate = document.getElementById('return_date');
  
  if (issueDate && returnDate) {
    // Set today as min date for issue date
    const today = new Date();
    const year = today.getFullYear();
    const month = String(today.getMonth() + 1).padStart(2, '0');
    const day = String(today.getDate()).padStart(2, '0');
    issueDate.min = `${year}-${month}-${day}`;
    
    // Set default return date when issue date changes
    issueDate.addEventListener('change', function() {
      if (this.value) {
        const date = new Date(this.value);
        date.setDate(date.getDate() + 15);
        
        // Format date as YYYY-MM-DD
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        returnDate.value = `${year}-${month}-${day}`;
      }
    });
  }
}

// Validate fine payment form
function validateFinePayment() {
  const fineAmount = parseFloat(document.getElementById('fine_amount')?.value || 0);
  const finePaid = document.getElementById('fine_paid')?.checked;
  
  if (fineAmount > 0 && !finePaid) {
    alert("Please check 'Fine Paid' to confirm payment");
    return false;
  }
  
  return true;
}

// Initialize all validations when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
  // Initialize search form validation
  const searchForm = document.getElementById('book-search-form');
  if (searchForm) {
    searchForm.addEventListener('submit', function(e) {
      if (!validateBookSearch()) {
        e.preventDefault();
      }
    });
  }
  
  // Initialize issue date and return date handling
  setDefaultReturnDate();
  
  // Initialize fine payment validation
  const fineForm = document.getElementById('fine-form');
  if (fineForm) {
    fineForm.addEventListener('submit', function(e) {
      if (!validateFinePayment()) {
        e.preventDefault();
      }
    });
  }
});
