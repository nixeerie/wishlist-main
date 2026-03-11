from flask import Flask, render_template, request, redirect, url_for, flash, session
import json
import os
from datetime import datetime


app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# make logged_in available in all templates
@app.context_processor

def inject_logged_in():
    return {'logged_in': session.get('logged_in')}


@app.route('/')
def home():
    """Load wishlist.json and render the home template as an HTML table."""
    data_file = os.path.join(os.path.dirname(__file__), 'wishlist.json')
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            items = json.load(f)
    except Exception:
        print("Error loading wishlist.json. Ensure the file exists and is properly formatted.")
        items = []
    return render_template('home.html', items=items, logged_in=session.get('logged_in'))


# simple auth helper
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please log in to access that page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Basic login form with hardcoded credentials."""
    if session.get('logged_in'):
        return redirect(url_for('manage'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        # hardcoded single user for demo
        if username == 'admin' and password == 'password':
            session['logged_in'] = True
            flash('Logged in successfully.', 'success')
            return redirect(url_for('manage'))
        else:
            flash('Invalid credentials.', 'error')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('Logged out.', 'success')
    return redirect(url_for('home'))

@app.route('/manage')
@login_required
def manage():
    """Render the full table with edit/delete actions."""
    data_file = os.path.join(os.path.dirname(__file__), 'wishlist.json')
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            items = json.load(f)
    except Exception:
        items = []
    return render_template('manage.html', items=items, logged_in=session.get('logged_in'))


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_item():
    """Handle adding new items to the wishlist."""
    if request.method == 'POST':
        try:
            data_file = os.path.join(os.path.dirname(__file__), 'wishlist.json')
            
            # Load existing items
            try:
                with open(data_file, 'r', encoding='utf-8') as f:
                    items = json.load(f)
            except Exception:
                items = []
            
            # Create new item from form data
            new_item = {
                "id": len(items) + 1,
                "title": request.form.get('title'),
                "description": request.form.get('description', ''),
                "category": request.form.get('category'),
                "status": request.form.get('status', 'open'),
                "priority": int(request.form.get('priority', 1)),
                "image_url": request.form.get('image_url', ''),
                "link_url": request.form.get('link_url', ''),
                "timeframe": request.form.get('timeframe', ''),
                "date_added": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Add new item to list
            items.append(new_item)
            
            # Save to wishlist.json
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, indent=4, ensure_ascii=False)
            
            flash('Item added successfully!', 'success')
            return redirect(url_for('home'))
        
        except Exception as e:
            flash(f'Error adding item: {str(e)}', 'error')
            return redirect(url_for('add_item'))
    
    return render_template('add_item.html')


@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
@login_required
def edit_item(item_id):
    """Handle editing existing items in the wishlist."""
    data_file = os.path.join(os.path.dirname(__file__), 'wishlist.json')
    
    if request.method == 'POST':
        try:
            # Load existing items
            with open(data_file, 'r', encoding='utf-8') as f:
                items = json.load(f)
            
            # Find the item to edit
            item = next((i for i in items if i['id'] == item_id), None)
            if not item:
                flash('Item not found!', 'error')
                return redirect(url_for('home'))
            
            # Update item from form data
            item.update({
                "title": request.form.get('title'),
                "description": request.form.get('description', ''),
                "category": request.form.get('category'),
                "status": request.form.get('status', 'open'),
                "priority": int(request.form.get('priority', 1)),
                "image_url": request.form.get('image_url', ''),
                "link_url": request.form.get('link_url', ''),
                "timeframe": request.form.get('timeframe', '')
            })
            
            # Save to wishlist.json
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, indent=4, ensure_ascii=False)
            
            flash('Item updated successfully!', 'success')
            return redirect(url_for('home'))
        
        except Exception as e:
            flash(f'Error updating item: {str(e)}', 'error')
            return redirect(url_for('edit_item', item_id=item_id))
    
    # GET request: load item and render edit form
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            items = json.load(f)
        
        item = next((i for i in items if i['id'] == item_id), None)
        if not item:
            flash('Item not found!', 'error')
            return redirect(url_for('home'))
        
        return render_template('edit_item.html', item=item)
    
    except Exception as e:
        flash(f'Error loading item: {str(e)}', 'error')
        return redirect(url_for('home'))


@app.route('/delete/<int:item_id>', methods=['POST'])
@login_required
def delete_item(item_id):
    """Handle deleting items from the wishlist."""
    try:
        data_file = os.path.join(os.path.dirname(__file__), 'wishlist.json')
        
        # Load existing items
        with open(data_file, 'r', encoding='utf-8') as f:
            items = json.load(f)
        
        # Remove the item with the matching ID
        items = [i for i in items if i['id'] != item_id]
        
        # Save to wishlist.json
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(items, f, indent=4, ensure_ascii=False)
        
        flash('Item deleted successfully!', 'success')
        return redirect(url_for('home'))
    
    except Exception as e:
        flash(f'Error deleting item: {str(e)}', 'error')
        return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)
