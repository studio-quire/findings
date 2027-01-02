import csv,gzip
g=[r for r in csv.DictReader(gzip.open('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.csv.gz','rt',encoding='utf8')) if r['part']=='gaia alone']
north=[r for r in g if r['dec'] and float(r['dec'])>=-28]
print('north at g_mag>=19.5:',sum(float(r['g_mag'])>=19.5 for r in north),'over 19.5:',sum(float(r['g_mag'])>19.5 for r in north))
b=[r for r in g if r['set_apart_before'].endswith('no answer') and 'ASAS' not in r['set_apart_before']]
print("'no answer' before:",len(b),'n_gaia 0 now:',sum(float(r['n_gaia'])==0 for r in b),'answers now:',sum(r['answer']=='gaia alone' for r in b))
print('apart values in the whole CSV:',{r['apart'] for r in csv.DictReader(gzip.open('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.csv.gz','rt',encoding='utf8'))})
