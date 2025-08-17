# Inventory Management System

## Overview

This is a Flask-based inventory management system that allows users to track, manage, and monitor inventory items. The application provides functionality for adding, editing, searching, and filtering inventory items, along with low stock alerts and reporting capabilities. The system is designed to be simple yet comprehensive, suitable for small to medium-sized businesses that need to track their inventory efficiently.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework Architecture
The application uses Flask as the web framework with a traditional MVC (Model-View-Controller) pattern. The architecture follows Flask best practices with separated concerns:

- **Models** (`models.py`): Defines database entities using SQLAlchemy ORM
- **Views** (`routes.py`): Handles HTTP requests and responses
- **Templates** (`templates/`): Jinja2 templates for HTML rendering
- **Forms** (`forms.py`): WTForms for form validation and rendering

### Database Design
Uses SQLAlchemy ORM with support for multiple database backends:
- **Default**: SQLite for development (file-based database)
- **Production**: Configurable via `DATABASE_URL` environment variable
- **Connection Management**: Includes connection pooling with 300-second recycle time and pre-ping validation

#### Core Models:
- **InventoryItem**: Main entity storing item details (name, description, quantity, price, category, stock thresholds)
- **StockMovement**: Tracks inventory changes with movement history (in, out, adjustments)

### Frontend Architecture
- **Bootstrap**: Dark theme UI framework for responsive design
- **Font Awesome**: Icon library for enhanced visual elements
- **Vanilla JavaScript**: Client-side functionality for form validation, tooltips, and user experience enhancements
- **Jinja2 Templates**: Server-side template rendering with template inheritance

### Form Handling and Validation
- **WTForms**: Server-side form validation with comprehensive field validation
- **CSRF Protection**: Built-in Flask-WTF CSRF token protection
- **Client-side Enhancement**: JavaScript-based real-time validation feedback

### Search and Filtering System
Implements comprehensive search capabilities:
- **Text Search**: Case-insensitive search across item names and descriptions
- **Category Filtering**: Predefined categories (Electronics, Clothing, Books, etc.)
- **Stock Status Filtering**: Low stock, in stock, out of stock filters
- **Pagination**: Built-in pagination support for large datasets

### Business Logic Features
- **Low Stock Alerts**: Configurable threshold-based stock monitoring
- **Stock Movement Tracking**: Historical record of all inventory changes
- **Reporting Dashboard**: Summary statistics and low stock reports
- **CRUD Operations**: Complete Create, Read, Update, Delete functionality

## External Dependencies

### Python Packages
- **Flask**: Core web framework
- **Flask-SQLAlchemy**: Database ORM integration
- **Flask-WTF**: Form handling and CSRF protection
- **WTForms**: Form validation library
- **Werkzeug**: WSGI utilities and proxy fix middleware

### Frontend Libraries
- **Bootstrap**: CSS framework (via CDN)
- **Font Awesome**: Icon library (via CDN)
- **Bootstrap JavaScript**: Client-side components

### Infrastructure Dependencies
- **Database**: SQLite (default) or PostgreSQL/MySQL (via DATABASE_URL)
- **Session Management**: Flask sessions with configurable secret key
- **Proxy Support**: Werkzeug ProxyFix for deployment behind reverse proxies

### Environment Configuration
- **DATABASE_URL**: Database connection string
- **SESSION_SECRET**: Flask session encryption key
- **Debug Mode**: Configurable for development vs production