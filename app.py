from flask import Flask, request, jsonify
import requests
import os
import logging

app = Flask(__name__)

# 从环境变量获取敏感信息（安全最佳实践）
BOT_TOKEN = os.environ.get('BOT_TOKEN')  # 在 Render 中设置
CHAT_ID = os.environ.get('CHAT_ID')      # 在 Render 中设置

# 设置日志
logging.basicConfig(level=logging.INFO)

@app.route('/webhook', methods=['POST'])
def webhook():
    if not BOT_TOKEN or not CHAT_ID:
        logging.error("Missing BOT_TOKEN or CHAT_ID")
        return jsonify({"error": "Configuration missing"}), 500

    try:
        data = request.get_json(force=True)  # TradingView 发送的 JSON 数据
        # 提取警报消息，支持 TradingView 占位符如 {{ticker}}, {{close}}
        message = data.get('message') or data.get('alert_message') or str(data)
        
        # 自定义格式化（可选）：添加时间戳或 emoji
        formatted_message = f"🚨 TradingView 警报：\n{message}\n时间：{data.get('time', '未知')}"

        # 调用 Telegram API 发送消息
        telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            'chat_id': CHAT_ID,
            'text': formatted_message,
            'parse_mode': 'Markdown'  # 支持粗体、链接等
        }
        response = requests.post(telegram_url, json=payload)
        
        if response.status_code != 200:
            logging.error(f"Telegram API error: {response.text}")
            return jsonify({"error": "Failed to send to Telegram"}), 500
        
        logging.info("Alert forwarded successfully")
        return 'OK', 200
    
    except Exception as e:
        logging.error(f"Webhook error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/', methods=['GET'])
def health_check():
    return "Server is running", 200  # 用于测试服务器是否在线

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))  # Render 使用 PORT 环境变量
    app.run(host='0.0.0.0', port=port)