from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import os
import pandas as pd
from esg_agent import ESGAgent
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = 'esg_agent_secret_key'

UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)

    file = request.files['file']
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)

    if file and file.filename.endswith(('.csv', '.xlsx')):
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        # Store file path in session for analysis
        session_file = os.path.join(app.config['UPLOAD_FOLDER'], 'current_data.csv')
        if filename.endswith('.xlsx'):
            df = pd.read_excel(file_path)
            df.to_csv(session_file, index=False)
        else:
            # Copy CSV file
            with open(file_path, 'rb') as src, open(session_file, 'wb') as dst:
                dst.write(src.read())

        flash('File uploaded successfully!')
        return redirect(url_for('analyze'))
    else:
        flash('Invalid file format. Please upload CSV or Excel file.')
        return redirect(request.url)

@app.route('/analyze')
def analyze():
    data_file = os.path.join(app.config['UPLOAD_FOLDER'], 'current_data.csv')
    if not os.path.exists(data_file):
        flash('No data file found. Please upload data first.')
        return redirect(url_for('index'))

    try:
        agent = ESGAgent(data_file)
        results = agent.run_full_analysis(
            include_visualizations=True,
            include_benchmark=True,
            include_forecast=True,
            industry=request.args.get('industry', 'technology')
        )

        return render_template('results.html', results=results)
    except Exception as e:
        flash(f'Analysis failed: {str(e)}')
        return redirect(url_for('index'))

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(os.getcwd(), filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        flash('File not found')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
