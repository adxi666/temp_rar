#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import zipfile
import tarfile
import argparse
from pathlib import Path
from datetime import datetime


class FileCompressor:
    def __init__(self):
        self.supported_formats = ['zip']
        self.compressible_extensions = [
            '.txt', '.html', '.htm', '.c', '.cpp', '.h', '.hpp', '.java',
            '.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls', '.csv',
            '.py', '.js', '.json', '.xml', '.md', '.css', '.js', '.php'
        ]

    def compress_file(self, file_path, output_path=None, format='zip'):
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        if output_path is None:
            output_path = file_path.parent / f"{file_path.stem}.{format}"

        if format == 'zip':
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(file_path, file_path.name)
        elif format == 'tar':
            with tarfile.open(output_path, 'w:gz') as tarf:
                tarf.add(file_path, arcname=file_path.name)
        else:
            raise ValueError(f"不支持的压缩格式: {format}")

        return output_path

    def compress_directory(self, dir_path, output_path=None, format='zip'):
        dir_path = Path(dir_path)
        if not dir_path.exists() or not dir_path.is_dir():
            raise FileNotFoundError(f"目录不存在或不是目录: {dir_path}")

        if output_path is None:
            output_path = dir_path.parent / f"{dir_path.name}.{format}"

        if format == 'zip':
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(dir_path):
                    for file in files:
                        file_full_path = Path(root) / file
                        arcname = file_full_path.relative_to(dir_path.parent)
                        zipf.write(file_full_path, arcname)
        elif format == 'tar':
            with tarfile.open(output_path, 'w:gz') as tarf:
                tarf.add(dir_path, arcname=dir_path.name)
        else:
            raise ValueError(f"不支持的压缩格式: {format}")

        return output_path

    def compress(self, paths, output_path=None, format='zip'):
        if not isinstance(paths, list):
            paths = [paths]

        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = Path.cwd() / f"compressed_{timestamp}.{format}"

        if format == 'zip':
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for path in paths:
                    path = Path(path)
                    if path.is_file():
                        zipf.write(path, path.name)
                    elif path.is_dir():
                        for root, dirs, files in os.walk(path):
                            for file in files:
                                file_full_path = Path(root) / file
                                arcname = file_full_path.relative_to(path.parent)
                                zipf.write(file_full_path, arcname)
        elif format == 'tar':
            with tarfile.open(output_path, 'w:gz') as tarf:
                for path in paths:
                    path = Path(path)
                    tarf.add(path, arcname=path.name)
        else:
            raise ValueError(f"不支持的压缩格式: {format}")

        return output_path

    def decompress(self, archive_path, output_dir=None):
        archive_path = Path(archive_path)
        if not archive_path.exists():
            raise FileNotFoundError(f"压缩文件不存在: {archive_path}")

        if output_dir is None:
            output_dir = archive_path.parent / archive_path.stem

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        if archive_path.suffix == '.zip':
            with zipfile.ZipFile(archive_path, 'r') as zipf:
                zipf.extractall(output_dir)
        elif archive_path.suffix in ['.tar', '.tgz', '.tar.gz']:
            with tarfile.open(archive_path, 'r:*') as tarf:
                tarf.extractall(output_dir)
        else:
            raise ValueError(f"不支持的压缩文件格式: {archive_path.suffix}")

        return output_dir

    def list_archive(self, archive_path):
        archive_path = Path(archive_path)
        if not archive_path.exists():
            raise FileNotFoundError(f"压缩文件不存在: {archive_path}")

        contents = []
        if archive_path.suffix == '.zip':
            with zipfile.ZipFile(archive_path, 'r') as zipf:
                contents = zipf.namelist()
        elif archive_path.suffix in ['.tar', '.tgz', '.tar.gz']:
            with tarfile.open(archive_path, 'r:*') as tarf:
                contents = [member.name for member in tarf.getmembers()]
        else:
            raise ValueError(f"不支持的压缩文件格式: {archive_path.suffix}")

        return contents


def main():
    parser = argparse.ArgumentParser(description='文件压缩工具 - 支持压缩和解压')
    subparsers = parser.add_subparsers(dest='command', help='命令')

    compress_parser = subparsers.add_parser('compress', help='压缩文件或文件夹')
    compress_parser.add_argument('paths', nargs='+', help='要压缩的文件或文件夹路径')
    compress_parser.add_argument('-o', '--output', help='输出文件路径')
    compress_parser.add_argument('-f', '--format', choices=['zip', 'tar'], default='zip', help='压缩格式')

    decompress_parser = subparsers.add_parser('decompress', help='解压文件')
    decompress_parser.add_argument('archive', help='压缩文件路径')
    decompress_parser.add_argument('-o', '--output', help='输出目录')

    list_parser = subparsers.add_parser('list', help='列出压缩文件内容')
    list_parser.add_argument('archive', help='压缩文件路径')

    args = parser.parse_args()

    compressor = FileCompressor()

    if args.command == 'compress':
        try:
            output = compressor.compress(args.paths, args.output, args.format)
            print(f"压缩成功! 输出文件: {output}")
        except Exception as e:
            print(f"压缩失败: {e}")
            sys.exit(1)

    elif args.command == 'decompress':
        try:
            output = compressor.decompress(args.archive, args.output)
            print(f"解压成功! 输出目录: {output}")
        except Exception as e:
            print(f"解压失败: {e}")
            sys.exit(1)

    elif args.command == 'list':
        try:
            contents = compressor.list_archive(args.archive)
            print(f"压缩文件内容:")
            for item in contents:
                print(f"  - {item}")
        except Exception as e:
            print(f"列出内容失败: {e}")
            sys.exit(1)

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
