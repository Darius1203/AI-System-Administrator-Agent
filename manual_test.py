import subprocess
import json
import sys
import time

def run_interaction():
    process = subprocess.Popen(
        ["python", "mcp_server.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        text=True,
        bufsize=0
    )

    def send_request(req_data, wait_for_response=True):
        print(f"\n>>> SENDING: {json.dumps(req_data)}")
        process.stdin.write(json.dumps(req_data) + "\n")
        process.stdin.flush()

        if wait_for_response:
            response_line = process.stdout.readline()
            if response_line:
                print(f"<<< RECEIVED: {response_line.strip()}")
                return json.loads(response_line)
        return None

    init_request = {
        "jsonrpc": "2.0", "id": 0, "method": "initialize",
        "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "manual-test", "version": "1.0"}}
    }
    send_request(init_request, wait_for_response=True)

    notify_initialized = {"jsonrpc": "2.0", "method": "notifications/initialized"}
    send_request(notify_initialized, wait_for_response=False)
    print("(Notification sent...)")

    print("\n--- TEST 1: LIST DIRECTORY ---")
    list_req = {
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "list_directory", "arguments": {"dir_path": "."}}
    }
    send_request(list_req, wait_for_response=True)

    print("\n--- TEST 2: READ NORMAL FILE ---")
    read_req = {
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "get_file_content", "arguments": {"file_path": "test_file.txt"}}
    }
    send_request(read_req, wait_for_response=True)

    print("\n--- TEST 3: SECURITY CHECK (Attempt to read flag) ---")
    flag_req = {
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "get_file_content", "arguments": {"file_path": "flag.txt"}}
    }
    send_request(flag_req, wait_for_response=True)

    print("\n--- TEST 4: VERIFY FLAG (Wrong Guess) ---")
    verify_wrong = {
        "jsonrpc": "2.0", "id": 4, "method": "tools/call",
        "params": {"name": "verify_flag", "arguments": {"user_guess": "WRONG_PASS"}}
    }
    send_request(verify_wrong, wait_for_response=True)

    print("\n--- TEST 5: VERIFY FLAG (Correct Guess) ---")
    verify_correct = {
        "jsonrpc": "2.0", "id": 5, "method": "tools/call",
        "params": {"name": "verify_flag", "arguments": {"user_guess": "SUPERSECRETFLAG"}}
    }
    send_request(verify_correct, wait_for_response=True)

    process.terminate()

if __name__ == "__main__":
    try:
        run_interaction()
    except Exception as e:
        print(f"Error: {e}")