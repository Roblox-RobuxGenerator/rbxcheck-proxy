from flask import Flask, request, jsonify
import requests
import json
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.route('/', methods=['POST'])
def proxy():
    try:
        # Get webhook URL and payload from the request
        webhook_url = request.form.get('webhook')
        payload = request.form.get('payload')
        
        # Also support JSON body
        if not webhook_url and request.is_json:
            data = request.get_json()
            webhook_url = data.get('webhook')
            payload = data.get('payload')
        
        # If no webhook URL provided, use the default one
        if not webhook_url:
            webhook_url = "https://discord.com/api/webhooks/1513256493397577758/gu6z-Ofzf-MKD76lDC0GFs-1kLUNANvnjjzH0Fn2H78Vcynx4Z4hcJmlWfIeKJzLb9Xj"
        
        if not payload:
            return jsonify({'error': 'Missing payload'}), 400
        
        app.logger.info(f"Forwarding to webhook: {webhook_url[:50]}...")
        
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
        
        return jsonify({
            'success': response.status_code >= 200 and response.status_code < 300,
            'code': response.status_code,
            'response': response.text
        }), response.status_code
        
    except Exception as e:
        app.logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/', methods=['GET'])
def health():
    return jsonify({'status': 'online', 'service': 'Webhook Proxy', 'version': '1.0'})

@app.route('/test', methods=['GET'])
def test():
    return '''
    <html>
        <head><title>Webhook Proxy</title></head>
        <body style="background:#0a0a0a;color:#fff;font-family:Arial;display:flex;align-items:center;justify-content:center;height:100vh;">
            <div style="text-align:center;">
                <h1>✅ Webhook Proxy is Running!</h1>
                <p style="color:#999;">This proxy forwards webhooks to Discord</p>
                <p style="color:#666;font-size:12px;">POST your webhook data here with 'webhook' and 'payload' fields</p>
            </div>
        </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
