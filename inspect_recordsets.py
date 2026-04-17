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
    
    print("Inspecting attachment record_sets...")
    print("=" * 60)
    print(f"Number of record sets: {att.number_of_record_sets}")
    print(f"Number of entries: {att.number_of_entries}")
    
    if att.number_of_record_sets > 0:
        for i in range(att.number_of_record_sets):
            rs = att.record_sets[i]
            print(f"\nRecord Set {i}:")
            print(f"  Record set type: {type(rs)}")
            
            # Try to iterate
            try:
                print(f"  Trying to iterate record_set...")
                for j, entry in enumerate(rs):
                    print(f"  Entry {j}: {entry}")
            except TypeError:
                print(f"  Cannot iterate record_set directly")
            
            # Try to get attributes
            print(f"  Record set attributes:")
            for attr in dir(rs):
                if not attr.startswith('_'):
                    try:
                        val = getattr(rs, attr)
                        if not callable(val):
                            print(f"    {attr}: {repr(val)[:150]}")
                    except:
                        pass

pst.close()
