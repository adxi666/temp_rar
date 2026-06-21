#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import webbrowser
import threading
import time
import zipfile
import tarfile
import shutil
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify
from compress_tool import FileCompressor

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max

compressor = FileCompressor()
UPLOAD_FOLDER = Path(__file__).parent / 'uploads'
OUTPUT_FOLDER = Path(__file__).parent / 'outputs'

UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/settings')
def settings():
    return render_template('settings.html')


@app.route('/imagesrc.jpg')
def get_image():
    try:
        # 获取图片路径，兼容打包后的环境
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            # 打包后的环境 - PyInstaller 会将资源放在 _MEIPASS 目录
            base_path = Path(sys._MEIPASS)
            print(f'Frozen mode, using _MEIPASS: {base_path}')
        else:
            # 开发环境
            base_path = Path(__file__).parent
            print(f'Dev mode, using __file__ parent: {base_path}')
        
        image_path = base_path / 'imagesrc.jpg'
        
        # 调试信息 - 打印路径以便排查问题
        print(f'Looking for image at: {image_path}')
        print(f'Image exists: {image_path.exists()}')
        
        if not image_path.exists():
            # 如果找不到，尝试其他可能的路径
            alternative_path = Path(sys.executable).parent / 'imagesrc.jpg'
            print(f'Trying alternative path: {alternative_path}')
            if alternative_path.exists():
                image_path = alternative_path
        
        if image_path.exists():
            return send_file(image_path, mimetype='image/jpeg')
        else:
            print('Image not found!')
            return 'Image not found', 404
            
    except Exception as e:
        print(f'Error loading image: {e}')
        return f'Error: {e}', 500


@app.route('/Ryo/<path:filename>')
def get_cursor(filename):
    """提供Ryo文件夹中的光标文件"""
    try:
        # 获取文件路径，兼容打包后的环境
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            # 打包后的环境
            base_path = Path(sys._MEIPASS)
        else:
            # 开发环境
            base_path = Path(__file__).parent
        
        # 构建Ryo基础目录路径
        ryo_base_dir = base_path / 'Ryo'
        
        # 构造路径并解析为绝对路径
        cursor_path = (ryo_base_dir / filename).resolve()
        ryo_base_dir_resolved = ryo_base_dir.resolve()
        
        # 路径遍历安全检查：确保路径在Ryo目录内
        if not str(cursor_path).startswith(str(ryo_base_dir_resolved)):
            print(f'Path traversal attempt: {filename}')
            return 'Invalid path', 400
        
        if cursor_path.exists():
            return send_file(cursor_path)
        else:
            # 尝试备选文件夹
            alternative_ryo_dir = ryo_base_dir / '替换'
            alternative_path = (alternative_ryo_dir / filename).resolve()
            alternative_ryo_dir_resolved = alternative_ryo_dir.resolve()
            
            # 对备选路径也进行安全检查
            if not str(alternative_path).startswith(str(alternative_ryo_dir_resolved)):
                print(f'Path traversal attempt in alternative: {filename}')
                return 'Invalid path', 400
                
            if alternative_path.exists():
                return send_file(alternative_path)
            else:
                print(f'Cursor not found: {filename}')
                return 'Cursor not found', 404
    except Exception as e:
        print(f'Error loading cursor: {e}')
        return f'Error: {e}', 500


@app.route('/api/compress', methods=['POST'])
def compress():
    try:
        files = request.files.getlist('files')
        format_type = request.form.get('format', 'zip')
        output_name = request.form.get('output_name', 'compressed')
        
        if not files or len(files) == 0:
            return jsonify({'success': False, 'error': 'No files selected'}), 400
        
        # 保存上传的文件，保持文件夹结构
        temp_files = []
        for file in files:
            if file and file.filename:
                # 处理带文件夹路径的文件名
                file_rel_path = file.filename
                # 使用Path处理，确保跨平台兼容性
                temp_path = UPLOAD_FOLDER / file_rel_path
                temp_path.parent.mkdir(parents=True, exist_ok=True)
                file.save(temp_path)
                temp_files.append(str(temp_path))
        
        # 压缩文件，保持文件夹结构
        output_path = OUTPUT_FOLDER / f"{output_name}.{format_type}"
        
        # 改进的压缩逻辑，保持文件夹结构
        if format_type == 'zip':
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in temp_files:
                    path = Path(file_path)
                    # 计算相对路径，保持文件夹结构
                    arcname = path.relative_to(UPLOAD_FOLDER)
                    zipf.write(file_path, arcname)
        elif format_type == 'tar':
            with tarfile.open(output_path, 'w:gz') as tarf:
                for file_path in temp_files:
                    path = Path(file_path)
                    arcname = path.relative_to(UPLOAD_FOLDER)
                    tarf.add(file_path, arcname=arcname)
        else:
            raise ValueError(f"不支持的压缩格式: {format_type}")
        
        # 清理临时文件和文件夹
        for temp_file in temp_files:
            try:
                os.remove(temp_file)
            except:
                pass
        # 清理空的临时文件夹
        try:
            import shutil
            shutil.rmtree(UPLOAD_FOLDER)
            UPLOAD_FOLDER.mkdir(exist_ok=True)
        except:
            pass
        
        return jsonify({
            'success': True,
            'message': 'Compression complete!',
            'filename': Path(output_path).name
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/decompress', methods=['POST'])
def decompress():
    try:
        file = request.files.get('archive')
        if not file:
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # 保存上传的压缩包
        temp_path = UPLOAD_FOLDER / file.filename
        file.save(temp_path)
        
        # 解压
        output_dir = OUTPUT_FOLDER / 'extracted'
        result = compressor.decompress(str(temp_path), str(output_dir))
        
        # 清理临时文件
        try:
            os.remove(temp_path)
        except:
            pass
        
        return jsonify({
            'success': True,
            'message': 'Decompression complete!',
            'path': result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/download/<filename>')
def download(filename):
    try:
        # 构造路径并解析为绝对路径
        file_path = (OUTPUT_FOLDER / filename).resolve()
        output_folder_resolved = OUTPUT_FOLDER.resolve()
        
        # 路径遍历安全检查：确保路径在输出文件夹内
        if not str(file_path).startswith(str(output_folder_resolved)):
            print(f'Path traversal attempt in download: {filename}')
            return 'Invalid path', 400
        
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404


def open_browser():
    """在启动后自动打开浏览器"""
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')


def main():
    print("=" * 50)
    print("[*] FileCompressTool - Web Edition")
    print("=" * 50)
    print("\nStarting server...")
    print("Open your browser at: http://127.0.0.1:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    # 在新线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        app.run(host='127.0.0.1', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
        sys.exit(0)


if __name__ == '__main__':
    main()
