#!/usr/bin/env python3
import pypff

pst = pypff.file()
pst.open('personal.pst')
root = pst.get_root_folder()
top = root.get_sub_folder(1)
personal_family = top.get_sub_folder(1)

msg = personal_family.get_sub_message(0)
num_att = msg.number_of_attachments

if num_att > 0:
    att = msg.get_attachment(0)
    print("Attachment object properties and methods:")
    print("=" * 60)
    
    # List all attributes and methods
    all_attrs = dir(att)
    
    # Filter for potentially useful ones
    useful = []
    for attr in all_attrs:
        if not attr.startswith('_'):
            useful.append(attr)
    
    for attr in sorted(useful):
        try:
            val = getattr(att, attr)
            if not callable(val):
                print(f"{attr}: {repr(val)[:100]}")
        except:
            pass
    
    print("\n" + "=" * 60)
    print("Methods that might get filename:")
    for attr in sorted(useful):
        if 'name' in attr.lower() or 'file' in attr.lower() or 'display' in attr.lower():
            print(f"  - {attr}")
            try:
                if callable(getattr(att, attr)):
                    result = getattr(att, attr)()
                    print(f"    Result: {repr(result)[:100]}")
                else:
                    result = getattr(att, attr)
                    print(f"    Value: {repr(result)[:100]}")
            except Exception as e:
                print(f"    Error: {e}")

pst.close()
