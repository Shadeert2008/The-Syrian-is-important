import os
import base64
import json
import requests
from flask import Flask, request, jsonify
from supabase import create_client, Client

app = Flask(__name__)

SUPABASE_URL = "https://djkfjpxfmxmckaxwmfra.supabase.co"
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "sb_publishable_qtqXmNDwUJHQA20kI1fmng_GVGpdCXY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def get_user_id_from_jwt(auth_header):
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ")[1]
    try:
        payload = token.split('.')[1]
        payload += '=' * (-len(payload) % 4)
        decoded = json.loads(base64.urlsafe_b64decode(payload))
        return decoded.get('sub')
    except:
        return None

def add_balance(user_id, amount):
    try:
        response = supabase.table('users').select('balance').eq('id', user_id).execute()
        if not response.data:
            return {"success": False, "error": "User not found"}, 404
        current = response.data[0]['balance']
        new_balance = current + amount
        update = supabase.table('users').update({'balance': new_balance}).eq('id', user_id).execute()
        if update.data:
            return {"success": True, "credited_usd": amount, "new_balance": new_balance}, 200
        return {"success": False, "error": "Update failed"}, 500
    except Exception as e:
        return {"success": False, "error": str(e)}, 500

@app.route('/submitTopUpRequest', methods=['POST'])
def submit_top_up():
    auth = request.headers.get('Authorization')
    user_id = get_user_id_from_jwt(auth)
    if not user_id:
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    amount = float(data.get('amount', 0))
    if amount <= 0:
        return jsonify({"success": False, "error": "Invalid amount"}), 400
    return jsonify(add_balance(user_id, amount)[0]), 200

@app.route('/createTopUpInvoice', methods=['POST'])
def create_invoice():
    auth = request.headers.get('Authorization')
    user_id = get_user_id_from_jwt(auth)
    if not user_id:
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    amount = float(data.get('amount', 0))
    currency = data.get('currency', 'USD')
    method = data.get('method', '')
    invoice = {
        "invoice_number": f"INV-{user_id[:8]}-{int(amount)}",
        "currency": currency,
        "expires_at": "2026-12-31T23:59:59Z",
        "wallet_address": "0xYourWalletAddress",
        "syriatel_address": "0912345678",
        "amount": amount,
        "usdt_amount": amount if currency == 'USDT' else amount / 1000
    }
    return jsonify({"success": True, "data": invoice}), 200

@app.route('/verifyTopUpInvoice', methods=['POST'])
def verify_invoice():
    auth = request.headers.get('Authorization')
    user_id = get_user_id_from_jwt(auth)
    if not user_id:
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    amount = float(data.get('amount', 0))
    return jsonify(add_balance(user_id, amount)[0]), 200

@app.route('/verifyShamCashTopUp', methods=['POST'])
def verify_shamcash():
    auth = request.headers.get('Authorization')
    user_id = get_user_id_from_jwt(auth)
    if not user_id:
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    amount = float(data.get('claimedAmount', 0))
    return jsonify(add_balance(user_id, amount)[0]), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))