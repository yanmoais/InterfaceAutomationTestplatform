from flask import Blueprint, request, jsonify
import subprocess
import threading

locust_bp = Blueprint('locust', __name__, url_prefix='/locust')

# 存储Locust进程的全局变量
locust_process = None

@locust_bp.route('/start', methods=['POST'])
def start_locust():
    global locust_process
    try:
        data = request.json
        api_url = data.get('apiUrl')
        duration = data.get('duration')
        request_count = data.get('requestCount')
        test_params = data.get('testParams')

        if not api_url or not duration or not request_count:
            return jsonify({"status": "error", "message": "请填写所有必填项"}), 400

        # 构建Locust命令
        locust_command = [
            'locust',
            '-f', 'locustfile.py',
            '--host', api_url,
            '--users', str(request_count),
            '--spawn-rate', str(int(request_count) / int(duration)),
            '--run-time', f'{duration}s',
            '--headless'
        ]

        # 启动Locust进程
        locust_process = subprocess.Popen(locust_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        return jsonify({"status": "success", "message": "Locust压测已启动"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@locust_bp.route('/stop', methods=['POST'])
def stop_locust():
    global locust_process
    try:
        if locust_process:
            locust_process.terminate()
            locust_process = None
            return jsonify({"status": "success", "message": "Locust压测已停止"})
        else:
            return jsonify({"status": "error", "message": "没有正在运行的Locust进程"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500