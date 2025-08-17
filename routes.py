from flask import render_template, request, redirect, url_for, flash, jsonify
from sqlalchemy import or_, and_
from app import app, db
from models import InventoryItem, StockMovement
from forms import InventoryItemForm, SearchForm, StockMovementForm

@app.route('/')
def index():
    """Main inventory listing page with search and filtering"""
    search_form = SearchForm()
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Build query
    query = InventoryItem.query
    
    # Apply search filter
    search_query = request.args.get('search_query', '').strip()
    if search_query:
        query = query.filter(or_(
            InventoryItem.name.ilike(f'%{search_query}%'),
            InventoryItem.description.ilike(f'%{search_query}%')
        ))
    
    # Apply category filter
    category_filter = request.args.get('category_filter', '')
    if category_filter:
        query = query.filter(InventoryItem.category == category_filter)
    
    # Apply stock status filter
    stock_filter = request.args.get('stock_filter', '')
    if stock_filter == 'low_stock':
        query = query.filter(InventoryItem.quantity <= InventoryItem.low_stock_threshold)
    elif stock_filter == 'in_stock':
        query = query.filter(InventoryItem.quantity > 0)
    elif stock_filter == 'out_of_stock':
        query = query.filter(InventoryItem.quantity == 0)
    
    # Order by name
    query = query.order_by(InventoryItem.name)
    
    # Paginate results
    items = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get summary statistics
    total_items = InventoryItem.query.count()
    low_stock_count = InventoryItem.query.filter(
        InventoryItem.quantity <= InventoryItem.low_stock_threshold
    ).count()
    out_of_stock_count = InventoryItem.query.filter(InventoryItem.quantity == 0).count()
    total_value = db.session.query(db.func.sum(InventoryItem.quantity * InventoryItem.price)).scalar() or 0
    
    stats = {
        'total_items': total_items,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
        'total_value': total_value
    }
    
    return render_template('index.html', 
                         items=items, 
                         search_form=search_form,
                         stats=stats,
                         search_query=search_query,
                         category_filter=category_filter,
                         stock_filter=stock_filter)

@app.route('/add', methods=['GET', 'POST'])
def add_item():
    """Add a new inventory item"""
    form = InventoryItemForm()
    
    if form.validate_on_submit():
        try:
            item = InventoryItem(
                name=form.name.data,
                description=form.description.data,
                quantity=form.quantity.data,
                price=form.price.data,
                low_stock_threshold=form.low_stock_threshold.data,
                category=form.category.data if form.category.data else None
            )
            
            db.session.add(item)
            db.session.commit()
            
            # Record initial stock movement
            if item.quantity > 0:
                movement = StockMovement(
                    item_id=item.id,
                    movement_type='in',
                    quantity=item.quantity,
                    previous_quantity=0,
                    new_quantity=item.quantity,
                    notes='Initial stock'
                )
                db.session.add(movement)
                db.session.commit()
            
            flash(f'Item "{item.name}" has been added successfully!', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding item: {str(e)}', 'danger')
    
    return render_template('add_item.html', form=form)

@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
def edit_item(item_id):
    """Edit an existing inventory item"""
    item = InventoryItem.query.get_or_404(item_id)
    form = InventoryItemForm(obj=item)
    
    if form.validate_on_submit():
        try:
            old_quantity = item.quantity
            
            item.name = form.name.data
            item.description = form.description.data
            item.price = form.price.data
            item.low_stock_threshold = form.low_stock_threshold.data
            item.category = form.category.data if form.category.data else None
            
            # Check if quantity changed
            new_quantity = form.quantity.data
            if old_quantity != new_quantity:
                item.quantity = new_quantity
                
                # Record stock movement
                movement_type = 'adjustment'
                quantity_change = new_quantity - old_quantity
                
                movement = StockMovement(
                    item_id=item.id,
                    movement_type=movement_type,
                    quantity=abs(quantity_change),
                    previous_quantity=old_quantity,
                    new_quantity=new_quantity,
                    notes=f'Quantity adjusted during edit'
                )
                db.session.add(movement)
            
            db.session.commit()
            flash(f'Item "{item.name}" has been updated successfully!', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating item: {str(e)}', 'danger')
    
    return render_template('edit_item.html', form=form, item=item)

@app.route('/delete/<int:item_id>', methods=['POST'])
def delete_item(item_id):
    """Delete an inventory item"""
    item = InventoryItem.query.get_or_404(item_id)
    
    try:
        # Delete associated stock movements first
        StockMovement.query.filter_by(item_id=item.id).delete()
        
        item_name = item.name
        db.session.delete(item)
        db.session.commit()
        
        flash(f'Item "{item_name}" has been deleted successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting item: {str(e)}', 'danger')
    
    return redirect(url_for('index'))

@app.route('/stock_movement/<int:item_id>', methods=['GET', 'POST'])
def stock_movement(item_id):
    """Handle stock movements (in/out/adjustment)"""
    item = InventoryItem.query.get_or_404(item_id)
    form = StockMovementForm()
    
    if form.validate_on_submit():
        try:
            old_quantity = item.quantity
            movement_type = form.movement_type.data
            quantity = form.quantity.data
            
            # Calculate new quantity based on movement type
            if movement_type == 'in':
                new_quantity = old_quantity + quantity
            elif movement_type == 'out':
                new_quantity = max(0, old_quantity - quantity)
                if old_quantity < quantity:
                    flash(f'Warning: Attempted to remove {quantity} items, but only {old_quantity} were available. Quantity set to 0.', 'warning')
            else:  # adjustment
                new_quantity = quantity
            
            # Update item quantity
            item.quantity = new_quantity
            
            # Record movement
            movement = StockMovement(
                item_id=item.id,
                movement_type=movement_type,
                quantity=quantity,
                previous_quantity=old_quantity,
                new_quantity=new_quantity,
                notes=form.notes.data
            )
            
            db.session.add(movement)
            db.session.commit()
            
            flash(f'Stock movement recorded successfully! New quantity: {new_quantity}', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error recording stock movement: {str(e)}', 'danger')
    
    # Get recent movements for this item
    recent_movements = StockMovement.query.filter_by(item_id=item.id)\
                                         .order_by(StockMovement.timestamp.desc())\
                                         .limit(10).all()
    
    return render_template('stock_movement.html', 
                         form=form, 
                         item=item, 
                         movements=recent_movements)

@app.route('/reports')
def reports():
    """Generate inventory reports"""
    # Low stock items
    low_stock_items = InventoryItem.query.filter(
        InventoryItem.quantity <= InventoryItem.low_stock_threshold
    ).order_by(InventoryItem.quantity).all()
    
    # Out of stock items
    out_of_stock_items = InventoryItem.query.filter(
        InventoryItem.quantity == 0
    ).order_by(InventoryItem.name).all()
    
    # Top value items
    top_value_items = InventoryItem.query.filter(
        InventoryItem.quantity > 0
    ).order_by((InventoryItem.quantity * InventoryItem.price).desc()).limit(10).all()
    
    # Category summary
    category_summary = db.session.query(
        InventoryItem.category,
        db.func.count(InventoryItem.id).label('item_count'),
        db.func.sum(InventoryItem.quantity).label('total_quantity'),
        db.func.sum(InventoryItem.quantity * InventoryItem.price).label('total_value')
    ).group_by(InventoryItem.category).all()
    
    # Recent stock movements
    recent_movements = StockMovement.query.join(InventoryItem)\
                                         .order_by(StockMovement.timestamp.desc())\
                                         .limit(20).all()
    
    return render_template('reports.html',
                         low_stock_items=low_stock_items,
                         out_of_stock_items=out_of_stock_items,
                         top_value_items=top_value_items,
                         category_summary=category_summary,
                         recent_movements=recent_movements)

@app.route('/item/<int:item_id>')
def item_detail(item_id):
    """View detailed information about a specific item"""
    item = InventoryItem.query.get_or_404(item_id)
    movements = StockMovement.query.filter_by(item_id=item.id)\
                                  .order_by(StockMovement.timestamp.desc())\
                                  .limit(50).all()
    
    return render_template('item_detail.html', item=item, movements=movements)

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500
