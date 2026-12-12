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
    "cookie": "worm_session=cca0cc8e809101925a3753689a24daf2", # تأكد من تحديث هذا الكوكيز
    "referer": "https://worm-gpt.cc.cd/index.php",
    "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36",
}

# هذا المسار هو ما يتوقعه تطبيقك (OpenAI format)
@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    data = request.json
    
    if not data or 'messages' not in data:
        return jsonify({"error": "Invalid request"}), 400
    
    # التطبيق يرسل الرسائل في مصفوفة، نأخذ آخر رسالة من المستخدم
    messages = data['messages']
    user_message = messages[-1]['content'] if messages else ""
    
    # إرسال الطلب إلى الهدف الحقيقي
    params = {"prompt": user_message}
    
    try:
        response = requests.get(TARGET_URL, params=params, headers=HEADERS, timeout=30)
        
        try:
            reply_text = response.json().get('reply', 'No reply')
        except ValueError:
            reply_text = response.text

        # إعادة الرد بصيغة OpenAI التي يفهمها تطبيقك
        openai_response = {
            "id": "chatcmpl-wormgpt",
            "object": "chat.completion",
            "created": 1700000000,
            "model": "worm-gpt",
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": reply_text
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            }
        }
        return jsonify(openai_response), 200

    except Exception as e:
        return jsonify({"error": {"message": str(e)}}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)