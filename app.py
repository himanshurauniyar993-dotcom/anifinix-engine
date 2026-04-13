import os
import time
import subprocess
import threading
from supabase import create_client
from http.server import HTTPServer, SimpleHTTPRequestHandler

# --- SUPABASE SETTINGS ---
# Render ke 'Environment Variables' mein ye dono dhyan se dalo
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")
supabase = create_client(url, key)

# --- STREAMING ENGINE ---
def start_broadcast():
    print("--- ANIFINIX 24/7 ENGINE STARTED ---")
    while True:
        try:
            # Table ka naam wahi rakho jo Supabase mein hai (e.g., 'stream_config')
            res = supabase.table("stream_config").select("*").ilike("status", "playing").limit(1).execute()
            
            if res.data:
                video = res.data[0]
                video_url = video['video_url_part1']
                title = video.get('episode_title', 'Anime Episode')
                
                print(f"Streaming Now: {title}")

                # FFmpeg Command for Render
                # Ye command 'stream.m3u8' file banayegi
                cmd = [
                    'ffmpeg', '-re', '-i', video_url,
                    '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '1000k',
                    '-c:a', 'aac', '-b:a', '128k',
                    '-f', 'hls', '-hls_time', '6', '-hls_list_size', '10',
                    '-hls_flags', 'delete_segments', 'stream.m3u8'
                ]
                
                process = subprocess.Popen(cmd)
                process.wait() # Jab tak video khatam na ho ruko
            else:
                print("No video found in Supabase. Checking again in 20s...")
                time.sleep(20)
                
        except Exception as e:
            print(f"Error occurred: {e}")
            time.sleep(10)

# --- WEB SERVER (For Render Health Check) ---
def run_health_server():
    # Render default port 10000 use karta hai ya 8080
    port = int(os.environ.get("PORT", 8080))
    server_address = ('', port)
    httpd = HTTPServer(server_address, SimpleHTTPRequestHandler)
    print(f"Health check server running on port {port}...")
    httpd.serve_forever()

if __name__ == "__main__":
    # 1. Background mein engine chalao
    threading.Thread(target=start_broadcast, daemon=True).start()
    
    # 2. Main thread mein server chalao taaki Render ise 'Active' maane
    run_health_server()
