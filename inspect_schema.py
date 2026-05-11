from dbfread import DBF

table = DBF('data/raw/lee_parcels/Parcels.dbf', load=False)

print('Fields:')
for f in table.fields:
    print(f'  {f.name}: {f.type} (length {f.length})')

print()
print('Sample record:')
for rec in table:
    for k, v in rec.items():
        print(f'  {k}: {v}')
    break