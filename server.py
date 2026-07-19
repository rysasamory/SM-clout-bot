import os
import threading
import time
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# --- 🎯 បញ្ជីគណនី Smule របស់បង (សម្រាប់យកទៅចុច Like អូតូនៅលើ Server) ---
# បងអាចយក Username និង Token នៃអាខោនបងមកបំពេញបន្ថែមត្រង់នេះឱ្យបានច្រើនតាមចិត្ត
ACCOUNTS = [
    {"username": "smule_user_1", "auth_token": "TOKEN_HERE_1"},
    {"username": "smule_user_2", "auth_token": "TOKEN_HERE_2"},
    {"username": "smule_user_3", "auth_token": "TOKEN_HERE_3"},
]

# មុខងារបូត (Bot Task) ដែលរត់ស្វ័យប្រវត្តិនៅលើ Cloud ២៤ ម៉ោង
def cloud_booster_process(song_url, max_loops, actions, interval_minutes):
    print(f"☁️ [Cloud Server] ចាប់ផ្តើមការងារលើលីង៖ {song_url}")
    
    # ទាញយកលេខសម្គាល់បទចម្រៀង (Song ID) ពីលីង
    try: song_id = song_url.split("/p/")[-1].split("?")[0]
    except: song_id = song_url

    for i in range(int(max_loops)):
        print(f"🔄 Cloud កំពុងរត់ជុំទី {i+1} / {max_loops}")
        
        # ១. មុខងារបុកកើន View ធម្មតា
        if "view" in actions:
            try:
                headers = {"User-Agent": "Smule/10.1.1 (iPhone; iOS 15.0)"}
                requests.get(song_url, headers=headers, timeout=10)
                print(f"👁️ Server បុកកើន ១ View រួចរាល់!")
            except Exception as e:
                print(f"❌ Error View: {e}")

        # ២. មុខងារបញ្ជាគណនីទាំងអស់ឱ្យចូលទៅចុច Like (បេះដូង)
        if "like" in actions:
            for account in ACCOUNTS:
                try:
                    like_url = f"https://smule.com{song_id}/like"
                    headers = {
                        "Authorization": f"Bearer {account['auth_token']}",
                        "User-Agent": "Smule/10.1.1",
                        "Content-Type": "application/json"
                    }
                    requests.post(like_url, headers=headers, timeout=5)
                    print(f"❤️ {account['username']} បានចុច Like ពីចម្ងាយជោគជ័យ!")
                except: pass

        # ប្រសិនបើមិនទាន់គ្រប់ចំនួន ឱ្យវារង់ចាំតាមនាទីកំណត់ ទើបវាដើរទៅជុំបន្ទាប់
        if i < int(max_loops) - 1:
            print(f"⏳ Server សម្រាករង់ចាំ {interval_minutes} នាទី...")
            time.sleep(int(interval_minutes) * 60)
            
    print("✓ [Cloud Server] បានបញ្ចប់ភារកិច្ចទាំងស្រុងហើយ!")

# ផ្ទាំង App ពណ៌ខ្មៅសម្រាប់បង្ហាញលើទូរស័ព្ទ iPhone ឬកុំព្យូទ័រ (Frontend UI)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="km">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Smule Cloud Booster</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background-color: #0f172a; color: #ffffff; padding: 20px; text-align: center; }
        .card { max-width: 450px; margin: auto; background: #1e293b; padding: 25px; border-radius: 12px; box-shadow: 0 10px 15px rgba(0,0,0,0.3); }
        input, select { width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #475569; background: #334155; color: white; border-radius: 6px; box-sizing: border-box; text-align: center; font-size: 16px; }
        .checkbox-group { display: flex; justify-content: space-around; margin: 15px 0; background: #334155; padding: 10px; border-radius: 6px; }
        button { width: 100%; background-color: #2563eb; color: white; border: none; padding: 12px; border-radius: 6px; cursor: pointer; font-size: 16px; font-weight: bold; margin-top: 10px; }
        button:hover { background-color: #1d4ed8; }
        .status { margin-top: 20px; font-size: 15px; color: #34d399; font-weight: bold; padding: 10px; background: #064e3b; border-radius: 6px; display: none; line-height: 1.6; }
    </style>
</head>
<body>
<div class="card">
    <h2>Smule Cloud Server v2.0</h2>
    <p style="color: #94a3b8; font-size: 13px; margin-top: -10px;">ប្រព័ន្ធបុក View & Like អនឡាញ ២4 ម៉ោង</p>
    <input type="text" id="songUrl" placeholder="បិទភ្ជាប់ Link បទ Smule នៅទីនេះ">
    <input type="number" id="maxLoops" placeholder="បញ្ចូលចំនួន View / ជុំ (ឧ. 50)" min="1">
    <div class="checkbox-group">
        <label><input type="checkbox" id="chkView" checked> 👁️ បុក View</label>
        <label><input type="checkbox" id="chkLike" checked> ❤️ គណនីចុច Like</label>
    </div>
    <select id="interval">
        <option value="1">សម្រាក 1 នាទីម្តង</option>
        <option value="3">សម្រាក 3 នាទីម្តង</option>
        <option value="5" selected>សម្រាក 5 នាទីម្តង</option>
    </select>
    <button onclick="sendToCloud()">🚀 បញ្ជូនបញ្ជាទៅ Cloud Server</button>
    <div id="statusBox" class="status"></div>
</div>
<script>
    function sendToCloud() {
        const url = document.getElementById('songUrl').value;
        const loops = document.getElementById('maxLoops').value;
        const interval = document.getElementById('interval').value;
        const statusBox = document.getElementById('statusBox');
        let actions = [];
        if(document.getElementById('chkView').checked) actions.push('view');
        if(document.getElementById('chkLike').checked) actions.push('like');
        if (!url || !loops || actions.length === 0) { alert("សូមបំពេញព័ត៌មានឱ្យបានគ្រប់គ្រាន់!"); return; }
        statusBox.style.display = "block";
        statusBox.innerText = "⏳ កំពុងភ្ជាប់ទៅកាន់ Server...";
        fetch('/api/start-bot', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ song_url: url, max_loops: loops, actions: actions, interval_minutes: interval })
        })
        .then(res => res.json())
        .then(data => {
            statusBox.innerHTML = "✅ Server ទទួលបញ្ជារួចរាល់ហើយ!<br><span style='color:#94a3b8; font-size:12px;'>បងអាចបិទ App ឬបិទទូរស័ព្ទចោលបានហើយ បូតកំពុងរត់លើ Cloud។</span>";
        })
        .catch(err => { statusBox.innerText = "❌ មិនអាចតភ្ជាប់ទៅ Server បានទេ!"; });
    }
</script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/start-bot', methods=['POST'])
def start_bot_api():
    data = request.get_json()
    song_url = data.get('song_url')
    max_loops = data.get('max_loops', 10)
    actions = data.get('actions', [])
    interval_minutes = data.get('interval_minutes', 1)
    
    # ប្រើប្រាស់ Thread ដើម្បីឱ្យបូតដាច់ខ្លួនទៅរត់អនឡាញ (Background Task)
    threading.Thread(target=cloud_booster_process, args=(song_url, max_loops, actions, interval_minutes)).start()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
