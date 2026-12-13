#!/usr/bin/env python3
import os
import sys
from pathlib import Path

# 检查依赖
try:
    import flask
except ImportError:
    print("正在安装依赖...")
    os.system(f"{sys.executable} -m pip install flask -q")

from flask import Flask, request, jsonify, send_file
import subprocess
import threading
import webbrowser
import time

app = Flask(__name__, static_folder='.', static_url_path='')

UPLOAD_FOLDER = Path(__file__).parent / 'uploads'
UPLOAD_FOLDER.mkdir(exist_ok=True)

@app.route('/')
def index():
    return send_file('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    try:
        # 获取上传的文件
        if 'file' not in request.files:
            return jsonify({'error': '没有文件'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400

        format_type = request.form.get('format', 'mp3')

        # 保存上传的文件
        input_path = UPLOAD_FOLDER / file.filename
        file.save(str(input_path))

        # 生成输出文件名
        output_name = input_path.stem + '.' + format_type
        output_path = UPLOAD_FOLDER / output_name

        # 构建 ffmpeg 命令
        if format_type == 'mp3':
            cmd = [
                'ffmpeg',
                '-i', str(input_path),
                '-vn',
                '-acodec', 'libmp3lame',
                '-q:a', '2',
                '-y',
                str(output_path)
            ]
        elif format_type == 'wav':
            cmd = [
                'ffmpeg',
                '-i', str(input_path),
                '-vn',
                '-acodec', 'pcm_s16le',
                '-y',
                str(output_path)
            ]
        elif format_type in ('aac', 'm4a'):
            cmd = [
                'ffmpeg',
                '-i', str(input_path),
                '-vn',
                '-acodec', 'aac',
                '-b:a', '192k',
                '-y',
                str(output_path)
            ]
        else:
            return jsonify({'error': '不支持的格式'}), 400

        # 运行 ffmpeg
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode != 0:
            return jsonify({'error': f'转换失败: {result.stderr}'}), 500

        # 清理输入文件
        input_path.unlink()

        return jsonify({
            'success': True,
            'filename': output_name,
            'size': output_path.stat().st_size
        })

    except subprocess.TimeoutExpired:
        return jsonify({'error': '转换超时'}), 500
    except FileNotFoundError:
        return jsonify({'error': '未找到 ffmpeg，请先安装 FFmpeg'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download(filename):
    try:
        file_path = UPLOAD_FOLDER / filename
        if not file_path.exists():
            return jsonify({'error': '文件不存在'}), 404

        response = send_file(str(file_path), as_attachment=True)

        # 下载后删除文件
        def cleanup():
            time.sleep(1)
            if file_path.exists():
                file_path.unlink()

        threading.Thread(target=cleanup, daemon=True).start()
        return response
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # 自动打开浏览器
    threading.Timer(1, lambda: webbrowser.open('http://localhost:5000')).start()

    print("启动服务器...")
    print("请在浏览器中打开: http://localhost:5000")
    print("按 Ctrl+C 停止服务器")

    app.run(debug=False, port=5000, use_reloader=False)
