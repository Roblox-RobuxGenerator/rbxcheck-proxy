# app.py - Webhook Proxy for Render.com
from flask import Flask, request, jsonify
import requests
import json
import logging

app = Flask(__name__)

# Enable logging
logging.basicConfig(level=logging.INFO)

@app.route('/', methods=['POST'])
def proxy():
    try:
        # Get webhook URL and payload
        webhook_url = request.form.get('webhook')
        payload = request.form.get('payload')
        
        # Also support JSON body
        if not webhook_url and request.is_json:
            data = request.get_json()
            webhook_url = data.get('webhook')
            payload = data.get('payload')
        
        if not webhook_url or not payload:
            return jsonify({
                'success': False,
                'error': 'Missing webhook URL or payload'
            }), 400
        
        # Log the request
        app.logger.info(f"Sending webhook to: {webhook_url[:50]}...")
        app.logger.info(f"Payload size: {len(payload)} bytes")
        
        # Forward to Discord
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'RenderProxy/1.0'
        }
        
        response = requests.post(
            webhook_url,
            data=payload,
            headers=headers,
            timeout=30
        )
        
        app.logger.info(f"Discord response: {response.status_code}")
        
        # Return result
        return jsonify({
            'success': response.status_code >= 200 and response.status_code < 300,
            'code': response.status_code,
            'response': response.text
        }), response.status_code
        
    except Exception as e:
        app.logger.error(f"Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'online',
        'service': 'Webhook Proxy',
        'version': '1.0'
    })

@app.route('/test', methods=['GET'])
def test():
    return '''
    <html>
        <head><title>Webhook Proxy</title></head>
        <body style="background:#0a0a0a;color:#fff;font-family:Arial;display:flex;align-items:center;justify-content:center;height:100vh;">
            <div style="text-align:center;">
                <h1>✅ Webhook Proxy is Running!</h1>
                <p style="color:#999;">POST webhook data to this endpoint to forward to Discord</p>
                <p style="color:#666;font-size:12px;">Method: POST | Content-Type: application/json</p>
            </div>
        </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)