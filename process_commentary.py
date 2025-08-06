import os
import re
import sys


def clean_font_tags(text):
    return re.sub(r'</?font[^>]*>', '', text)


def parse_srt_blocks(filepath):
    with open(filepath, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Skip number lines (assume they are digits only)
        if line.isdigit():
            i += 1
            continue

        if '-->' in line:
            timestamp_start = line.split('-->')[0].strip()
            timestamp_end = line.split('-->')[1].strip()
            i += 1
            content = ''
            while i < len(lines) and lines[i].strip():
                text = clean_font_tags(lines[i].strip())
                content += text + ' '
                i += 1
            blocks.append({
                "start": timestamp_start,
                "end": timestamp_end,
                "text": content.strip()
            })
        else:
            i += 1
    return blocks


def merge_blocks(blocks):
    merged = []
    buffer = None
    for block in blocks:
        if buffer is None:
            buffer = block
        else:
            if not re.search(r'[.!?]["\']?$', buffer["text"]):
                buffer["text"] += ' ' + block["text"]
                buffer["end"] = block["end"]
            else:
                merged.append(buffer)
                buffer = block

    if buffer:
        merged.append(buffer)
    return merged


def write_merged_srt(merged_blocks, original_path):
    name, ext = os.path.splitext(original_path)
    output_path = f"{name}_merged.srt"

    with open(output_path, 'w', encoding='utf-8') as out:
        for block in merged_blocks:
            out.write(f"{block['start']} --> {block['end']}\n")
            out.write(f"{block['text']}\n\n")

    print(f"✅ Written: {os.path.basename(output_path)}")


def process_srt_file(filepath):
    blocks = parse_srt_blocks(filepath)
    merged_blocks = merge_blocks(blocks)
    write_merged_srt(merged_blocks, filepath)


def process_all_srts_in_folder(folder_path):
    if not os.path.isdir(folder_path):
        print(f"❌ Error: Folder does not exist → {folder_path}")
        return

    for filename in os.listdir(folder_path):
        if filename.endswith(".srt.txt") and not filename.endswith("_merged.srt.txt"):
            full_path = os.path.join(folder_path, filename)
            process_srt_file(full_path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python merge_sentences_no_numbers.py <folder_path>")
        sys.exit(1)

    folder = sys.argv[1]
    process_all_srts_in_folder(folder)
