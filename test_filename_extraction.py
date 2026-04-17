#!/usr/bin/env python3
import pypff
import os

def test_get_attachment_filename(attachment):
    """Test the filename extraction logic"""
    filename = None
    mime_type = "application/octet-stream"
    
    print(f"    Starting filename extraction...")
    
    try:
        if attachment.number_of_record_sets > 0:
            rs = attachment.record_sets[0]
            entries = rs.entries
            
            entry_count = 0
            for entry in entries:
                entry_count += 1
                try:
                    et = entry.entry_type
                    print(f"      Entry {entry_count}: type={et}, ", end='')
                    
                    # Try to get filename (entry type 14087 or 12289)
                    if et in (14087, 12289) and not filename:
                        if hasattr(entry, 'data_as_string'):
                            try:
                                candidate = entry.data_as_string
                                if candidate and len(candidate) > 0:
                                    filename = candidate
                                    print(f"FOUND FILENAME: {candidate}")
                                    continue
                            except Exception as e2:
                                print(f"error reading string: {e2}")
                        else:
                            print("no data_as_string attr")
                    else:
                        if filename:
                            print(f"skipping (already have filename)")
                        else:
                            print(f"not a filename type")
                    
                    # Get MIME type (entry type 14094)
                    if et == 14094:
                        if hasattr(entry, 'data_as_string'):
                            try:
                                mime_type = entry.data_as_string
                            except:
                                pass
                except Exception as e:
                    print(f"      Entry error: {e}")
    except Exception as e:
        print(f"    Error iterating: {e}")
    
    print(f"    Final result: filename={filename}")
    return filename, mime_type

pst = pypff.file()
pst.open('personal.pst')
root = pst.get_root_folder()
top = root.get_sub_folder(1)
personal_family = top.get_sub_folder(1)

msg = personal_family.get_sub_message(0)
num_att = msg.number_of_attachments

print(f"Email: {msg.subject}")
print(f"Attachments: {num_att}\n")

for i in range(min(2, num_att)):
    print(f"Attachment {i}:")
    att = msg.get_attachment(i)
    fname, mime = test_get_attachment_filename(att)
    print()

pst.close()
