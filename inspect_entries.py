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
    
    print("Inspecting attachment entries...")
    print("=" * 80)
    
    if att.number_of_record_sets > 0:
        rs = att.record_sets[0]
        entries = rs.entries
        
        print(f"Entries object type: {type(entries)}")
        print(f"Entries object attributes:")
        for attr in dir(entries):
            if not attr.startswith('_'):
                try:
                    val = getattr(entries, attr)
                    if not callable(val):
                        print(f"  {attr}: {repr(val)[:120]}")
                except:
                    pass
        
        print("\n" + "=" * 80)
        print("Trying to iterate entries:")
        try:
            for i, entry in enumerate(entries):
                print(f"\nEntry {i}:")
                print(f"  Type: {type(entry)}")
                for attr in dir(entry):
                    if not attr.startswith('_'):
                        try:
                            val = getattr(entry, attr)
                            if not callable(val):
                                val_str = repr(val)[:120]
                                print(f"  {attr}: {val_str}")
                        except:
                            pass
        except TypeError:
            print("Cannot iterate entries")

pst.close()
