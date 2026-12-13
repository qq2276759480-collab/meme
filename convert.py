#!/usr/bin/env python3
import subprocess
import sys
import os
from pathlib import Path

def convert_video_to_audio(video_path, output_format='mp3'):
    """
    将视频转换为音频
    """
    video_path = Path(video_path)

    if not video_path.exists():
        print(f"错误: 视频文件不存在 - {video_path}")
        return False

    # 生成输出文件名
    output_path = video_path.with_suffix(f'.{output_format}')

    # 构建 ffmpeg 命令
    if output_format == 'mp3':
        cmd = [
            'ffmpeg',
            '-i', str(video_path),
            '-vn',
            '-acodec', 'libmp3lame',
            '-q:a', '2',
            '-y',
            str(output_path)
        ]
    elif output_format == 'wav':
        cmd = [
            'ffmpeg',
            '-i', str(video_path),
            '-vn',
            '-acodec', 'pcm_s16le',
            '-y',
            str(output_path)
        ]
    elif output_format in ('aac', 'm4a'):
        cmd = [
            'ffmpeg',
            '-i', str(video_path),
            '-vn',
            '-acodec', 'aac',
            '-b:a', '192k',
            '-y',
            str(output_path)
        ]
    else:
        print(f"错误: 不支持的格式 - {output_format}")
        return False

    try:
        # 运行 ffmpeg
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode == 0:
            print(f"成功: {output_path}")
            return True
        else:
            print(f"错误: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("错误: 转换超时")
        return False
    except FileNotFoundError:
        print("错误: 未找到 ffmpeg，请先安装 FFmpeg")
        return False
    except Exception as e:
        print(f"错误: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python convert.py <视频文件> [格式]")
        print("格式: mp3, wav, aac, m4a (默认: mp3)")
        sys.exit(1)

    video_file = sys.argv[1]
    output_fmt = sys.argv[2] if len(sys.argv) > 2 else 'mp3'

    success = convert_video_to_audio(video_file, output_fmt)
    sys.exit(0 if success else 1)
