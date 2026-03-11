import subprocess
import sys
import time
import socket
import threading
import os

def check_port(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        return s.connect_ex((host, port)) == 0

def stream_output(process, log_file):
    for line in iter(process.stdout.readline, ''):
        print(line, end='')
        log_file.write(line)
        log_file.flush()

def main():
    print("=== DEBUG RUNNER STARTED ===")
    print("Python executable:", sys.executable)
    print("CWD:", os.getcwd())
    
    # Put flags BEFORE app.py to ensure Streamlit parses them as config, not script args
    cmd = [
        sys.executable, "-m", "streamlit", "run",
        "--browser.gatherUsageStats", "false",
        "--server.port", "8501",
        "--server.address", "127.0.0.1",
        "--server.headless", "false",
        "app.py" 
    ]
    
    print(f"Running command: {' '.join(cmd)}")
    
    with open("debug_startup.log", "w", encoding="utf-8") as f:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE, # Enable input
            text=True,
            bufsize=1,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )
        
        # Immediately send a newline to bypass email prompt if it appears
        try:
            print("Sending newline to bypass email prompt...")
            process.stdin.write("\n")
            process.stdin.flush()
        except Exception as e:
            print(f"Could not send input: {e}")

        # We need to read stdout in a thread to not block
        t = threading.Thread(target=stream_output, args=(process, f))
        t.start()
        
        print("Waiting 5 seconds for server startup...")
        time.sleep(5)
        
        if check_port("127.0.0.1", 8501):
            print("\n[SUCCESS] Port 8501 is OPEN! Server is running.")
            print("Trying to open browser now...")
            import webbrowser
            webbrowser.open("http://127.0.0.1:8501")
        else:
            print("\n[WARNING] Port 8501 seems CLOSED after 5 seconds.")
            print("Checking process status...")
            if process.poll() is not None:
                print(f"Process exited with code {process.returncode}")
            else:
                print("Process is still running but port is not reachable yet.")
        
        try:
            process.wait()
        except KeyboardInterrupt:
            print("Stopping server...")
            process.terminate()

if __name__ == "__main__":
    main()
