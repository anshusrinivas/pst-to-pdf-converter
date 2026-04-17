import os
import sys
import re
import html
import pypff
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from bs4 import BeautifulSoup

OUTPUT_DIR = "output_emails"
STATS = {"emails": 0, "attachments": 0, "errors": 0}

def get_email_datetime(message):
    """Extract email date and return year folder path."""
    try:
        # Try to get client_submit_time
        if hasattr(message, 'client_submit_time') and message.client_submit_time:
            dt = message.client_submit_time
            if isinstance(dt, datetime):
                return dt.strftime("%Y"), dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        pass
    
    try:
        # Fallback to creation time
        if hasattr(message, 'creation_time') and message.creation_time:
            dt = message.creation_time
            if isinstance(dt, datetime):
                return dt.strftime("%Y"), dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        pass
    
    # Default to current year if no date found
    now = datetime.now()
    return now.strftime("%Y"), now.strftime("%Y-%m-%d %H:%M:%S")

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

def clean_text_for_pdf(text):
    """Clean text for PDF by removing escape sequences and normalizing content."""
    if not text:
        return ""
    
    text = str(text)
    
    # Decode HTML entities
    text = html.unescape(text)
    
    # Remove common escape sequences
    text = text.replace('\\r\\n', '\n')
    text = text.replace('\\n', '\n')
    text = text.replace('\\r', '\n')
    text = text.replace('\\t', '  ')
    text = text.replace('\r\n', '\n')
    text = text.replace('\r', '\n')
    
    # Remove other common escape sequences
    text = re.sub(r'\\x[0-9a-fA-F]{2}', '', text)
    text = re.sub(r'\\u[0-9a-fA-F]{4}', '', text)
    text = re.sub(r'\\U[0-9a-fA-F]{8}', '', text)
    
    # Remove control characters except newline and tab
    text = ''.join(c for c in text if ord(c) >= 32 or c in '\n\t')
    
    # Normalize multiple spaces/newlines
    text = re.sub(r' +', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Strip leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    return text

def save_email_as_pdf(email_data, output_path):
    try:
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter

        y = height - 40

        # Clean all email data before display
        subject = clean_text_for_pdf(email_data['subject'][:100])
        sender = clean_text_for_pdf(email_data['sender'][:100])
        to_field = clean_text_for_pdf(email_data['to'][:200])
        date_str = clean_text_for_pdf(email_data['date'][:50])
        body = clean_text_for_pdf(email_data['body'][:15000])

        # Prepare header lines
        lines = [
            f"Subject: {subject}",
            f"From: {sender}",
            f"To: {to_field}",
            f"Date: {date_str}",
            "-" * 80,
        ]
        
        # Add body with word wrapping
        for paragraph in body.split("\n"):
            # Skip empty lines
            if not paragraph.strip():
                lines.append("")
                continue
            
            # Wrap long lines
            while paragraph:
                line = paragraph[:100]
                paragraph = paragraph[100:]
                lines.append(line)

        # Draw all lines
        for line in lines:
            if y < 40:
                c.showPage()
                y = height - 40
            try:
                # Encode to handle special characters
                display_text = str(line).encode('utf-8', errors='replace').decode('utf-8')
                c.drawString(40, y, display_text[:100])
            except Exception as e:
                print(f"  Warning: Could not draw line: {e}")
            y -= 14

        c.save()
    except Exception as e:
        print(f"  Error creating PDF {output_path}: {e}")

def extract_body(message):
    try:
        # Prefer plain text
        if hasattr(message, 'plain_text_body') and message.plain_text_body:
            body = str(message.plain_text_body)[:15000]
            return clean_text_for_pdf(body)
    except Exception:
        pass

    try:
        # Fallback to HTML → text
        if hasattr(message, 'html_body') and message.html_body:
            html_body = str(message.html_body)[:30000]
            soup = BeautifulSoup(html_body, "html.parser")
            text = soup.get_text()
            return clean_text_for_pdf(text)
    except Exception:
        pass

    return "[No message body available]"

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
            
            # Handle duplicate filenames
            base_filename = filename
            counter = 1
            while filename in saved_files:
                name, ext = os.path.splitext(base_filename)
                filename = f"{name}_{counter}{ext}"
                counter += 1
            
            filepath = os.path.join(folder_path, filename)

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
                
            except Exception as e:
                print(f"    Error reading attachment {filename}: {e}")
                continue

        except Exception as e:
            print(f"    Error processing attachment {i}: {e}")
            continue

def process_folder(folder, base_path, depth=0):
    # Process emails - organize by date
    num_messages = folder.number_of_sub_messages
    if num_messages > 0:
        indent = "  " * depth
        print(f"{indent}Processing {num_messages} messages")
    
    for i in range(num_messages):
        try:
            message = folder.get_sub_message(i)

            # Get date path (year/month/day) and date string
            date_path, date_str = get_email_datetime(message)
            
            # Create date-based folder structure at root
            date_folder_path = os.path.join(OUTPUT_DIR, date_path)
            os.makedirs(date_folder_path, exist_ok=True)
            
            # Create individual email folder
            subject = sanitize_filename(message.subject or f"email_{i}")
            email_folder = os.path.join(date_folder_path, subject)
            os.makedirs(email_folder, exist_ok=True)

            # Robust recipient extraction
            to_field = ""
            try:
                if hasattr(message, "number_of_recipients"):
                    recipients = []
                    for j in range(message.number_of_recipients):
                        try:
                            r = message.get_recipient(j)
                            if r and hasattr(r, "email_address"):
                                recipients.append(str(r.email_address))
                        except Exception:
                            pass
                    to_field = ", ".join(recipients)
            except Exception:
                pass

            # Get sender safely
            sender = ""
            try:
                sender = getattr(message, "sender_name", None) or getattr(message, "sender_email_address", "") or ""
            except Exception:
                pass

            email_data = {
                "subject": str(message.subject or ""),
                "sender": str(sender),
                "to": str(to_field),
                "date": str(date_str),
                "body": extract_body(message)
            }

            # Save PDF
            pdf_path = os.path.join(email_folder, f"{subject}.pdf")
            save_email_as_pdf(email_data, pdf_path)

            # Save attachments
            save_attachments(message, email_folder)
            
            STATS["emails"] += 1
            if STATS["emails"] % 100 == 0:
                indent = "  " * depth
                print(f"{indent}Processed {STATS['emails']} emails so far...")

        except Exception as e:
            STATS["errors"] += 1
            if depth == 0:
                print(f"  Error processing email {i}: {e}")

    # Recurse into subfolders
    num_folders = folder.number_of_sub_folders
    if num_folders > 0:
        indent = "  " * depth
        print(f"{indent}Found {num_folders} subfolders")
    
    for i in range(num_folders):
        try:
            sub_folder = folder.get_sub_folder(i)
            process_folder(sub_folder, base_path, depth + 1)
        except Exception as e:
            if depth == 0:
                print(f"  Error processing subfolder {i}: {e}")

def extract_pst(pst_file):
    print(f"Opening PST file: {pst_file}")
    try:
        pst = pypff.file()
        pst.open(pst_file)

        root = pst.get_root_folder()
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        print(f"Starting extraction...\n")
        process_folder(root, OUTPUT_DIR)

        pst.close()
        
        print(f"\n{'='*60}")
        print(f"Extraction complete!")
        print(f"Statistics:")
        print(f"  Emails extracted: {STATS['emails']}")
        print(f"  Attachments saved: {STATS['attachments']}")
        print(f"  Errors encountered: {STATS['errors']}")
        print(f"  Output directory: {OUTPUT_DIR}")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if not os.path.exists("personal.pst"):
        print("Error: personal.pst file not found!")
        sys.exit(1)
    extract_pst("personal.pst")