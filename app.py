from flask import Flask, render_template, redirect, request
import uuid
from database_manager import add_entry, get_data, delete_entry

from datetime import datetime


app = Flask(__name__)


def show_data(arg_list):
    
    paste_id, title, content, expiry, is_password, password, language, is_one_view = arg_list
    
    
    current_time = datetime.now().timestamp()
                
    if current_time > expiry:
        delete_entry(paste_id)
        return render_template("404.html")
            
    else:
                
        if is_one_view == 'on':
            if paste_id:
                        
                delete_entry(paste_id)
                        
                return render_template("view_paste.html", paste_id=paste_id, title=title, content=content)            
                
        elif is_one_view == 'off':
                    
                
            if paste_id:
                        
                return render_template("view_paste.html", paste_id=paste_id, title=title, content=content)


def generate_uid():
    new_uuid = uuid.uuid4()
    final_id = str(new_uuid)[0:4]
    return final_id

@app.route('/', methods=['GET', 'POST'])
def home():
    
    if request.method == "POST":
        
        title = request.form.get('title')
        
        content = request.form.get('content')
        
        expiry = request.form.get('expiry')
        
        is_password_protected = request.form.get('is_password_protected')
        
        password = request.form.get('password', default=0)
        
        language = request.form.get('language')
        
        burn_after_read = request.form.get('burn_after_read')
        
        uid = generate_uid()
        
        if not is_password_protected:
            is_password_protected = "off"
             
        if not burn_after_read:
            burn_after_read = 'off'
            
        current_datetime = datetime.now()
        
        current_epoch = current_datetime.timestamp()
        
        expiry_mapping = {'never': 33318809528, '3h': current_epoch+10800, '24h': current_epoch+86400, '1w': current_epoch+604800, '1m': current_epoch+2678400}
        
        expiry = expiry_mapping[expiry]
            
        
        add_entry(uid, title, content, expiry, is_password_protected, password, language, burn_after_read)
        
        
        return redirect(f'/{uid}')
    
    else:
        return render_template('home.html')


@app.route('/<uid>', methods=['GET', 'POST'])
def view_paste(uid):
    paste_data = get_data(uid)
    
    if len(paste_data) != 0:
        paste_id, title, content, expiry, is_password, password, language, is_one_view = paste_data[0]
        
        
        if is_password == "on":
            
            if request.method == 'GET':
                return render_template('password.html')
            
            elif request.method == 'POST':
            
                user_provided_password = request.form.get('password')
                   
                if user_provided_password == str(password):
                    return show_data(paste_data[0])
                    
                else:
                    return render_template('password.html')
            
        else:
            
            return show_data(paste_data[0])
       
        
    else:
        return render_template("404.html")

@app.route('/about', methods=['GET'])
def about():
    return render_template('about.html')



app.run(debug=True)
