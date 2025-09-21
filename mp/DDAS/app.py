import os
import hashlib
import requests
import tempfile
from datetime import datetime
from urllib.parse import urlparse
from flask import Flask, render_template, request, jsonify
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'ddas_db',
    'user': 'root',
    'password': 'your_mysql_password'  # Change this to your MySQL password
}

# Ensure downloads directory exists
DOWNLOADS_DIR = './downloads'
if not os.path.exists(DOWNLOADS_DIR):
    os.makedirs(DOWNLOADS_DIR)

def get_db_connection():
    """Create and return a database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def get_file_hash(file_path):
    """Calculate SHA-256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def get_file_info_from_url(url):
    """Get file information from URL headers without downloading the full file."""
    try:
        response = requests.head(url, allow_redirects=True, timeout=30)
        response.raise_for_status()
        
        # Extract file name from URL or Content-Disposition header
        file_name = None
        if 'Content-Disposition' in response.headers:
            content_disposition = response.headers['Content-Disposition']
            if 'filename=' in content_disposition:
                file_name = content_disposition.split('filename=')[1].strip('"')
        
        if not file_name:
            parsed_url = urlparse(url)
            file_name = os.path.basename(parsed_url.path) or 'unknown_file'
        
        # Get file size
        file_size = response.headers.get('Content-Length')
        if file_size:
            file_size = int(file_size)
        else:
            file_size = 0
        
        return file_name, file_size
    except Exception as e:
        print(f"Error getting file info: {e}")
        return None, None

def check_duplicate_by_size(file_size):
    """Check if files with the same size exist in the database."""
    connection = get_db_connection()
    if not connection:
        return []
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM download_log WHERE file_size = %s"
        cursor.execute(query, (file_size,))
        results = cursor.fetchall()
        return results
    except Error as e:
        print(f"Error checking duplicate by size: {e}")
        return []
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def check_duplicate_by_hash(file_hash):
    """Check if a file with the same hash exists in the database."""
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM download_log WHERE file_hash = %s"
        cursor.execute(query, (file_hash,))
        result = cursor.fetchone()
        return result
    except Error as e:
        print(f"Error checking duplicate by hash: {e}")
        return None
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def save_download_record(file_name, file_size, file_hash, file_path):
    """Save download record to the database."""
    connection = get_db_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        query = """
        INSERT INTO download_log (file_name, file_size, file_hash, download_timestamp, file_path)
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (file_name, file_size, file_hash, datetime.now(), file_path)
        cursor.execute(query, values)
        connection.commit()
        return True
    except Error as e:
        print(f"Error saving download record: {e}")
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def download_file(url, force_download=False):
    """Download file from URL with duplicate checking."""
    try:
        # Get file information
        file_name, file_size = get_file_info_from_url(url)
        if not file_name:
            return {'status': 'error', 'message': 'Unable to get file information from URL'}
        
        # Skip duplicate check if force download
        if not force_download:
            # Check for potential duplicates by size
            if file_size > 0:
                size_duplicates = check_duplicate_by_size(file_size)
                if size_duplicates:
                    # Download to temporary file to calculate hash
                    with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                        temp_path = temp_file.name
                        
                        response = requests.get(url, stream=True, timeout=60)
                        response.raise_for_status()
                        
                        for chunk in response.iter_content(chunk_size=8192):
                            temp_file.write(chunk)
                    
                    # Calculate hash
                    file_hash = get_file_hash(temp_path)
                    
                    # Check if hash already exists
                    hash_duplicate = check_duplicate_by_hash(file_hash)
                    if hash_duplicate:
                        # Clean up temporary file
                        os.unlink(temp_path)
                        return {
                            'status': 'duplicate',
                            'message': f'This file has already been downloaded on {hash_duplicate["download_timestamp"]}',
                            'existing_file': hash_duplicate['file_name']
                        }
                    
                    # No hash duplicate found, move temp file to final location
                    final_path = os.path.join(DOWNLOADS_DIR, file_name)
                    # Handle filename conflicts
                    counter = 1
                    while os.path.exists(final_path):
                        name, ext = os.path.splitext(file_name)
                        final_path = os.path.join(DOWNLOADS_DIR, f"{name}_{counter}{ext}")
                        counter += 1
                    
                    os.rename(temp_path, final_path)
                else:
                    # No size duplicates, download directly
                    final_path = os.path.join(DOWNLOADS_DIR, file_name)
                    # Handle filename conflicts
                    counter = 1
                    while os.path.exists(final_path):
                        name, ext = os.path.splitext(file_name)
                        final_path = os.path.join(DOWNLOADS_DIR, f"{name}_{counter}{ext}")
                        counter += 1
                    
                    response = requests.get(url, stream=True, timeout=60)
                    response.raise_for_status()
                    
                    with open(final_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    file_hash = get_file_hash(final_path)
            else:
                # File size is 0 or unknown, download directly
                final_path = os.path.join(DOWNLOADS_DIR, file_name)
                counter = 1
                while os.path.exists(final_path):
                    name, ext = os.path.splitext(file_name)
                    final_path = os.path.join(DOWNLOADS_DIR, f"{name}_{counter}{ext}")
                    counter += 1
                
                response = requests.get(url, stream=True, timeout=60)
                response.raise_for_status()
                
                with open(final_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_hash = get_file_hash(final_path)
                file_size = os.path.getsize(final_path)
        else:
            # Force download - skip all duplicate checks
            final_path = os.path.join(DOWNLOADS_DIR, file_name)
            counter = 1
            while os.path.exists(final_path):
                name, ext = os.path.splitext(file_name)
                final_path = os.path.join(DOWNLOADS_DIR, f"{name}_{counter}{ext}")
                counter += 1
            
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()
            
            with open(final_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            file_hash = get_file_hash(final_path)
            file_size = os.path.getsize(final_path)
        
        # Save download record
        if save_download_record(file_name, file_size, file_hash, final_path):
            return {
                'status': 'success',
                'message': f'File "{file_name}" downloaded successfully!',
                'file_path': final_path,
                'file_size': file_size
            }
        else:
            return {
                'status': 'error',
                'message': 'File downloaded but failed to save record to database'
            }
            
    except requests.RequestException as e:
        return {'status': 'error', 'message': f'Download failed: {str(e)}'}
    except Exception as e:
        return {'status': 'error', 'message': f'Unexpected error: {str(e)}'}

@app.route('/')
def index():
    """Render the main user interface."""
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    """Handle download request with duplicate checking."""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'status': 'error', 'message': 'Please provide a valid URL'})
        
        # Validate URL format
        try:
            result = urlparse(url)
            if not all([result.scheme, result.netloc]):
                return jsonify({'status': 'error', 'message': 'Invalid URL format'})
        except Exception:
            return jsonify({'status': 'error', 'message': 'Invalid URL format'})
        
        # Download the file
        result = download_file(url, force_download=False)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Server error: {str(e)}'})

@app.route('/force-download', methods=['POST'])
def force_download():
    """Handle forced download request (bypass duplicate checking)."""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'status': 'error', 'message': 'Please provide a valid URL'})
        
        # Validate URL format
        try:
            result = urlparse(url)
            if not all([result.scheme, result.netloc]):
                return jsonify({'status': 'error', 'message': 'Invalid URL format'})
        except Exception:
            return jsonify({'status': 'error', 'message': 'Invalid URL format'})
        
        # Download the file with force flag
        result = download_file(url, force_download=True)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Server error: {str(e)}'})

@app.route('/favicon.ico')
def favicon():
    """Handle favicon requests to prevent 404 errors."""
    return '', 204

@app.route('/download-history')
def download_history():
    """Get download history (optional feature)."""
    connection = get_db_connection()
    if not connection:
        return jsonify({'status': 'error', 'message': 'Database connection failed'})
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM download_log ORDER BY download_timestamp DESC LIMIT 50"
        cursor.execute(query)
        results = cursor.fetchall()
        
        # Convert datetime objects to strings for JSON serialization
        for result in results:
            result['download_timestamp'] = result['download_timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({'status': 'success', 'data': results})
    except Error as e:
        return jsonify({'status': 'error', 'message': f'Database error: {str(e)}'})
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == '__main__':
    # Test database connection on startup
    test_connection = get_db_connection()
    if test_connection:
        print("Database connection successful!")
        test_connection.close()
    else:
        print("Warning: Database connection failed. Please check your configuration.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)