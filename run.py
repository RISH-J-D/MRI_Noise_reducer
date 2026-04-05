import subprocess
import os
import sys
import time
import signal

def run_app():
    # Paths
    root_dir = os.path.abspath(os.path.dirname(__file__))
    backend_dir = os.path.join(root_dir, "backend")
    frontend_dir = os.path.join(root_dir, "frontend")
    
    # Virtualenv path
    venv_python = os.path.join(backend_dir, "venv", "bin", "python")
    if not os.path.exists(venv_python):
        # Fallback to system python if venv not found (though it should be there)
        venv_python = sys.executable

    print("\033[94m[NeuroClean]\033[0m Starting Backend...")
    backend_process = subprocess.Popen(
        [venv_python, "main.py"],
        cwd=backend_dir,
        # stdout=subprocess.PIPE,
        # stderr=subprocess.PIPE,
        # text=True
    )

    print("\033[94m[NeuroClean]\033[0m Starting Frontend...")
    frontend_process = subprocess.Popen(
        ["npm", "run", "dev", "--", "--host", "0.0.0.0"],
        cwd=frontend_dir,
        # stdout=subprocess.PIPE,
        # stderr=subprocess.PIPE,
        # text=True
    )

    def signal_handler(sig, frame):
        print("\n\033[91m[NeuroClean]\033[0m Stopping application...")
        frontend_process.terminate()
        backend_process.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    print("\033[92m[NeuroClean]\033[0m Both servers are running.")
    print(" - Backend: http://localhost:8000")
    print(" - Frontend: http://localhost:5173 or 5174")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
            # Check if processes are still running
            if backend_process.poll() is not None:
                print("\033[91m[Error]\033[0m Backend crashed.")
                frontend_process.terminate()
                break
            if frontend_process.poll() is not None:
                print("\033[91m[Error]\033[0m Frontend crashed.")
                backend_process.terminate()
                break
    except KeyboardInterrupt:
        signal_handler(None, None)

if __name__ == "__main__":
    run_app()
