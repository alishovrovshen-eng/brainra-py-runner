from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import tempfile
import os

app = Flask(__name__)
CORS(app)  # Bütün domenlərdən qoşulmaya icazə

@app.route('/')
def home():
    return jsonify({'status': 'ok', 'message': 'BrainRA Python Runner'})

@app.route('/run', methods=['POST'])
def run_code():
    try:
        data = request.get_json()
        code = data.get('code', '')
        stdin = data.get('stdin', '')
        
        if not code.strip():
            return jsonify({'error': 'Kod boşdur'}), 400
        
        # Kodu müvəqqəti faylda saxla
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name
        
        try:
            # Kodu icra et (15 saniyə limit)
            result = subprocess.run(
                ['python3', filepath],
                input=stdin,
                capture_output=True,
                text=True,
                timeout=15
            )
            
            output = result.stdout
            if result.stderr:
                output += '\n' + result.stderr if output else result.stderr
            
            return jsonify({
                'output': output,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            })
        except subprocess.TimeoutExpired:
            return jsonify({'output': 'Vaxt limiti keçdi (15 saniyə)', 'error': 'timeout'}), 200
        finally:
            try:
                os.unlink(filepath)
            except:
                pass
    
    except Exception as e:
        return jsonify({'output': f'Server xətası: {str(e)}', 'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
