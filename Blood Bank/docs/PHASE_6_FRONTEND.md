# Phase 6: Frontend Development

## Overview

This phase implements the user interface for the Blood Bank Management System using HTML templates, CSS styling, and JavaScript for interactivity. The frontend integrates seamlessly with the Flask backend created in Phase 5.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| **Template Engine** | Jinja2 (Flask default) |
| **Styling** | Custom CSS with CSS Variables |
| **Icons** | Font Awesome 6.4 |
| **JavaScript** | Vanilla JS (ES6+) |
| **Design Pattern** | Mobile-first responsive |

---

## Project Structure

```
app/
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet (700+ lines)
│   └── js/
│       └── main.js            # JavaScript functionality
│
└── templates/
    ├── base.html              # Base template with layout
    │
    ├── auth/
    │   ├── login.html         # Login page
    │   ├── register_hospital.html  # Hospital registration
    │   └── profile.html       # User profile page
    │
    ├── dashboard/
    │   ├── staff.html         # Staff dashboard
    │   ├── hospital.html      # Hospital dashboard
    │   └── admin.html         # Admin dashboard
    │
    ├── donor/
    │   ├── index.html         # Donor list
    │   ├── create.html        # Register donor
    │   ├── view.html          # Donor details
    │   ├── edit.html          # Edit donor
    │   └── eligible.html      # Eligible donors
    │
    ├── blood_unit/
    │   ├── index.html         # Blood units list
    │   ├── view.html          # Unit details
    │   ├── donate.html        # Record donation
    │   ├── availability.html  # Blood availability
    │   ├── expiring.html      # Expiring units
    │   └── test_results.html  # Enter test results
    │
    ├── blood_request/
    │   ├── index.html         # All requests list
    │   ├── pending.html       # Pending requests
    │   ├── create.html        # Create request
    │   └── view.html          # Request details
    │
    └── hospital/
        ├── index.html         # Hospital list
        └── view.html          # Hospital details
```

---

## Design System

### Color Variables

```css
:root {
    --primary-color: #dc3545;      /* Blood red */
    --primary-dark: #c82333;
    --secondary-color: #6c757d;
    --success-color: #28a745;
    --warning-color: #ffc107;
    --danger-color: #dc3545;
    --info-color: #17a2b8;
    --blood-gradient: linear-gradient(135deg, #dc3545 0%, #8b0000 100%);
}
```

### Typography

- **Font Family**: Segoe UI, Tahoma, Geneva, Verdana, sans-serif
- **Base Font Size**: 16px (1rem)
- **Line Height**: 1.6

### Component Classes

| Component | Classes |
|-----------|---------|
| **Buttons** | `.btn`, `.btn-primary`, `.btn-success`, `.btn-warning`, `.btn-danger`, `.btn-outline` |
| **Cards** | `.card`, `.card-header`, `.card-body`, `.card-footer` |
| **Forms** | `.form-group`, `.form-control`, `.form-row` |
| **Tables** | `.table-responsive`, standard `<table>` |
| **Badges** | `.badge`, `.badge-primary`, `.badge-success`, `.badge-warning`, `.badge-danger` |
| **Alerts** | `.alert`, `.alert-success`, `.alert-danger`, `.alert-warning`, `.alert-info` |
| **Stats** | `.stat-card`, `.stat-icon`, `.stat-info` |
| **Blood Cards** | `.blood-card`, `.blood-type`, `.blood-count`, `.blood-label` |

---

## Page Layouts

### 1. Login Page
- Centered card layout
- Blood gradient header
- User type selection (Staff/Hospital)
- Links to registration and blood availability

### 2. Dashboard Layout
- Fixed sidebar navigation (250px)
- Role-based menu items
- Top bar with user actions
- Flash message display
- Responsive collapse on mobile

### 3. List Pages
- Card with header actions
- Search functionality
- Responsive tables
- Status badges
- Pagination-ready structure

### 4. Form Pages
- Two-column layout (8/4 split)
- Grouped form sections
- Sidebar with help info
- Validation styling

### 5. Detail Pages
- Two-column layout
- Information tables
- Action widgets
- Related data sections

---

## Key Features

### 1. Blood Availability Grid

```html
<div class="blood-grid">
    <div class="blood-card sufficient-stock">
        <div class="blood-type">A+</div>
        <div class="blood-count">25</div>
        <div class="blood-label">Units Available</div>
    </div>
</div>
```

Stock status classes:
- `.sufficient-stock` - Green border (> minimum)
- `.moderate-stock` - Yellow border (at minimum)
- `.low-stock` - Red border (below minimum)

### 2. Priority Indicators

```html
<span class="priority-emergency">Emergency</span>
<span class="priority-urgent">Urgent</span>
<span class="priority-normal">Normal</span>
```

Emergency priority includes pulse animation.

### 3. Status Badges

```html
<span class="badge status-available">Available</span>
<span class="badge status-pending">Pending</span>
<span class="badge status-expired">Expired</span>
<span class="badge status-issued">Issued</span>
```

### 4. Dashboard Widgets

```html
<div class="widget">
    <div class="widget-header">
        <h4>Widget Title</h4>
    </div>
    <div class="widget-body">
        <ul class="widget-list">
            <li>Item content</li>
        </ul>
    </div>
</div>
```

---

## JavaScript Features

### 1. Auto-dismiss Alerts
Alerts automatically fade out after 5 seconds.

### 2. Form Validation
Client-side validation with visual feedback.

### 3. Confirm Dialogs
Delete/dangerous actions require confirmation.

### 4. Auto-date/time
Date inputs default to today, time inputs default to current time.

### 5. Priority Styling
Priority dropdown changes color based on selection.

---

## Responsive Breakpoints

| Breakpoint | Behavior |
|------------|----------|
| `> 992px` | Full layout with sidebar |
| `768px - 992px` | Collapsed sidebar (icons only) |
| `< 768px` | Stacked layout, full-width forms |
| `< 576px` | Hidden sidebar, mobile-optimized |

---

## Template Inheritance

```
base.html
├── Logged-in layout (sidebar + topbar)
│   ├── dashboard/staff.html
│   ├── dashboard/hospital.html
│   ├── dashboard/admin.html
│   ├── donor/*.html
│   ├── blood_unit/*.html
│   ├── blood_request/*.html
│   └── hospital/*.html
│
└── Public layout (no sidebar)
    ├── auth/login.html
    └── auth/register_hospital.html
```

---

## User Roles & Views

### Staff Dashboard
- Total available units statistic
- Pending requests count
- Today's donations
- Expiring soon alerts
- Blood inventory grid
- Recent donations table
- Quick action buttons

### Hospital Dashboard
- Welcome message
- Request statistics
- Blood availability check
- Quick request form
- Recent request history
- Contact information

### Admin Dashboard
- System-wide statistics
- Monthly report
- Complete inventory status
- Request analytics
- Staff overview
- Low stock alerts

---

## Screenshots Reference

### Login Page
- Clean, centered login form
- Blood-themed gradient header
- User type dropdown

### Staff Dashboard
- 4 stat cards at top
- Blood inventory grid (8 blood types)
- Recent donations table
- Pending requests widget
- Expiring units alert
- Quick actions panel

### Blood Availability
- 8 blood type cards in grid
- Color-coded stock status
- Compatibility chart table
- Request button for hospitals

### Donation Form
- Donor selection dropdown
- Collection details section
- Pre-donation vitals fields
- Helpful sidebar info

---

## Accessibility Features

- Semantic HTML5 elements
- ARIA labels on interactive elements
- Sufficient color contrast
- Keyboard navigation support
- Focus indicators on form elements
- Screen reader compatible structure

---

## File Summary

| File | Lines | Description |
|------|-------|-------------|
| `style.css` | 750+ | Complete stylesheet |
| `main.js` | 200+ | JavaScript functionality |
| `base.html` | 150+ | Base layout template |
| `login.html` | 60+ | Login page |
| `staff.html` | 180+ | Staff dashboard |
| `hospital.html` | 150+ | Hospital dashboard |
| `admin.html` | 200+ | Admin dashboard |
| Other templates | 50-150 | Various CRUD pages |

**Total: 23 HTML templates created**

---

## Running the Application

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure database** (in `.env`):
   ```
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=blood_bank
   SECRET_KEY=your-secret-key
   ```

3. **Run the application**:
   ```bash
   python run.py
   ```

4. **Access the application**:
   - Open browser to `http://localhost:5000`
   - Login as staff or register as hospital

---

## Next Steps

- **Phase 7**: Testing and Deployment
  - Unit testing
  - Integration testing
  - Security audit
  - Performance optimization
  - Production deployment

---

*Frontend phase completed. The Blood Bank Management System now has a fully functional, responsive, and modern user interface.*
