#!/usr/bin/env python3
import pypff

pst = pypff.file()
pst.open('personal.pst')
root = pst.get_root_folder()
top = root.get_sub_folder(1)
personal_family = top.get_sub_folder(1)

# Check various emails with attachments
test_indices = [0, 5, 8, 9, 11]

for idx in test_indices:
    try:
        msg = personal_family.get_sub_message(idx)
        num_att = msg.number_of_attachments
        if num_att > 0:
            print(f"\nEmail {idx}: {msg.subject or 'NO SUBJECT'}")
            print(f"  Total attachments: {num_att}\n")
            
            for i in range(num_att):
                att = msg.get_attachment(i)
                print(f"  Attachment {i}:")
                print(f"    Size: {att.size}")
                
                # Check all entry types
                if att.number_of_record_sets > 0:
                    rs = att.record_sets[0]
                    entries = rs.entries
                    
                    entry_types_found = []
                    filenames_found = []
                    
                    for entry in entries:
                        try:
                            et = entry.entry_type
                            entry_types_found.append(et)
                            
                            # Try to get string value
                            if hasattr(entry, 'data_as_string'):
                                try:
                                    s = entry.data_as_string
                                    if s and len(s) > 0 and len(s) < 200:
                                        filenames_found.append((et, s))
                                except:
                                    pass
                        except:
                            pass
                    
                    print(f"    Entry types: {sorted(set(entry_types_found))}")
                    print(f"    Potential filenames:")
                    for et, fname in filenames_found:
                        print(f"      [{et}] {fname}")
                print()
    except Exception as e:
        print(f"Error with email {idx}: {e}")

pst.close()
