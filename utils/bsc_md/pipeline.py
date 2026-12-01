import os
import shutil

from .config import (
    FILES_LIST, BSC_ROOT, DOCS_OUTPUT,
    MD_FOLDER_NAMES, IMAGE_EXTENSIONS, SUPPORTED_LANGS, PROTECTED_INDEX_FILES,
)
from .formatting import derive_tags
from .parsers import parse_c_style, parse_hash_style, parse_algo_md
from .builders import build_md, build_algo_md
from .indexing import create_folder_indexes


def copy_images():
    """Copy images kept in published folders next to their pages, so relative links work."""
    for root, dirs, files in os.walk(BSC_ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'docs', 'utils')]
        rel = os.path.relpath(root, BSC_ROOT)
        if not any(part.lower() in MD_FOLDER_NAMES for part in rel.split(os.sep)):
            continue
        for name in files:
            if name.lower().endswith(IMAGE_EXTENSIONS):
                out_dir = os.path.join(DOCS_OUTPUT, rel)
                os.makedirs(out_dir, exist_ok=True)
                shutil.copy2(os.path.join(root, name), os.path.join(out_dir, name))


def run():
    with open(FILES_LIST, 'r', encoding='utf-8') as f:
        file_paths = [line.strip() for line in f if line.strip()]

    generated = skipped = 0

    for full_path in file_paths:
        full_path = os.path.normpath(full_path)
        ext = os.path.splitext(full_path)[1].lower()

        # Handle algorithm and note .md files
        if ext == '.md':
            parent_folder = os.path.basename(os.path.dirname(full_path))
            if parent_folder.lower() not in MD_FOLDER_NAMES:
                print(f"SKIP (not in a published .md folder): {full_path}")
                skipped += 1
                continue

            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content_md = f.read()
            except FileNotFoundError:
                print(f"NOT FOUND: {full_path}")
                skipped += 1
                continue

            filename_base = os.path.splitext(os.path.basename(full_path))[0]
            rel_path = os.path.relpath(full_path, BSC_ROOT)
            title, problem_statement, body_lines = parse_algo_md(content_md)
            if not title:
                title = filename_base
            rel_url_algo = rel_path.replace('\\', '/')
            algo_tags = derive_tags(rel_path)
            md_content = build_algo_md(
                filename_base, title, problem_statement, body_lines, rel_url_algo, algo_tags
            )

            rel_path = os.path.relpath(full_path, BSC_ROOT)
            md_rel = os.path.splitext(rel_path)[0] + '.md'
            md_out = os.path.normpath(os.path.join(DOCS_OUTPUT, md_rel))

            if md_out in PROTECTED_INDEX_FILES and os.path.exists(md_out):
                print(f"SKIP (Protected Index File): {md_out}")
                skipped += 1
                continue

            os.makedirs(os.path.dirname(md_out), exist_ok=True)
            with open(md_out, 'w', encoding='utf-8') as f:
                f.write(md_content)

            print(f"OK  {md_rel}")
            generated += 1
            continue

        if ext not in SUPPORTED_LANGS:
            print(f"SKIP (unsupported extension): {full_path}")
            skipped += 1
            continue

        lang_info = SUPPORTED_LANGS[ext]

        try:
            rel_path = os.path.relpath(full_path, BSC_ROOT)
        except ValueError:
            print(f"SKIP (relpath failed): {full_path}")
            skipped += 1
            continue

        rel_url = rel_path.replace('\\', '/')

        try:
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except FileNotFoundError:
            print(f"NOT FOUND: {full_path}")
            skipped += 1
            continue

        filename = os.path.basename(full_path)

        if lang_info['style'] == 'c':
            problem_statement, code = parse_c_style(content)
        else:
            problem_statement, code = parse_hash_style(content)

        file_tags = derive_tags(rel_path, lang_info['label'])
        md_content = build_md(
            filename, lang_info['label'], lang_info['fence'],
            problem_statement, code, rel_url, file_tags,
        )

        md_rel = os.path.splitext(rel_path)[0] + '.md'
        md_out = os.path.normpath(os.path.join(DOCS_OUTPUT, md_rel))

        if md_out in PROTECTED_INDEX_FILES and os.path.exists(md_out):
            print(f"SKIP (Protected Index File): {md_out}")
            skipped += 1
            continue

        os.makedirs(os.path.dirname(md_out), exist_ok=True)
        with open(md_out, 'w', encoding='utf-8') as f:
            f.write(md_content)

        print(f"OK  {md_rel}")
        generated += 1

    copy_images()

    print(f"\nDone - {generated} generated, {skipped} skipped.")
    print("Generating folder index pages...")
    create_folder_indexes(DOCS_OUTPUT)
    print("Folder indexes created.")
