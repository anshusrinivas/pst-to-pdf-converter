#!/usr/bin/env python3
import pypff
import os

pst = pypff.file()
pst.open('personal.pst')
root = pst.get_root_folder()
top = root.get_sub_folder(1)
personal_family = top.get_sub_folder(1)

print("Checking first 20 emails for attachments...")
emails_with_attachments = 0
total_attachments = 0

for i in range(min(20, personal_family.number_of_sub_messages)):
    msg = personal_family.get_sub_message(i)
    try:
        num_att = msg.number_of_attachments
        if num_att > 0:
            emails_with_attachments += 1
            total_attachments += num_att
            print(f"\nEmail {i}: {msg.subject or 'NO SUBJECT'}")
            print(f"  Attachments: {num_att}")
            
            for j in range(num_att):
                att = msg.get_attachment(j)
                print(f"    [{j}] size={att.size} bytes", end='')
                
                # Try different methods to get filename
                fname = None
                methods_tried = []
                
                if hasattr(att, 'long_filename'):
                    methods_tried.append(f"long_filename={att.long_filename}")
                    fname = att.long_filename
                
                if hasattr(att, 'filename'):
                    methods_tried.append(f"filename={att.filename}")
                    if not fname:
                        fname = att.filename
                
                if hasattr(att, 'name'):
                    methods_tried.append(f"name={att.name}")
                    if not fname:
                        fname = att.name
                
                print(f", {' | '.join(methods_tried) if methods_tried else 'NO FILENAME'}")
                
                # Try to read data
                try:
                    if att.size > 0:
                        data = att.read_buffer(att.size)
                        print(f"      ✓ Read {len(data)} bytes successfully")
                    else:
                        print(f"      ✗ Size is 0")
                except Exception as e:
                    print(f"      ✗ Error reading: {e}")
    except Exception as e:
        print(f"Error processing email {i}: {e}")

pst.close()

print(f"\n\nSummary:")
print(f"  Emails with attachments: {emails_with_attachments}")
print(f"  Total attachments found: {total_attachments}")
