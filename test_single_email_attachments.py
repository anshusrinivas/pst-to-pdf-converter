#!/usr/bin/env python3
# Quick test of just one email with attachments
import os
import sys
import re
import html
import pypff
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from bs4 import BeautifulSoup

OUTPUT_DIR = "test_output_single"
STATS = {"emails": 0, "attachments": 0, "errors": 0}

def get_attachment_filename(attachment):
    """
    Extract filename and MIME type from attachment record entries.
    Entry types:
    - 12289 (0x3001): Filename
    - 14083 (0x36D3): File extension
    - 14087 (0x36D7): Display name/long filename
    - 14094 (0x36DE): MIME type
    """
    filename = None
    mime_type = "application/octet-stream"
    
    try:
        if attachment.number_of_record_sets > 0:
            rs = attachment.record_sets[0]
            entries = rs.entries
            
            for entry in entries:
                try:
                    # Try to get filename (entry type 14087 or 12289)
                    if entry.entry_type in (14087, 12289) and not filename:
                        if hasattr(entry, 'data_as_string'):
                            try:
                                candidate = entry.data_as_string
                                if candidate and len(candidate) > 0:
                                    filename = candidate
                            except:
                                pass
                    
                    # Get MIME type (entry type 14094)
                    if entry.entry_type == 14094:
                        if hasattr(entry, 'data_as_string'):
                            try:
                                mime_type = entry.data_as_string
                            except:
                                pass
                except:
                    pass
    except:
        pass
    
    return filename, mime_type

def sanitize_filename(name):
    if not name:
        return "unnamed"
    # Remove or replace problematic characters
    sanitized = "".join(c if c.isalnum() or c in "._- " else "_" for c in str(name))
    # Limit length to 200 chars to avoid filesystem issues
    return sanitized[:200].rstrip()

def save_attachments(message, folder_path):
    try:
        num_attachments = message.number_of_attachments
    except Exception as e:
        return

    if num_attachments == 0:
        return

    # Track filenames to avoid duplicates
    saved_files = {}

    for i in range(num_attachments):
        try:
            attachment = message.get_attachment(i)
            
            # Extract filename and MIME type from entries
            filename, mime_type = get_attachment_filename(attachment)
            
            if not filename:
                filename = f"attachment_{i}"
                print(f"    Attachment {i}: No filename extracted, using {filename}")
            else:
                print(f"    Attachment {i}: Extracted filename: {filename}")
            
            filename = sanitize_filename(filename)
            print(f"      After sanitize: {filename}")
            
            # Handle duplicate filenames
            base_filename = filename
            counter = 1
            while filename in saved_files:
                name, ext = os.path.splitext(base_filename)
                filename = f"{name}_{counter}{ext}"
                counter += 1
            
            filepath = os.path.join(folder_path, filename)
            print(f"      Final path: {filepath}")

            # Safely read attachment data
            try:
                size = attachment.size
                if size == 0:
                    continue
                    
                if size > 100 * 1024 * 1024:  # Skip attachments > 100MB
                    print(f"    Skipping large attachment: {filename} ({size / 1024 / 1024:.1f}MB)")
                    continue
                
                # Read and verify attachment data
                data = attachment.read_buffer(size)
                if not data or len(data) == 0:
                    print(f"    Warning: Attachment {filename} is empty")
                    continue
                
                with open(filepath, "wb") as f:
                    f.write(data)
                
                saved_files[filename] = True
                STATS["attachments"] += 1
                print(f"      ✓ Saved successfully")
                
            except Exception as e:
                print(f"    Error reading attachment {filename}: {e}")
                continue

        except Exception as e:
            print(f"    Error processing attachment {i}: {e}")
            continue

# Test with just 1 email
pst = pypff.file()
pst.open('personal.pst')
root = pst.get_root_folder()
top = root.get_sub_folder(1)
personal_family = top.get_sub_folder(1)

os.makedirs(OUTPUT_DIR, exist_ok=True)

msg = personal_family.get_sub_message(0)
print(f"Test email: {msg.subject}")

email_folder = os.path.join(OUTPUT_DIR, "test_email")
os.makedirs(email_folder, exist_ok=True)

save_attachments(msg, email_folder)

pst.close()

print(f"\n--- Saved files ---")
for f in os.listdir(email_folder):
    print(f"  {f}")
