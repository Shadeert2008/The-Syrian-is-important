from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

TARGET_URL = "https://worm-gpt.cc.cd/worm.php"

HEADERS = {
    "authority": "worm-gpt.cc.cd",
    "accept": "application/json, text/plain, */*",
    "accept-language": "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
    "cookie": "worm_session=cca0cc8e809101925a3753689a24daf2", # تأكد من تحديث الكوكيز إذا توقف
    "referer": "https://worm-gpt.cc.cd/index.php",
    "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36",
}

@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    data = request.json
    if not data or 'messages' not in data:
        return jsonify({"error": "Invalid request"}), 400
    
    messages = data['messages']
    
    # دمج رسائل النظام (System Prompts) مع رسالة المستخدم
    system_prompt = ""
    user_message = ""
    
    for msg in messages:
        if msg['role'] == 'system':
            system_prompt += msg['content'] + "\n"
        elif msg['role'] == 'user':
            user_message = msg['content'] # نأخذ آخر رسالة للمستخدم
    
    # دمج النص ليعطي الذكاء الاصطناعي سياقاً
    final_prompt = f"{system_prompt}\nUser: {user_message}"
    
    # التحقق من طول النص وتقليصه لتجنب خطأ (414 URI Too Long)
    # الحد الأقصى الآمن للرابط هو حوالي 2000 حرف
    if len(final_prompt) > 2000:
        final_prompt = final_prompt[:1900] + "\n...[تم قطع النص لأنه طويل جداً]"
    
    params = {"prompt": final_prompt}
    
    try:
        response = requests.get(TARGET_URL, params=params, headers=HEADERS, timeout=45)
        
        try:
            reply_text = response.json().get('reply', 'No reply')
        except ValueError:
            reply_text = response.text

        openai_response = {
            "id": "chatcmpl-wormgpt",
            "object": "chat.completion",
            "created": 1700000000,
            "model": "worm-gpt",
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": reply_text},
                "finish_reason": "stop"
            }]
        }
        return jsonify(openai_response), 200

    except Exception as e:
        return jsonify({"error": {"message": str(e)}}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
