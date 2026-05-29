import os
import pymysql
from flask import Flask, render_template, request, url_for, session, redirect, flash
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

load_dotenv()

UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -----------------------------------MySQL connection ---------------------------------------------

DB_CONFIG = {
    'host':        os.environ.get('DB_HOST'),
    'user':        os.environ.get('DB_USER'),
    'password':    os.environ.get('DB_PASSWORD'),
    'database':    os.environ.get('DB_NAME'),
    'cursorclass': pymysql.cursors.DictCursor 
}

def get_db():
    return pymysql.connect(**DB_CONFIG)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_image(file):
    """Save uploaded image; return filename or None."""
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        return filename
    return None


# ----------------------------------------Routes -------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/portal', methods = ['POST', 'GET'])
def portal():
    if request.method == 'POST':
        firstname = request.form.get('firstname',  '').strip()
        middlename = request.form.get('middlename', '').strip()
        lastname = request.form.get('lastname', '').strip()
        email = request.form.get('email', '').strip()
        dob = request.form.get('date_of_birth', '').strip()
        gender = request.form.get('sex', '').strip()
        phone = request.form.get('phonenumber', '').strip()
        address = request.form.get('address',     '').strip()
        region = request.form.get('region',      '').strip()
        district = request.form.get('district',    '').strip()
        next_of_kin = request.form.get('next_of_kin', '').strip()
        exam_score  = request.form.get('exam_score',  '').strip()

        if not firstname or not lastname or not email or not dob:
            flash('Firsname, Lastname, email, and date of birth are required.', 'error')

            return render_template('portal.html')
        
        # Use score to decide the addmission status
        try:
            score = int(exam_score) if exam_score else None
        
        except ValueError:
            score = None
            flash('Exam score must be a number.', 'error')
            return render_template('portal.html')
        
        # Reject scores above 100
        if score is not None and score > 100:
            flash('Exam score cannot exceed 100.', 'error')
            return render_template('portal.html')

        admission_status = 'admitted' if score is not None and score >= 75 else 'undecided'

        image_filename = save_image(request.files.get('image'))

        try: 
            conn = get_db()
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""INSERT INTO students
                                (image, firstname, middlename, lastname, email, date_of_birth, 
                                gender, phonenumber, address, region, district, next_of_kin, exam_score, admission_status)
                                VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                                (image_filename, firstname, middlename, lastname, email, 
                                 dob, gender, phone, address, region, district, next_of_kin, score, admission_status))
                    conn.commit()

            flash('Application submitted successfully!', 'success')
            return redirect(url_for('admiss_portal'))
        except pymysql.err.IntegrityError:
            flash('A student with that email already exists.', 'error')
        
        except Exception as e:
            flash(f'An error occured: {e}', 'error')
    return render_template('portal.html')



@app.route('/admiss_portal')
def admiss_portal():
    q = request.args.get('q', '').strip()
    admission_status = request.args.get('admission_status', '').strip()
    gender = request.args.get('gender', '').strip()
    min_score = request.args.get('min_score', '').strip()

    sql = 'SELECT * FROM students WHERE 1=1'
    params = []

    if q:
        sql += " AND (firstname LIKE %s OR lastname LIKE %s OR middlename LIKE %s)"
        like = f"%{q}%"
        params.extend([like, like, like])
    
    if admission_status:
        sql += " AND admission_status = %s"
        params.append(admission_status)

    if gender:
        sql += " AND gender = %s"
        params.append(gender)

    if min_score.isdigit():
        sql += " AND exam_score >= %s"
        params.append(int(min_score))

    sql += " ORDER BY created_at DESC"

    try:
        conn = get_db()
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                students = cur.fetchall()
    except Exception as e:
        flash(f'Could not load records: {e}', 'error')
        students = []

    return render_template('admiss_portal.html', students=students)







@app.route('/student/<int:id>')
def student_detail(id):
    try:
        conn = get_db()
        with conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM students WHERE id = %s", (id,))
                student = cur.fetchone()
        if not student:
            flash('Student not found.', 'error')
            return redirect(url_for('admiss_portal'))
    except Exception as e:
        flash(f'Error: {e}', 'error')
        return redirect(url_for('admiss_portal'))

    return render_template('student_detail.html', student=student)




@app.route('/student/<int:id>/status', methods=['POST'])
def student_update_status(id):
    new_status = request.form.get('admission_status', '').strip()
    if new_status not in ('admitted', 'undecided'):
        flash('Invalid status value.', 'error')
        return redirect(url_for('student_detail', id=id))
    try:
        conn = get_db()
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE students SET admission_status = %s WHERE id = %s",
                    (new_status, id)
                )
            conn.commit()
        flash(f'Status updated to "{new_status}".', 'success')
    except Exception as e:
        flash(f'Update failed: {e}', 'error')
    return redirect(url_for('student_detail', id=id))





@app.route('/student/<int:id>/delete', methods=['POST'])
def student_delete(id):
    try:
        conn = get_db()
        with conn:
            with conn.cursor() as cur:
                cur.execute("SELECT image FROM students WHERE id = %s", (id,))
                row = cur.fetchone()
                if row and row['image']:
                    img_path = os.path.join(app.config['UPLOAD_FOLDER'], row['image'])
                    if os.path.exists(img_path):
                        os.remove(img_path)
                cur.execute("DELETE FROM students WHERE id = %s", (id,))
            conn.commit()
        flash('Student record deleted.', 'success')
    except Exception as e:
        flash(f'Delete failed: {e}', 'error')

    return redirect(url_for('admiss_portal'))










if __name__ == '__main__':
    app.run(debug=True)