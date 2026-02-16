from flask import Flask, request, jsonify, Response, stream_with_context
import requests
import os

app = Flask(__name__)

# --- 1. Home Page (যাতে Not Found না দেখায়) ---
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "Running",
        "message": "TikSave HD Downloader API is Live!",
        "usage_video": "/special?url=TIKTOK_LINK&format=mp4",
        "usage_audio": "/special?url=TIKTOK_LINK&format=mp3"
    })

# --- 2. Special Download Route ---
@app.route('/special', methods=['GET'])
def special_download():
    video_url = request.args.get('url')
    format_type = request.args.get('format', 'mp4') # mp4 or mp3

    if not video_url:
        return jsonify({"error": "URL missing"}), 400

    try:
        # TikWM API কল (HD Quality)
        api_url = "https://www.tikwm.com/api/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        }
        data = {"url": video_url, "hd": 1}

        # API রিকোয়েস্ট
        resp = requests.post(api_url, headers=headers, data=data)
        result = resp.json()

        if result.get("code") == 0:
            data = result.get("data", {})
            
            # লিঙ্ক সিলেকশন (Priority: HD > Normal > Watermark)
            target_url = data.get("hdplay") or data.get("play") or data.get("wmplay")
            audio_url = data.get("music")
            video_id = data.get("id", "video")

            # ফরম্যাট চেক
            final_dl_url = audio_url if format_type == 'mp3' else target_url

            if not final_dl_url:
                return jsonify({"error": "Link not found"}), 404

            # --- FORCE BROWSER DOWNLOAD ---
            # আমরা ফাইলটি সার্ভার হয়ে পাস করব যাতে ব্রাউজার ডাউনলোড করতে বাধ্য হয়
            
            req = requests.get(final_dl_url, stream=True)
            
            # ফাইলের নাম ঠিক করা
            ext = 'mp3' if format_type == 'mp3' else 'mp4'
            filename = f"TikSave_HD_{video_id}.{ext}"
            content_type = req.headers.get('content-type')

            return Response(
                stream_with_context(req.iter_content(chunk_size=4096)),
                headers={
                    'Content-Disposition': f'attachment; filename="{filename}"',
                    'Content-Type': content_type
                }
            )
        else:
            return jsonify({"error": "Video private or deleted"}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
