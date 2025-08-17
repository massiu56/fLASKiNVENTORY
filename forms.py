from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, FloatField, SelectField
from wtforms.validators import DataRequired, NumberRange, Length, Optional

class InventoryItemForm(FlaskForm):
    name = StringField('Item Name', validators=[
        DataRequired(message='Item name is required'),
        Length(min=1, max=100, message='Name must be between 1 and 100 characters')
    ])
    
    description = TextAreaField('Description', validators=[
        Optional(),
        Length(max=500, message='Description cannot exceed 500 characters')
    ])
    
    quantity = IntegerField('Quantity', validators=[
        DataRequired(message='Quantity is required'),
        NumberRange(min=0, message='Quantity cannot be negative')
    ])
    
    price = FloatField('Price', validators=[
        DataRequired(message='Price is required'),
        NumberRange(min=0, message='Price cannot be negative')
    ])
    
    low_stock_threshold = IntegerField('Low Stock Threshold', validators=[
        DataRequired(message='Low stock threshold is required'),
        NumberRange(min=0, message='Threshold cannot be negative')
    ], default=10)
    
    category = SelectField('Category', choices=[
        ('', 'Select Category'),
        ('electronics', 'Electronics'),
        ('clothing', 'Clothing'),
        ('books', 'Books'),
        ('food', 'Food & Beverages'),
        ('tools', 'Tools & Equipment'),
        ('office', 'Office Supplies'),
        ('other', 'Other')
    ], validators=[Optional()])

class SearchForm(FlaskForm):
    search_query = StringField('Search', validators=[Optional()])
    category_filter = SelectField('Category', choices=[
        ('', 'All Categories'),
        ('electronics', 'Electronics'),
        ('clothing', 'Clothing'),
        ('books', 'Books'),
        ('food', 'Food & Beverages'),
        ('tools', 'Tools & Equipment'),
        ('office', 'Office Supplies'),
        ('other', 'Other')
    ], validators=[Optional()])
    stock_filter = SelectField('Stock Status', choices=[
        ('', 'All Items'),
        ('low_stock', 'Low Stock Only'),
        ('in_stock', 'In Stock Only'),
        ('out_of_stock', 'Out of Stock Only')
    ], validators=[Optional()])

class StockMovementForm(FlaskForm):
    movement_type = SelectField('Movement Type', choices=[
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
        ('adjustment', 'Adjustment')
    ], validators=[DataRequired()])
    
    quantity = IntegerField('Quantity', validators=[
        DataRequired(message='Quantity is required'),
        NumberRange(min=1, message='Quantity must be at least 1')
    ])
    
    notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=200, message='Notes cannot exceed 200 characters')
    ])
