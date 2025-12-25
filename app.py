
import os
import pandas as pd
from flask import Flask, request, jsonify, render_template
import google.generativeai as genai
import requests
from bs4 import BeautifulSoup

# Configure the Gemini API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)

# In-memory data store
df = None

def convert_google_drive_url(url):
    """Converts a Google Drive shareable URL to a direct download link."""
    try:
        file_id = url.split('/d/')[1].split('/')[0]
        return f'https://drive.google.com/uc?export=download&id={file_id}'
    except IndexError:
        return url

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/load_data', methods=['POST'])
def load_data():
    global df
    try:
        csv_url = request.json['csv_url']
        download_url = convert_google_drive_url(csv_url)
        df = pd.read_csv(download_url)
        # Get unique universities and years for dropdowns
        universities = df['university'].unique().tolist()
        years = df['year'].unique().tolist()
        return jsonify({'success': True, 'message': 'Data loaded successfully!', 'universities': universities, 'years': years})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error loading data: {e}'}), 500

@app.route('/get_guide', methods=['POST'])
def get_guide():
    try:
        university = request.json['university']
        year = int(request.json['year'])
        
        # Find the row that matches the university and year
        guide_row = df[(df['university'] == university) & (df['year'] == year)]
        
        if not guide_row.empty:
            guide_url = guide_row.iloc[0]['url']
            return jsonify({'success': True, 'url': guide_url})
        else:
            return jsonify({'success': False, 'message': 'Guide not found for the selected university and year.'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error getting guide: {e}'}), 500

@app.route('/ask', methods=['POST'])
def ask_ai():
    try:
        question = request.json['question']
        university = request.json['university']
        year = int(request.json['year'])

        if df is None:
            return jsonify({'answer': 'Please load data before asking a question.'})

        # Find the URL for the selected university and year
        guide_row = df[(df['university'] == university) & (df['year'] == year)]
        if guide_row.empty:
            return jsonify({'answer': 'Could not find the guide for the selected university and year.'})
        
        guide_url = guide_row.iloc[0]['url']

        # Scrape the content from the URL
        response = requests.get(guide_url)
        soup = BeautifulSoup(response.content, 'html.parser')
        # This is a simple scrape. Might need to be adjusted for specific site structures.
        scraped_text = ' '.join(p.text for p in soup.find_all('p'))

        # Create the prompt for the generative model
        prompt = f'Based on the following text from the university guide, please answer the question.\n\nText:\n{scraped_text}\n\nQuestion: {question}'

        # Call the generative model
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)

        return jsonify({'answer': response.text})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
