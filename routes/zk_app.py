from flask import Blueprint, request, jsonify
import requests
import hashlib
import re

# 确认 Blueprint 配置
zk_app_bp = Blueprint('zk_app', __name__, url_prefix='/zk_app')

@zk_app_bp.route('/zk_index', methods=['POST'])
def zk_index():
    result = None
    error = None
    # 获取用户输入的 URL 和 MD5 相关输入
    url = request.form.get('url')
    user_input = request.form.get('md5_input')

    # 后端非空校验
    if not url or not user_input:
        error = '请求 URL 和输入内容都不能为空'
    else:
        # 后端 URL 格式校验
        url_pattern = re.compile(r'^(https?|ftp):\/\/[^\s/$.?#].[^\s]*$')
        if not url_pattern.match(url):
            error = '请输入有效的 URL'
        else:
            # 计算 MD5 值
            md5_hash = hashlib.md5(user_input.encode()).hexdigest()
            # 构造接口参数
            params = {
                "mode": "I_M",
                "channelCode": "TYH_HSR",
                "md5": md5_hash
            }
            try:
                # 发送 POST 请求
                response = requests.post(url, json=params)
                if response.status_code == 200:
                    try:
                        result = response.json()
                    except ValueError:
                        result = "响应内容不是合法的 JSON 格式"
                else:
                    result = f"请求失败，状态码: {response.status_code}"
            except requests.RequestException as e:
                result = f"请求发生错误: {e}"

    if error:
        return jsonify({"error": error})
    return jsonify({"result": result})